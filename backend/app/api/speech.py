"""Hovorenie: hodnotenie výslovnosti nahrávky voči položke obsahu."""

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

from app.api.deps import AppSettings, CurrentUser
from app.languages import LanguageRegistry
from app.services import pronunciation

router = APIRouter(tags=["speech"])


class SpeechStatus(BaseModel):
    pronunciation: bool


@router.get("/speech/status", response_model=SpeechStatus)
def speech_status(settings: AppSettings, user: CurrentUser) -> SpeechStatus:
    """Je zapnuté hodnotenie výslovnosti? (Frontend podľa toho ukáže mikrofón.)"""
    return SpeechStatus(pronunciation=settings.pronunciation_enabled)


@router.post("/speech/assess", response_model=pronunciation.Assessment)
async def assess(
    language: str, key: str, request: Request, settings: AppSettings, user: CurrentUser
) -> pronunciation.Assessment:
    """Telo požiadavky je WAV (16 kHz, mono, 16 bit); text na porovnanie sa vezme z položky."""
    if not settings.pronunciation_enabled:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Výslovnosť nie je nastavená.")
    registry: LanguageRegistry = request.app.state.languages
    lang = registry.language(language)
    ref = lang.items.get(key) if lang else None
    if lang is None or ref is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Položka neexistuje.")
    audio = await request.body()
    if not audio.startswith(b"RIFF") or len(audio) > pronunciation.MAX_AUDIO_BYTES:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "Nahrávka musí byť WAV a kratšia ako 30 s."
        )
    try:
        # Volanie Azure je blokujúce, preto beží mimo slučky udalostí.
        return await run_in_threadpool(
            pronunciation.assess,
            settings,
            audio,
            ref.item.spoken_text(lang.info.word_spacing),
            lang.info.speech_locale or lang.info.code,
        )
    except pronunciation.PronunciationError as error:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(error)) from error
