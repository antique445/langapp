"""Plánovanie opakovaní algoritmom FSRS.

Knižnica `fsrs` počíta, kedy sa má karta znovu zobraziť. Tento modul
prekladá medzi jej objektom Card a naším databázovým modelom ReviewCard.
"""

from datetime import datetime

from fsrs import Card, Rating, Scheduler, State

from app.core.db import utcnow
from app.models import ReviewCard, ReviewLog

_scheduler = Scheduler()


def _to_fsrs(card: ReviewCard) -> Card:
    # Nová, ešte neuložená karta nemá vyplnené predvolené hodnoty z databázy.
    if card.state is None:
        return Card(card_id=card.id, due=card.due)
    return Card(
        card_id=card.id,
        state=State(card.state),
        step=card.step,
        stability=card.stability,
        difficulty=card.difficulty,
        due=card.due,
        last_review=card.last_review,
    )


def review(
    card: ReviewCard,
    rating: Rating,
    now: datetime | None = None,
    duration_ms: int | None = None,
    record: bool = True,
) -> ReviewLog | None:
    """Zapíše opakovanie: aktualizuje kartu a vráti nový záznam do histórie.

    Záznam sa pridá ku karte; uloženie (commit) je na volajúcom.
    S `record=False` sa len naplánuje ďalší termín bez záznamu do histórie
    (prvé zaradenie po lekcii nie je skutočné opakovanie a skreslilo by štatistiky).
    """
    now = now or utcnow()
    updated, _ = _scheduler.review_card(_to_fsrs(card), rating, review_datetime=now)

    card.state = updated.state.value
    card.step = updated.step
    card.stability = updated.stability
    card.difficulty = updated.difficulty
    card.due = updated.due
    card.last_review = updated.last_review

    if not record:
        return None
    log = ReviewLog(rating=rating.value, reviewed_at=now, duration_ms=duration_ms)
    card.logs.append(log)
    return log
