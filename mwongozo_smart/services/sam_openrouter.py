"""OpenRouter-backed chat completions for SAM assistant."""

from __future__ import annotations

import os
from typing import Any

import httpx

from mwongozo_smart.services.sam_knowledge import build_sam_system_prompt
from mwongozo_smart.services.sam_text import sanitize_sam_reply

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "google/gemini-2.0-flash-001"
MAX_HISTORY_TURNS = 6
REQUEST_TIMEOUT_SEC = 45.0


def is_openrouter_configured() -> bool:
    return bool(os.getenv("OPENROUTER_API_KEY", "").strip())


def _normalize_language(language: str) -> str:
    return "en" if language == "en" else "sw"


def _trim_history(history: list[dict[str, str]] | None) -> list[dict[str, str]]:
    if not history:
        return []
    cleaned: list[dict[str, str]] = []
    for item in history[-(MAX_HISTORY_TURNS * 2) :]:
        role = str(item.get("role", "")).strip().lower()
        content = str(item.get("content", "")).strip()
        if role not in {"user", "assistant"} or not content:
            continue
        cleaned.append({"role": role, "content": content[:2000]})
    return cleaned


async def generate_sam_reply(
    message: str,
    *,
    language: str = "sw",
    history: list[dict[str, str]] | None = None,
) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not configured")

    lang = _normalize_language(language)
    model = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    user_text = message.strip()
    if not user_text:
        raise ValueError("Message is required")

    lang_note = (
        "[Respond in English only — UI language toggle is English. Plain text, no markdown or emojis.]"
        if lang == "en"
        else "[Jibu kwa Kiswahili tu — kichupo cha lugha ni Kiswahili. Maandishi ya kawaida, bila markdown wala emoji.]"
    )

    messages: list[dict[str, str]] = [
        {"role": "system", "content": build_sam_system_prompt(lang)},
    ]
    messages.extend(_trim_history(history))
    messages.append({"role": "user", "content": f"{lang_note}\n\n{user_text}"})

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": os.getenv("OPENROUTER_HTTP_REFERER", "https://mwongozo-smart.local"),
        "X-Title": os.getenv("OPENROUTER_APP_TITLE", "MWONGOZO SMART"),
    }

    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": 0.35,
        "max_tokens": 900,
    }

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SEC) as client:
        response = await client.post(OPENROUTER_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("OpenRouter returned no choices")
    content = (choices[0].get("message") or {}).get("content")
    if not content or not str(content).strip():
        raise RuntimeError("OpenRouter returned empty content")
    return sanitize_sam_reply(str(content))
