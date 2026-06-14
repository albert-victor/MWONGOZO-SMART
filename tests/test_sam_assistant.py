"""SAM assistant knowledge and API status."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app import app
from mwongozo_smart.services.sam_knowledge import build_sam_system_prompt, sam_knowledge_meta
from mwongozo_smart.services.sam_openrouter import is_openrouter_configured


client = TestClient(app)


def test_sam_system_prompt_bilingual():
    sw = build_sam_system_prompt("sw")
    en = build_sam_system_prompt("en")
    assert "SAM" in sw and "MWONGOZO SMART" in sw
    assert "HESLB" in sw and "TCU" in sw
    assert "SAM" in en and "MWONGOZO SMART" in en
    assert len(sw) > 500
    assert "Dar es Salaam" in sw or "Mwanza" in sw


def test_sam_knowledge_meta():
    meta = sam_knowledge_meta()
    assert meta["programmes"] > 0
    assert meta["institutions"] > 0
    assert meta["regions"] > 0


def test_assistant_status_endpoint():
    response = client.get("/assistant/status")
    assert response.status_code == 200
    data = response.json()
    assert "ai_enabled" in data
    assert data["ai_enabled"] is is_openrouter_configured()
    assert data["knowledge"]["programmes"] > 0


def test_assistant_chat_without_key_returns_503(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    response = client.post(
        "/assistant/chat",
        json={"message": "Hujambo", "language": "sw"},
    )
    if not is_openrouter_configured():
        assert response.status_code == 503
