"""SAM assistant API — OpenRouter with safe fallback signal."""

from __future__ import annotations

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from mwongozo_smart.services.sam_knowledge import sam_knowledge_meta
from mwongozo_smart.services.sam_openrouter import generate_sam_reply, is_openrouter_configured

sam_router = APIRouter(prefix="/assistant", tags=["assistant"])


class SamHistoryTurn(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=2000)


class SamChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: str = Field(default="sw", pattern="^(sw|en)$")
    history: list[SamHistoryTurn] = Field(default_factory=list)


class SamChatResponse(BaseModel):
    reply: str
    source: str
    model: str | None = None


class SamStatusResponse(BaseModel):
    ai_enabled: bool
    model: str | None = None
    knowledge: dict[str, int]


@sam_router.get("/status", response_model=SamStatusResponse)
async def sam_status() -> SamStatusResponse:
    import os

    model = os.getenv("OPENROUTER_MODEL") if is_openrouter_configured() else None
    return SamStatusResponse(
        ai_enabled=is_openrouter_configured(),
        model=model,
        knowledge=sam_knowledge_meta(),
    )


@sam_router.post("/chat", response_model=SamChatResponse)
async def sam_chat(payload: SamChatRequest) -> SamChatResponse:
    if not is_openrouter_configured():
        raise HTTPException(
            status_code=503,
            detail="SAM AI is not configured. Set OPENROUTER_API_KEY on the server.",
        )
    try:
        import os

        reply = await generate_sam_reply(
            payload.message,
            language=payload.language,
            history=[item.model_dump() for item in payload.history],
        )
        return SamChatResponse(
            reply=reply,
            source="openrouter",
            model=os.getenv("OPENROUTER_MODEL"),
        )
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text[:240] if exc.response is not None else str(exc)
        raise HTTPException(status_code=502, detail=f"OpenRouter error: {detail}") from exc
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=502, detail=f"SAM AI failed: {exc}") from exc
