"""Tests for GitHub Copilot subscription integration across MayaKeeps and Keepsake."""
from __future__ import annotations

from fastapi.testclient import TestClient

from mayakeeps import chatgpt, copilot, providers, usage
from mayakeeps.scrapbook.server import ai_illustrator, app as sb_app


def test_copilot_pricing_is_zero_cost_subscription():
    rates, mode = usage.lookup_pricing("copilot", "gpt-4.1")
    assert rates == (0.0, 0.0, 0.0)
    assert mode == "subscription"


def test_copilot_registered_in_valid_providers_and_status(tmp_path, monkeypatch):
    monkeypatch.setenv("MAYAKEEPS_COPILOT_DIR", str(tmp_path / "copilot"))
    monkeypatch.delenv("GITHUB_COPILOT_TOKEN", raising=False)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    assert "copilot" in chatgpt.VALID_PROVIDERS
    st = copilot.status()
    assert st["connected"] is False

    monkeypatch.setenv("GITHUB_COPILOT_TOKEN", "gho_test_token")
    st_env = copilot.status()
    assert st_env["connected"] is True
    assert st_env["source"] == "env"


def test_copilot_verify_provider_and_keepsake_catalog(tmp_path, monkeypatch):
    monkeypatch.setenv("MAYAKEEPS_COPILOT_DIR", str(tmp_path / "copilot"))
    monkeypatch.setattr(
        copilot,
        "available_models",
        lambda: [{"id": "gpt-4.1", "name": "GPT-4.1"}, {"id": "claude-sonnet-4", "name": "Claude Sonnet 4"}],
    )
    res = providers.verify_provider("copilot")
    assert res["ok"] is True
    assert res["provider"] == "copilot"
    assert res["model_count"] == 2

    # Copilot should appear in Keepsake text models (at $0) and NOT in image models
    text_providers = {m["provider"] for m in ai_illustrator.PROVIDER_CATALOG["text_models"]}
    img_providers = {m["provider"] for m in ai_illustrator.PROVIDER_CATALOG["image_models"]}
    assert "copilot" in text_providers
    assert "copilot" not in img_providers

    monkeypatch.setattr(sb_app.db, "DB_PATH", tmp_path / "sb.db")
    monkeypatch.setattr(copilot, "status", lambda: {"connected": True, "auth_mode": "oauth", "source": "oauth", "email": "octocat"})
    client = TestClient(sb_app.app)
    health = client.get("/api/health").json()
    assert health["copilot_configured"] is True
    assert health["provider_auth"]["copilot"]["connected"] is True

    patched = client.patch("/api/settings", json={"text_model": "copilot-plan"}).json()
    assert patched["settings"]["text_provider"] == "copilot"
    assert patched["pricing"]["analysis_est_usd"] == 0.0
