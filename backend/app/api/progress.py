"""Prehľad pokroku (sledovanie pokroku z CLAUDE.md)."""

from fastapi import APIRouter, HTTPException, Query, Request, status
from pydantic import BaseModel

from app.api.deps import CurrentUser, DbSession
from app.languages import LanguageRegistry
from app.services import progress as progress_service

router = APIRouter(tags=["progress"])


class DeckProgress(BaseModel):
    id: str
    title: str
    learned: int
    total: int


class DayStats(BaseModel):
    date: str
    reviews: int
    correct: int


class Progress(BaseModel):
    learned_items: int
    total_items: int
    due_now: int
    reviews_30d: int
    success_rate_30d: float | None
    decks: list[DeckProgress]
    daily: list[DayStats]


@router.get("/progress", response_model=Progress)
def get_progress(
    request: Request,
    db: DbSession,
    user: CurrentUser,
    language: str = Query(min_length=2),
    tz_offset: int = Query(default=0, ge=-14 * 60, le=14 * 60),
) -> Progress:
    registry: LanguageRegistry = request.app.state.languages
    lang = registry.language(language)
    if lang is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Jazyk neexistuje.")
    return Progress(**progress_service.progress(db, user, lang, tz_offset))
