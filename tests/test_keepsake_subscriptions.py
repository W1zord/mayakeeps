"""Tests for Gemini Subscription and xAI / Grok Subscription options in Keepsake."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from mayakeeps import gemini, grok
from mayakeeps.scrapbook.server import ai_illustrator, app as sb_app


def test_keepsake_catalog_includes_gemini_and_grok_subscriptions():
    text_ids = {(m["provider"], m["id"]): m for m in ai_illustrator.PROVIDER_CATALOG["text_models"]}
    img_ids = {(m["provider"], m["id"]): m for m in ai_illustrator.PROVIDER_CATALOG["image_models"]}

    assert ("gemini_sub", "gemini-sub-plan") in text_ids
    assert ("grok_sub", "grok-sub-plan") in text_ids
    assert text_ids[("gemini_sub", "gemini-sub-plan")]["est_per_day_usd"] == 0.0
    assert text_ids[("grok_sub", "grok-sub-plan")]["est_per_day_usd"] == 0.0

    assert ("gemini_sub", "gemini-sub-image") in img_ids
    assert ("grok_sub", "grok-sub-image") in img_ids
    assert img_ids[("gemini_sub", "gemini-sub-image")]["per_image_usd"] == 0.0
    assert img_ids[("grok_sub", "grok-sub-image")]["per_image_usd"] == 0.0


def test_keepsake_health_and_settings_support_subscription_providers(tmp_path, monkeypatch):
    monkeypatch.setenv("MAYAKEEPS_GEMINI_DIR", str(tmp_path / "gemini"))
    monkeypatch.setenv("MAYAKEEPS_GROK_DIR", str(tmp_path / "grok"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.delenv("GROK_API_KEY", raising=False)
    monkeypatch.setattr(sb_app.db, "DB_PATH", tmp_path / "scrapbook_test.db")

    monkeypatch.setattr(gemini, "has_oauth", lambda: True)
    monkeypatch.setattr(grok, "has_oauth", lambda: True)

    client = TestClient(sb_app.app)
    health = client.get("/api/health").json()
    assert health["gemini_sub_configured"] is True
    assert health["grok_sub_configured"] is True
    assert "gemini_sub" in health["provider_auth"]
    assert "grok_sub" in health["provider_auth"]

    patched = client.patch(
        "/api/settings",
        json={"text_model": "gemini-sub-plan", "image_model": "grok-sub-image"},
    ).json()
    assert patched["settings"]["text_provider"] == "gemini_sub"
    assert patched["settings"]["image_provider"] == "grok_sub"
    assert patched["pricing"]["analysis_est_usd"] == 0.0
    assert patched["pricing"]["image_1k_usd"] == 0.0


def test_oauth_helpers_do_not_silently_use_api_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("MAYAKEEPS_GEMINI_DIR", str(tmp_path / "gemini"))
    monkeypatch.setenv("MAYAKEEPS_GROK_DIR", str(tmp_path / "grok"))
    monkeypatch.setenv("GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setenv("XAI_API_KEY", "fake-xai-key")

    assert gemini.has_oauth() is False
    assert grok.has_oauth() is False
    with pytest.raises(gemini.GeminiError):
        gemini.oauth_headers()
    with pytest.raises(grok.GrokError):
        grok.oauth_token()


def test_in_app_oauth_config_for_gemini_and_grok(tmp_path, monkeypatch):
    from mayakeeps import config, web

    monkeypatch.setenv("MAYAKEEPS_GEMINI_DIR", str(tmp_path / "gemini"))
    monkeypatch.setenv("MAYAKEEPS_GROK_DIR", str(tmp_path / "grok"))
    monkeypatch.delenv("MAYAKEEPS_GOOGLE_OAUTH_CLIENT_ID", raising=False)
    monkeypatch.delenv("MAYAKEEPS_XAI_OAUTH_CLIENT_ID", raising=False)
    monkeypatch.setattr(gemini, "_adc_path", lambda: None)
    monkeypatch.setattr(gemini, "_gcloud_bin", lambda: None)
    monkeypatch.setattr(config, "WEB_AUTH_TOKEN", "")

    client = TestClient(web.app)

    # Without OAuth config, login prompts for inline in-app setup instead of crashing
    r_gem = client.post("/models/gemini/login").json()
    assert r_gem["needs_oauth_config"] is True
    r_grok = client.post("/models/grok/login").json()
    assert r_grok["needs_oauth_config"] is True

    # Saving encrypted OAuth config via in-app endpoints enables oauth_configured
    s_gem = client.post(
        "/models/gemini/oauth-config",
        json={"client_id": "test-google-cid.apps.googleusercontent.com", "client_secret": "sec"},
    )
    assert s_gem.status_code == 200
    assert s_gem.json()["oauth_configured"] is True

    s_grok = client.post(
        "/models/grok/oauth-config",
        json={"client_id": "test-xai-cid", "issuer": "https://accounts.x.ai"},
    )
    assert s_grok.status_code == 200
    assert s_grok.json()["oauth_configured"] is True
