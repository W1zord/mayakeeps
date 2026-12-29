"""xAI Grok API provider (OpenAI-compatible Chat Completions + live model catalog).

API keys never enter the web UI or logs. Reads XAI_API_KEY (or GROK_API_KEY) from
the environment or an encrypted local credential saved via MayaKeeps' Models panel.
"""
from __future__ import annotations

import base64
import hashlib
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
import threading
import time
from urllib.parse import parse_qs, urlencode, urlsplit
import uuid

import httpx

from . import config, secret_store, usage

API = "https://api.x.ai/v1"
MANAGE_URL = "https://console.x.ai/"
XAI_OAUTH_ISSUER = "https://accounts.x.ai"
MODEL = "grok-4"
_login = {"state": "idle", "message": ""}
_oauth_cancel_lock = threading.Lock()
_oauth_cancel_event: threading.Event | None = None

_NON_CHAT_TOKENS = (
    "image", "imagine", "video", "embed", "tts", "whisper", "transcribe", "audio",
)

_PRIORITY_MODELS = (
    "grok-4",
    "grok-4-fast-reasoning",
    "grok-4-fast-non-reasoning",
    "grok-4-0709",
    "grok-3",
    "grok-3-mini",
    "grok-3-fast",
    "grok-2",
)


class GrokError(RuntimeError):
    """Safe user-facing error; never includes HTTP bodies or credentials."""


def state_dir() -> Path:
    override = os.environ.get("MAYAKEEPS_GROK_DIR")
    if override:
        return Path(override)
    return config.state_root() / "grok"


def _env_key() -> tuple[str, str]:
    for name in ("XAI_API_KEY", "GROK_API_KEY"):
        val = (os.environ.get(name) or "").strip()
        if val:
            return val, name
    return "", ""


def api_key() -> str:
    env_val, _ = _env_key()
    if env_val:
        return env_val
    root = state_dir()
    with secret_store.locked(root):
        try:
            saved = secret_store.read_json(root, "credentials.bin", protected=True)
        except secret_store.SecretStoreError as exc:
            raise GrokError("Saved xAI Grok key could not be read. Re-enter your API key.") from exc
    key = (saved.get("api_key") or "").strip()
    if not key:
        raise GrokError("Set XAI_API_KEY or save a Grok API key in MayaKeeps' Models panel.")
    return key


def has_key() -> bool:
    try:
        return bool(api_key())
    except GrokError:
        return False


def _oauth_client_config() -> tuple[str, str, str]:
    cid = (os.environ.get("MAYAKEEPS_XAI_OAUTH_CLIENT_ID") or "").strip()
    csec = (os.environ.get("MAYAKEEPS_XAI_OAUTH_CLIENT_SECRET") or "").strip()
    issuer = (os.environ.get("MAYAKEEPS_XAI_OAUTH_ISSUER") or "").strip().rstrip("/")
    if cid:
        return cid, csec, issuer or XAI_OAUTH_ISSUER
    root = state_dir()
    try:
        if (root / "oauth_client.bin").exists():
            with secret_store.locked(root):
                saved = secret_store.read_json(root, "oauth_client.bin", protected=True)
            scid = (saved.get("client_id") or "").strip()
            scsec = (saved.get("client_secret") or "").strip()
            siss = (saved.get("issuer") or XAI_OAUTH_ISSUER).strip().rstrip("/")
            if scid:
                return scid, scsec, siss
    except (secret_store.SecretStoreError, OSError):
        pass
    return "", "", issuer or XAI_OAUTH_ISSUER


def save_oauth_config(client_id: str, client_secret: str = "", issuer: str = "") -> dict:
    cid = (client_id or "").strip()
    csec = (client_secret or "").strip()
    iss = (issuer or XAI_OAUTH_ISSUER).strip().rstrip("/")
    if not cid:
        raise GrokError("Enter an xAI OAuth Client ID.")
    parsed = urlsplit(iss)
    if parsed.scheme != "https" or not parsed.hostname:
        raise GrokError("xAI OAuth Issuer must be a valid https:// URL.")
    root = state_dir()
    with secret_store.locked(root):
        secret_store.write_json(
            root,
            "oauth_client.bin",
            {"client_id": cid, "client_secret": csec, "issuer": iss},
            protected=True,
        )
    return status()


def _read_oauth() -> dict:
    root = state_dir()
    try:
        if (root / "oauth.bin").exists():
            with secret_store.locked(root):
                return secret_store.read_json(root, "oauth.bin", protected=True)
    except (secret_store.SecretStoreError, OSError):
        pass
    return {}


def _refresh_xai_token(issuer: str, client_id: str, client_secret: str, refresh_token: str) -> dict:
    body = {
        "grant_type": "refresh_token",
        "client_id": client_id,
        "refresh_token": refresh_token,
    }
    if client_secret:
        body["client_secret"] = client_secret
    try:
        resp = httpx.post(f"{issuer}/oauth2/token", data=body, timeout=20)
        if resp.status_code in (400, 401, 403):
            raise GrokError("xAI sign-in expired or was revoked. Sign in with xAI again.")
        resp.raise_for_status()
        data = resp.json()
        if not data.get("access_token"):
            raise GrokError("xAI did not return a usable access token.")
        return data
    except GrokError:
        raise
    except (httpx.HTTPError, ValueError) as exc:
        raise GrokError("Could not refresh xAI access token. Please try again.") from exc


def has_oauth() -> bool:
    return bool(_read_oauth())


def oauth_token() -> str:
    """Return Bearer token strictly from the signed-in xAI account (never API key)."""
    acc = _read_oauth()
    if not acc:
        raise GrokError("Sign in with xAI first to use your xAI subscription.")
    if time.time() >= acc.get("expires_at", 0) - 60 or not acc.get("access_token"):
        if not acc.get("refresh_token") or not acc.get("client_id"):
            raise GrokError("xAI sign-in expired. Sign in with xAI again.")
        tokens = _refresh_xai_token(
            acc.get("issuer") or XAI_OAUTH_ISSUER,
            acc["client_id"],
            acc.get("client_secret", ""),
            acc["refresh_token"],
        )
        acc["access_token"] = tokens["access_token"]
        acc["expires_at"] = time.time() + int(tokens.get("expires_in", 3600))
        if tokens.get("refresh_token"):
            acc["refresh_token"] = tokens["refresh_token"]
        with secret_store.locked(state_dir()):
            secret_store.write_json(state_dir(), "oauth.bin", acc, protected=True)
    return acc["access_token"]


def _auth_token() -> str:
    try:
        return api_key()
    except GrokError:
        return oauth_token()


def status() -> dict:
    cid, _, _ = _oauth_client_config()
    oauth = _read_oauth()
    oauth_connected = bool(oauth)
    oauth_email = oauth.get("email", "") if oauth else ""
    env_val, env_name = _env_key()
    if env_val:
        return {
            "connected": True,
            "source": "env",
            "auth_mode": "api_key",
            "env_var": env_name,
            "email": oauth_email,
            "oauth_connected": oauth_connected,
            "oauth_email": oauth_email,
            "oauth_configured": bool(cid),
            "login": dict(_login),
            "default_model": MODEL,
            "manage_url": MANAGE_URL,
        }
    has_saved = False
    root = state_dir()
    try:
        if (root / "credentials.bin").exists():
            with secret_store.locked(root):
                has_saved = bool(
                    (secret_store.read_json(root, "credentials.bin", protected=True).get("api_key") or "").strip()
                )
    except (secret_store.SecretStoreError, OSError):
        has_saved = False
    if has_saved:
        return {
            "connected": True,
            "source": "saved",
            "auth_mode": "api_key",
            "env_var": "",
            "email": oauth_email,
            "oauth_connected": oauth_connected,
            "oauth_email": oauth_email,
            "oauth_configured": bool(cid),
            "login": dict(_login),
            "default_model": MODEL,
            "manage_url": MANAGE_URL,
        }
    if oauth:
        return {
            "connected": True,
            "source": "oauth",
            "auth_mode": "oauth",
            "env_var": "",
            "email": oauth_email,
            "oauth_connected": True,
            "oauth_email": oauth_email,
            "oauth_configured": bool(cid),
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
        "oauth_connected": False,
        "oauth_email": "",
        "oauth_configured": bool(cid),
        "login": dict(_login),
        "default_model": MODEL,
        "manage_url": MANAGE_URL,
    }


def disconnect_oauth() -> None:
    root = state_dir()
    with secret_store.locked(root):
        (root / "oauth.bin").unlink(missing_ok=True)
    _login.update(state="idle", message="")


def begin_login() -> dict:
    """Start xAI OAuth 2.0 PKCE browser sign-in against accounts.x.ai."""
    cid, csec, issuer = _oauth_client_config()
    if not cid:
        return {
            "needs_oauth_config": True,
            "message": "Enter your xAI OAuth Client ID below to sign in directly in your browser.",
        }

    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(24)
    result_box = {"done": False}

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_GET(self):
            parsed = urlsplit(self.path)
            if parsed.path != "/callback":
                self.send_response(404)
                self.end_headers()
                return
            qs = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            try:
                if qs.get("error"):
                    raise GrokError(f"xAI sign-in cancelled: {qs['error']}")
                if not secrets.compare_digest(qs.get("state", ""), state):
                    raise GrokError("xAI sign-in state mismatch.")
                code = qs.get("code", "")
                if not code:
                    raise GrokError("xAI did not return an authorization code.")
                body = {
                    "grant_type": "authorization_code",
                    "code": code,
                    "client_id": cid,
                    "code_verifier": verifier,
                    "redirect_uri": redirect_uri,
                }
                if csec:
                    body["client_secret"] = csec
                resp = httpx.post(f"{issuer}/oauth2/token", data=body, timeout=20)
                resp.raise_for_status()
                tokens = resp.json()
                acc = {
                    "source": "oauth",
                    "issuer": issuer,
                    "client_id": cid,
                    "client_secret": csec,
                    "access_token": tokens["access_token"],
                    "refresh_token": tokens.get("refresh_token", ""),
                    "expires_at": time.time() + int(tokens.get("expires_in", 3600)),
                    "email": tokens.get("email", "") or "xAI Account",
                }
                with secret_store.locked(state_dir()):
                    secret_store.write_json(state_dir(), "oauth.bin", acc, protected=True)
                models = available_models()
                from . import chatgpt

                chatgpt.auto_select_if_unconfigured("grok", models[0]["id"] if models else MODEL)
                _login.update(state="connected", message="Signed in to xAI account.")
                msg = "<h1>Signed in to xAI!</h1><p>You can close this tab and return to MayaKeeps.</p>"
                self.send_response(200)
            except Exception as exc:
                _login.update(state="error", message=str(exc))
                msg = f"<h1>xAI Sign-In Failed</h1><p>{html.escape(str(exc))}</p>"
                self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'none'")
            self.end_headers()
            self.wfile.write(msg.encode("utf-8"))
            result_box["done"] = True

    global _oauth_cancel_event
    cancel_ev = threading.Event()
    with _oauth_cancel_lock:
        if _oauth_cancel_event is not None:
            _oauth_cancel_event.set()
        _oauth_cancel_event = cancel_ev

    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    redirect_uri = f"http://127.0.0.1:{port}/callback"
    _login.update(state="pending", message="Waiting for xAI sign-in...")

    def _serve():
        server.timeout = 0.5
        deadline = time.time() + 300
        try:
            while not result_box["done"] and not cancel_ev.is_set() and time.time() < deadline:
                server.handle_request()
        finally:
            server.server_close()
            if not result_box["done"] and not cancel_ev.is_set():
                _login.update(state="idle", message="")

    threading.Thread(target=_serve, daemon=True, name="mayakeeps-xai-oauth").start()
    auth_url = f"{issuer}/oauth2/authorize?" + urlencode(
        {
            "client_id": cid,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email offline_access",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "state": state,
        }
    )
    return {"url": auth_url}


def _is_chat_model(model_id: str) -> bool:
    low = model_id.lower()
    if not low.startswith("grok"):
        return False
    return not any(tok in low for tok in _NON_CHAT_TOKENS)


def _sort_key(model: dict) -> tuple[int, str]:
    mid = model["id"]
    try:
        return (_PRIORITY_MODELS.index(mid), mid)
    except ValueError:
        return (len(_PRIORITY_MODELS), mid)


def _fetch_models(key: str) -> list[dict]:
    try:
        response = httpx.get(
            API + "/models",
            headers={"Authorization": "Bearer " + key},
            timeout=20,
        )
        if response.status_code in (401, 403):
            raise GrokError("xAI rejected that API key. Check your key in the xAI Console.")
        if response.status_code == 429:
            raise GrokError("xAI rate limit or billing quota reached. Check your xAI Console billing.")
        response.raise_for_status()
        payload = response.json()
    except GrokError:
        raise
    except (httpx.HTTPError, ValueError) as exc:
        raise GrokError("Could not reach xAI to load Grok models. Check your network and API key.") from exc

    items = payload.get("data") or payload.get("models") or []
    models = []
    for item in items:
        if not isinstance(item, dict):
            continue
        mid = (item.get("id") or "").strip()
        if not mid or not _is_chat_model(mid):
            continue
        models.append({"id": mid, "name": item.get("name") or mid})
    models.sort(key=_sort_key)
    return models


def available_models() -> list[dict]:
    return _fetch_models(_auth_token())


def save_key(key: str) -> None:
    cleaned = (key or "").strip()
    if not cleaned:
        raise GrokError("Enter an xAI Grok API key.")
    models = _fetch_models(cleaned)
    root = state_dir()
    with secret_store.locked(root):
        secret_store.write_json(root, "credentials.bin", {"api_key": cleaned}, protected=True)
    from . import chatgpt

    picked = models[0]["id"] if models else MODEL
    chatgpt.auto_select_if_unconfigured("grok", picked)


def clear_key() -> None:
    root = state_dir()
    with secret_store.locked(root):
        (root / "credentials.bin").unlink(missing_ok=True)


def _to_chat_messages(inputs: list[dict]) -> list[dict]:
    """Convert MayaKeeps messages & Responses-style tool items to Chat Completions format."""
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
            converted = convert([item], "openai")
            out.extend(converted)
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
    """Stream text deltas and tool calls from xAI Grok Chat Completions."""
    key = _auth_token()
    body: dict = {
        "model": model or MODEL,
        "messages": _to_chat_messages(inputs),
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    chat_tools = _to_chat_tools(tools)
    if chat_tools:
        body["tools"] = chat_tools

    timeout = httpx.Timeout(connect=10.0, read=180.0, write=30.0, pool=30.0)
    with usage.request("grok", body["model"]) as call:
        completed = False
        tool_accum: dict[int, dict] = {}
        try:
            with httpx.Client(timeout=timeout) as client:
                with client.stream(
                    "POST",
                    API + "/chat/completions",
                    headers={
                        "Authorization": "Bearer " + key,
                        "Content-Type": "application/json",
                    },
                    json=body,
                ) as response:
                    if response.status_code in (401, 403):
                        raise GrokError("xAI rejected your Grok API key. Check your key in Models.")
                    if response.status_code == 429:
                        raise GrokError("xAI rate limit or credit limit reached.")
                    if response.status_code == 400:
                        raise GrokError("xAI rejected the request or selected Grok model.")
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
        except GrokError:
            call.status = "error"
            raise
        except httpx.HTTPError as exc:
            call.status = "error"
            raise GrokError("Could not reach xAI Grok right now. Please try again.") from exc


def stream(messages: list[dict], model: str, max_chars: int | None = None):
    total = 0
    for kind, value in respond(messages, model):
        if kind == "text":
            if max_chars is not None and total + len(value) > max_chars:
                rem = max_chars - total
                if rem > 0:
                    yield value[:rem]
                return
            total += len(value)
            yield value
