"""GitHub Copilot subscription provider (Device-Code OAuth + OpenAI-compatible Chat Completions).

Tokens never enter the web UI or logs. Supports:
  1. GitHub Device-Code OAuth sign-in (`begin_login()`), encrypted locally via secret_store
  2. Environment token (`GITHUB_COPILOT_TOKEN` or `GH_TOKEN`)
  3. Saved GitHub OAuth / Copilot token via Models panel (`save_key()`)

Exchanges the GitHub OAuth token for a short-lived Copilot API bearer token at
`https://api.github.com/copilot_internal/v2/token` and streams chat/tool calls from
`https://api.githubcopilot.com/chat/completions`.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import threading
import time
from urllib.parse import urlsplit
import uuid

import httpx

from . import config, secret_store, usage

API = "https://api.githubcopilot.com"
MANAGE_URL = "https://github.com/settings/copilot"
GITHUB_DEVICE_CODE_URL = "https://github.com/login/device/code"
GITHUB_ACCESS_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_USER_URL = "https://api.github.com/user"
COPILOT_TOKEN_URL = "https://api.github.com/copilot_internal/v2/token"
# Public GitHub Copilot OAuth App client ID (can be overridden via env)
DEFAULT_CLIENT_ID = "Iv1.b507a08c87ecfe98"
MODEL = "gpt-4.1"

_COPILOT_HEADERS = {
    "Editor-Version": "vscode/1.98.0",
    "Editor-Plugin-Version": "copilot-chat/0.25.0",
    "Copilot-Integration-Id": "vscode-chat",
    "Openai-Intent": "conversation-panel",
}

_NON_CHAT_TOKENS = (
    "embed", "embedding", "tts", "whisper", "transcribe", "audio", "image", "dall-e",
)

_PRIORITY_MODELS = (
    "gpt-4.1",
    "gpt-4o",
    "claude-sonnet-4",
    "claude-3.7-sonnet",
    "claude-3.5-sonnet",
    "gemini-2.5-pro",
    "o3-mini",
    "gpt-4o-mini",
)

_login: dict = {"state": "idle", "message": "", "user_code": "", "verification_uri": ""}
_poll_lock = threading.Lock()
_poll_cancel: threading.Event | None = None
_session_lock = threading.Lock()
_session_cache: dict = {"github_token": "", "token": "", "expires_at": 0.0, "api_base": API}


class CopilotError(RuntimeError):
    """Safe user-facing error; never includes HTTP bodies or credentials."""


def state_dir() -> Path:
    override = os.environ.get("MAYAKEEPS_COPILOT_DIR")
    if override:
        return Path(override)
    return config.state_root() / "copilot"


def _client_id() -> str:
    return (os.environ.get("MAYAKEEPS_COPILOT_CLIENT_ID") or DEFAULT_CLIENT_ID).strip()


def _env_token() -> tuple[str, str]:
    val = (os.environ.get("GITHUB_COPILOT_TOKEN") or "").strip()
    if val:
        return val, "GITHUB_COPILOT_TOKEN"
    return "", ""


def _read_oauth() -> dict:
    root = state_dir()
    try:
        if (root / "oauth.bin").exists():
            with secret_store.locked(root):
                return secret_store.read_json(root, "oauth.bin", protected=True)
    except (secret_store.SecretStoreError, OSError):
        pass
    return {}


def _read_saved_token() -> str:
    root = state_dir()
    try:
        if (root / "credentials.bin").exists():
            with secret_store.locked(root):
                return (secret_store.read_json(root, "credentials.bin", protected=True).get("api_key") or "").strip()
    except (secret_store.SecretStoreError, OSError):
        pass
    return ""


def _github_token() -> str:
    oauth = _read_oauth()
    if oauth.get("access_token"):
        return str(oauth["access_token"]).strip()
    saved = _read_saved_token()
    if saved:
        return saved
    env_val, _ = _env_token()
    if env_val:
        return env_val
    raise CopilotError("Sign in with GitHub Copilot or set GITHUB_COPILOT_TOKEN in Models.")


def has_oauth() -> bool:
    return bool(_read_oauth().get("access_token"))


def _exchange_copilot_session(github_token: str) -> tuple[str, str]:
    """Exchange a GitHub OAuth token for a short-lived Copilot API bearer token."""
    now = time.time()
    with _session_lock:
        if (
            _session_cache["github_token"] == github_token
            and _session_cache["token"]
            and now < _session_cache["expires_at"] - 60
        ):
            return _session_cache["token"], _session_cache["api_base"]

    try:
        resp = httpx.get(
            COPILOT_TOKEN_URL,
            headers={
                "Authorization": f"token {github_token}",
                "Accept": "application/json",
                **_COPILOT_HEADERS,
            },
            timeout=15.0,
        )
    except httpx.HTTPError as exc:
        raise CopilotError("Could not reach GitHub Copilot token service.") from exc

    if resp.status_code in (401, 403):
        raise CopilotError(
            "GitHub rejected the token or this account does not have an active GitHub Copilot subscription."
        )
    if resp.status_code >= 400:
        raise CopilotError(f"GitHub Copilot token exchange failed ({resp.status_code}).")

    try:
        data = resp.json()
    except ValueError as exc:
        raise CopilotError("GitHub Copilot returned an invalid token response.") from exc

    token = (data.get("token") or "").strip()
    if not token:
        raise CopilotError("GitHub Copilot did not return a session token.")
    expires_at = float(data.get("expires_at") or (now + 1500))
    endpoints = data.get("endpoints") or {}
    raw_api = (endpoints.get("api") or API).strip().rstrip("/")
    parsed_api = urlsplit(raw_api)
    api_host = (parsed_api.hostname or "").lower()
    if parsed_api.scheme == "https" and (api_host == "githubcopilot.com" or api_host.endswith(".githubcopilot.com")):
        api_base = raw_api
    else:
        api_base = API

    with _session_lock:
        _session_cache.update(
            github_token=github_token,
            token=token,
            expires_at=expires_at,
            api_base=api_base,
        )
    return token, api_base


def status() -> dict:
    oauth = _read_oauth()
    if oauth.get("access_token"):
        return {
            "connected": True,
            "source": "oauth",
            "auth_mode": "oauth",
            "env_var": "",
            "email": oauth.get("login") or oauth.get("email") or "",
            "login": dict(_login),
            "default_model": MODEL,
            "manage_url": MANAGE_URL,
        }
    saved = _read_saved_token()
    if saved:
        return {
            "connected": True,
            "source": "saved",
            "auth_mode": "token",
            "env_var": "",
            "email": "",
            "login": dict(_login),
            "default_model": MODEL,
            "manage_url": MANAGE_URL,
        }
    env_val, env_name = _env_token()
    if env_val:
        return {
            "connected": True,
            "source": "env",
            "auth_mode": "token",
            "env_var": env_name,
            "email": "",
            "login": dict(_login),
            "default_model": MODEL,
            "manage_url": MANAGE_URL,
        }
    return {
        "connected": False,
        "source": "",
        "auth_mode": "",
        "env_var": "",
        "email": "",
        "login": dict(_login),
        "default_model": MODEL,
        "manage_url": MANAGE_URL,
    }


def _fetch_models(github_token: str) -> list[dict]:
    session_token, api_base = _exchange_copilot_session(github_token)
    try:
        resp = httpx.get(
            f"{api_base}/models",
            headers={
                "Authorization": f"Bearer {session_token}",
                "Accept": "application/json",
                **_COPILOT_HEADERS,
            },
            timeout=15.0,
        )
    except httpx.HTTPError as exc:
        raise CopilotError("Could not reach GitHub Copilot models endpoint.") from exc

    if resp.status_code in (401, 403):
        raise CopilotError("GitHub Copilot rejected authorization. Sign in with GitHub Copilot again.")
    if resp.status_code >= 400:
        # Fallback to curated default Copilot models if /models is restricted on a plan
        return [{"id": m, "name": m} for m in _PRIORITY_MODELS[:5]]

    try:
        payload = resp.json()
    except ValueError:
        return [{"id": m, "name": m} for m in _PRIORITY_MODELS[:5]]

    raw = payload.get("data") or payload.get("models") or []
    models: list[dict] = []
    seen: set[str] = set()
    for item in raw:
        if not isinstance(item, dict):
            continue
        mid = (item.get("id") or "").strip()
        if not mid or mid in seen:
            continue
        low = mid.lower()
        if any(tok in low for tok in _NON_CHAT_TOKENS):
            continue
        caps = item.get("capabilities") or {}
        if caps.get("type") and caps.get("type") != "chat":
            continue
        if item.get("model_picker_enabled") is False:
            continue
        seen.add(mid)
        models.append({"id": mid, "name": (item.get("name") or mid).strip()})

    if not models:
        return [{"id": m, "name": m} for m in _PRIORITY_MODELS[:5]]

    priority = {m: i for i, m in enumerate(_PRIORITY_MODELS)}
    models.sort(key=lambda m: (priority.get(m["id"], 999), m["id"]))
    return models


def available_models() -> list[dict]:
    return _fetch_models(_github_token())


def save_key(token: str) -> None:
    cleaned = (token or "").strip()
    if not cleaned:
        raise CopilotError("Enter a GitHub Copilot OAuth token.")
    models = _fetch_models(cleaned)
    root = state_dir()
    with secret_store.locked(root):
        secret_store.write_json(root, "credentials.bin", {"api_key": cleaned}, protected=True)
    from . import chatgpt

    picked = models[0]["id"] if models else MODEL
    chatgpt.auto_select_if_unconfigured("copilot", picked)


def clear_key() -> None:
    root = state_dir()
    with secret_store.locked(root):
        (root / "credentials.bin").unlink(missing_ok=True)
    with _session_lock:
        _session_cache.update(github_token="", token="", expires_at=0.0, api_base=API)


def disconnect_oauth() -> None:
    global _poll_cancel
    with _poll_lock:
        if _poll_cancel is not None:
            _poll_cancel.set()
            _poll_cancel = None
    root = state_dir()
    with secret_store.locked(root):
        (root / "oauth.bin").unlink(missing_ok=True)
    with _session_lock:
        _session_cache.update(github_token="", token="", expires_at=0.0, api_base=API)
    _login.update(state="idle", message="", user_code="", verification_uri="")


def _fetch_github_login(github_token: str) -> str:
    try:
        r = httpx.get(
            GITHUB_USER_URL,
            headers={"Authorization": f"token {github_token}", "Accept": "application/json"},
            timeout=10.0,
        )
        if r.status_code == 200:
            data = r.json()
            return (data.get("login") or data.get("email") or "").strip()
    except Exception:
        pass
    return ""


def begin_login() -> dict:
    """Start GitHub Device-Code OAuth flow for GitHub Copilot."""
    global _poll_cancel
    cid = _client_id()
    try:
        resp = httpx.post(
            GITHUB_DEVICE_CODE_URL,
            headers={"Accept": "application/json"},
            data={"client_id": cid, "scope": "read:user"},
            timeout=15.0,
        )
        resp.raise_for_status()
        data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise CopilotError("Could not start GitHub Copilot sign-in. Check your internet connection.") from exc

    device_code = (data.get("device_code") or "").strip()
    user_code = (data.get("user_code") or "").strip()
    verification_uri = (data.get("verification_uri") or "https://github.com/login/device").strip()
    interval = max(5, int(data.get("interval") or 5))
    expires_in = min(900, max(60, int(data.get("expires_in") or 600)))

    if not device_code or not user_code:
        raise CopilotError("GitHub did not return a device verification code.")

    with _poll_lock:
        if _poll_cancel is not None:
            _poll_cancel.set()
        cancel_ev = threading.Event()
        _poll_cancel = cancel_ev

    _login.update(
        state="pending",
        message=f"Enter code {user_code} at {verification_uri} to authorize GitHub Copilot.",
        user_code=user_code,
        verification_uri=verification_uri,
    )

    def _poll() -> None:
        deadline = time.time() + expires_in
        step = interval
        while time.time() < deadline and not cancel_ev.is_set():
            cancel_ev.wait(step)
            if cancel_ev.is_set():
                return
            try:
                tr = httpx.post(
                    GITHUB_ACCESS_TOKEN_URL,
                    headers={"Accept": "application/json"},
                    data={
                        "client_id": cid,
                        "device_code": device_code,
                        "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                    },
                    timeout=15.0,
                )
                tdata = tr.json()
            except Exception:
                continue

            err = tdata.get("error")
            if err == "authorization_pending":
                continue
            if err == "slow_down":
                step += 5
                continue
            if err:
                _login.update(state="error", message=f"GitHub sign-in failed ({err}).")
                return

            access_token = (tdata.get("access_token") or "").strip()
            if not access_token:
                continue

            try:
                # Verify Copilot subscription entitlement right away
                models = _fetch_models(access_token)
                gh_user = _fetch_github_login(access_token)
                with secret_store.locked(state_dir()):
                    secret_store.write_json(
                        state_dir(),
                        "oauth.bin",
                        {
                            "access_token": access_token,
                            "login": gh_user,
                            "created_at": time.time(),
                        },
                        protected=True,
                    )
                from . import chatgpt

                picked = models[0]["id"] if models else MODEL
                chatgpt.auto_select_if_unconfigured("copilot", picked)
                _login.update(
                    state="done",
                    message=f"Connected to GitHub Copilot{f' as {gh_user}' if gh_user else ''}.",
                    user_code="",
                    verification_uri="",
                )
            except Exception as exc:
                _login.update(state="error", message=str(exc))
            return

        if not cancel_ev.is_set():
            _login.update(state="error", message="GitHub sign-in timed out. Try again.")

    threading.Thread(target=_poll, daemon=True).start()
    return {
        "url": verification_uri,
        "user_code": user_code,
        "verification_uri": verification_uri,
    }


def _to_chat_messages(inputs: list[dict]) -> list[dict]:
    from .multimodal import convert

    out: list[dict] = []
    pending_calls: list[dict] = []

    def _flush_calls() -> None:
        nonlocal pending_calls
        if pending_calls:
            out.append({"role": "assistant", "content": None, "tool_calls": pending_calls})
            pending_calls = []

    for item in inputs:
        itype = item.get("type")
        if itype == "function_call":
            pending_calls.append(
                {
                    "id": item.get("call_id") or f"call_{uuid.uuid4().hex[:12]}",
                    "type": "function",
                    "function": {
                        "name": item["name"],
                        "arguments": item.get("arguments") or "{}",
                    },
                }
            )
            continue
        _flush_calls()
        if itype == "function_call_output":
            out.append(
                {
                    "role": "tool",
                    "tool_call_id": item["call_id"],
                    "content": str(item.get("output") or ""),
                }
            )
            continue
        if "role" in item:
            out.extend(convert([item], "openai"))
    _flush_calls()
    return out


def _to_chat_tools(tools_list: list[dict] | None) -> list[dict] | None:
    if not tools_list:
        return None
    return [
        {
            "type": "function",
            "function": {
                "name": t["name"],
                "description": t.get("description", ""),
                "parameters": t.get("parameters") or {"type": "object", "properties": {}},
            },
        }
        for t in tools_list
    ]


def respond(inputs: list[dict], model: str, tools: list[dict] | None = None):
    """Stream text deltas and tool calls from GitHub Copilot Chat Completions."""
    session_token, api_base = _exchange_copilot_session(_github_token())
    body: dict = {
        "model": model or MODEL,
        "messages": _to_chat_messages(inputs),
        "stream": True,
    }
    chat_tools = _to_chat_tools(tools)
    if chat_tools:
        body["tools"] = chat_tools

    timeout = httpx.Timeout(connect=10.0, read=180.0, write=30.0, pool=30.0)
    with usage.request("copilot", body["model"]) as call:
        completed = False
        tool_accum: dict[int, dict] = {}
        try:
            with httpx.Client(timeout=timeout) as client:
                with client.stream(
                    "POST",
                    f"{api_base}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {session_token}",
                        "Content-Type": "application/json",
                        **_COPILOT_HEADERS,
                    },
                    json=body,
                ) as response:
                    if response.status_code in (401, 403):
                        raise CopilotError("GitHub Copilot session expired or unauthorized. Sign in again in Models.")
                    if response.status_code == 429:
                        raise CopilotError("GitHub Copilot rate limit reached. Try again in a moment.")
                    if response.status_code == 400:
                        raise CopilotError("GitHub Copilot rejected the selected model or request.")
                    response.raise_for_status()
                    for line in response.iter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        payload = line[5:].strip()
                        if payload == "[DONE]":
                            completed = True
                            break
                        try:
                            chunk = json.loads(payload)
                        except json.JSONDecodeError:
                            continue
                        counts = chunk.get("usage") or {}
                        if counts:
                            call.observe(
                                {
                                    "input_tokens": counts.get("prompt_tokens"),
                                    "output_tokens": counts.get("completion_tokens"),
                                    "total_tokens": counts.get("total_tokens"),
                                },
                                response_id=chunk.get("id"),
                            )
                        choices = chunk.get("choices") or []
                        if not choices:
                            continue
                        delta = choices[0].get("delta") or {}
                        content = delta.get("content")
                        if content:
                            yield ("text", content)
                        for tc in delta.get("tool_calls") or []:
                            idx = int(tc.get("index", 0))
                            entry = tool_accum.setdefault(
                                idx,
                                {"call_id": "", "name": "", "arguments": ""},
                            )
                            if tc.get("id"):
                                entry["call_id"] = tc["id"]
                            fn = tc.get("function") or {}
                            if fn.get("name"):
                                entry["name"] += fn["name"]
                            if fn.get("arguments"):
                                entry["arguments"] += fn["arguments"]
            for idx in sorted(tool_accum):
                entry = tool_accum[idx]
                if entry["name"]:
                    yield (
                        "call",
                        {
                            "call_id": entry["call_id"] or f"call_{uuid.uuid4().hex[:12]}",
                            "name": entry["name"],
                            "arguments": entry["arguments"] or "{}",
                        },
                    )
            if not completed and not tool_accum:
                call.status = "error"
        except CopilotError:
            call.status = "error"
            raise
        except httpx.HTTPError as exc:
            call.status = "error"
            raise CopilotError("GitHub Copilot request failed. Check your connection.") from exc


def stream(messages: list[dict], model: str, max_chars: int | None = None):
    count = 0
    for kind, data in respond(messages, model, tools=None):
        if kind != "text":
            continue
        count += len(data)
        if max_chars is not None and count > max_chars:
            raise CopilotError("GitHub Copilot extraction exceeded its response limit.")
        yield data
    if not count:
        raise CopilotError("GitHub Copilot completed without a text response.")
