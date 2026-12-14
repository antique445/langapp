"""Hodnotenie výslovnosti cez Azure Speech (REST API pre krátke nahrávky).

Prehliadač nahrá hlas, prevedie ho na WAV (16 kHz, mono, 16 bit) a pošle backendu.
Backend ho prepošle do Azure spolu s textom, ktorý sa mal povedať (ReferenceText),
a vráti skóre: celkové, presnosť, plynulosť, úplnosť a presnosť jednotlivých slov.

Dokumentácia: https://learn.microsoft.com/azure/ai-services/speech-service/rest-speech-to-text-short
"""

import base64
import json
from typing import Any

import httpx
from pydantic import BaseModel

from app.core.config import Settings

# Azure prijme najviac 30 s nahrávky pri hodnotení výslovnosti (16 kHz × 2 B × 30 s ≈ 1 MB).
MAX_AUDIO_BYTES = 1_100_000
TIMEOUT_SECONDS = 30


class PronunciationError(Exception):
    """Azure nie je nastavený alebo neodpovedal správne."""


class WordScore(BaseModel):
    word: str
    accuracy: float | None
    # None, Omission (vynechané), Insertion (navyše), Mispronunciation (zle vyslovené)
    error: str


class Assessment(BaseModel):
    recognized: bool
    # Čo Azure rozpoznal (pre kontrolu, čo naozaj zaznelo).
    text: str = ""
    score: float | None = None  # celkové skóre výslovnosti 0–100
    accuracy: float | None = None
    fluency: float | None = None
    completeness: float | None = None
    words: list[WordScore] = []


def endpoint(settings: Settings) -> str:
    if settings.azure_speech_endpoint:
        return settings.azure_speech_endpoint
    return (
        f"https://{settings.azure_speech_region}.stt.speech.microsoft.com"
        "/speech/recognition/conversation/cognitiveservices/v1"
    )


def assessment_header(reference_text: str) -> str:
    """Parametre hodnotenia ako Base64 JSON (hlavička Pronunciation-Assessment)."""
    params = {
        "ReferenceText": reference_text,
        "GradingSystem": "HundredMark",
        # Pri japončine Azure nevracia fonémy, preto stačí hodnotenie po slovách.
        "Granularity": "Word",
        "Dimension": "Comprehensive",
        "EnableMiscue": "True",
    }
    return base64.b64encode(json.dumps(params, ensure_ascii=False).encode("utf-8")).decode()


def _call_azure(url: str, params: dict[str, str], headers: dict[str, str], audio: bytes) -> Any:
    """Samotné volanie Azure (v testoch sa nahrádza)."""
    response = httpx.post(
        url, params=params, headers=headers, content=audio, timeout=TIMEOUT_SECONDS
    )
    if response.status_code != 200:
        raise PronunciationError(f"Azure vrátil {response.status_code}: {response.text[:200]}")
    return response.json()


def _score(source: dict[str, Any], name: str) -> float | None:
    value = source.get(name)
    return round(float(value), 1) if value is not None else None


def parse(result: dict[str, Any]) -> Assessment:
    """Prevedie odpoveď Azure na Assessment.

    Skóre bývajú priamo v NBest[0]; staršie verzie ich majú vo vnorenom
    objekte PronunciationAssessment, preto sa skúšajú oba tvary.
    """
    if result.get("RecognitionStatus") != "Success" or not result.get("NBest"):
        return Assessment(recognized=False)
    best = result["NBest"][0]
    scores = best.get("PronunciationAssessment", best)
    words = []
    for word in best.get("Words", []):
        word_scores = word.get("PronunciationAssessment", word)
        words.append(
            WordScore(
                word=word.get("Word", ""),
                accuracy=_score(word_scores, "AccuracyScore"),
                error=word_scores.get("ErrorType", "None"),
            )
        )
    return Assessment(
        recognized=True,
        text=best.get("Display") or result.get("DisplayText", ""),
        score=_score(scores, "PronScore"),
        accuracy=_score(scores, "AccuracyScore"),
        fluency=_score(scores, "FluencyScore"),
        completeness=_score(scores, "CompletenessScore"),
        words=words,
    )


def assess(settings: Settings, audio: bytes, reference_text: str, locale: str) -> Assessment:
    """Ohodnotí nahrávku `audio` (WAV 16 kHz mono) voči textu `reference_text`."""
    if not settings.pronunciation_enabled or settings.azure_speech_key is None:
        raise PronunciationError("Hodnotenie výslovnosti nie je nastavené.")
    headers = {
        "Ocp-Apim-Subscription-Key": settings.azure_speech_key.get_secret_value(),
        "Content-Type": "audio/wav; codecs=audio/pcm; samplerate=16000",
        "Accept": "application/json",
        "Pronunciation-Assessment": assessment_header(reference_text),
    }
    params = {"language": locale, "format": "detailed"}
    try:
        result = _call_azure(endpoint(settings), params, headers, audio)
    except httpx.HTTPError as error:
        raise PronunciationError(f"Azure je nedostupný: {error}") from error
    return parse(result)
