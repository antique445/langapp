"""Učenie a opakovanie nad obsahom jazyka.

Spája obsah (položky v súboroch) s pokrokom používateľa (karty v databáze).
"""

import random
from datetime import datetime

from fsrs import Rating
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db import utcnow
from app.languages import Group, Item, Language
from app.models import ReviewCard, User
from app.services import srs


def learned_keys(db: Session, user: User, language: str) -> set[str]:
    """Kľúče položiek, ktoré už používateľ má medzi kartami."""
    rows = db.scalars(
        select(ReviewCard.item_key)
        .where(ReviewCard.user_id == user.id, ReviewCard.language == language)
        .distinct()
    )
    return set(rows)


def learn_group(db: Session, user: User, language: str, group: Group) -> int:
    """Po lekcii vytvorí karty pre všetky položky skupiny a zručnosti.

    Lekcia už obsahovala cvičenia, preto sa každá nová karta hneď ohodnotí
    ako „dobre“: prvé opakovanie tak príde o pár minút, nie okamžite.
    Vráti počet nových kariet; opakované volanie nič nezdvojí.
    """
    existing = {
        (card.item_key, card.skill)
        for card in db.scalars(
            select(ReviewCard).where(
                ReviewCard.user_id == user.id,
                ReviewCard.language == language,
                ReviewCard.item_key.in_([item.key for item in group.items]),
            )
        )
    }
    now = utcnow()
    created = 0
    for item in group.items:
        for skill in item.skills:
            if (item.key, skill) in existing:
                continue
            card = ReviewCard(
                user_id=user.id, language=language, item_key=item.key, skill=skill, due=now
            )
            db.add(card)
            srs.review(card, Rating.Good, now=now, record=False)
            created += 1
    db.commit()
    return created


def due_cards(
    db: Session, user: User, language: str, limit: int, now: datetime | None = None
) -> list[ReviewCard]:
    now = now or utcnow()
    return list(
        db.scalars(
            select(ReviewCard)
            .where(
                ReviewCard.user_id == user.id,
                ReviewCard.language == language,
                ReviewCard.due <= now,
            )
            .order_by(ReviewCard.due)
            .limit(limit)
        )
    )


def summary(db: Session, user: User, language: str) -> dict:
    now = utcnow()
    base = select(func.count()).where(
        ReviewCard.user_id == user.id, ReviewCard.language == language
    )
    next_due = db.scalar(
        select(func.min(ReviewCard.due)).where(
            ReviewCard.user_id == user.id,
            ReviewCard.language == language,
            ReviewCard.due > now,
        )
    )
    return {
        "due": db.scalar(base.where(ReviewCard.due <= now)) or 0,
        "total": db.scalar(base) or 0,
        "next_due": next_due,
    }


def distractors(language: Language, item: Item, count: int = 3) -> list[Item]:
    """Iné položky z toho istého balíčka ako nesprávne možnosti pri výbere odpovede.

    Vyberá len položky s inou výslovnosťou aj zápisom (じ a ぢ znejú rovnako).
    Pri kanji vynechá znaky z príkladového slova (pri počúvaní by boli tiež správne).
    """
    ref = language.items[item.key]
    heard = item.examples[0].text if item.kind == "kanji" and item.examples else ""
    pool = [
        other
        for group in ref.deck.groups
        for other in group.items
        if other.reading != item.reading and other.text != item.text and other.text not in heard
    ]
    # Prednostne z tej istej skupiny (podobné znaky sa ľahšie mýlia), potom ostatné.
    same_group = [other for other in pool if other in ref.group.items]
    rest = [other for other in pool if other not in ref.group.items]
    random.shuffle(same_group)
    random.shuffle(rest)
    chosen: list[Item] = []
    seen_readings: set[str] = set()
    for other in same_group + rest:
        if other.reading in seen_readings:
            continue
        seen_readings.add(other.reading)
        chosen.append(other)
        if len(chosen) == count:
            break
    return chosen


def speaking_items(language: Language, learned: set[str], count: int = 10) -> list[Item]:
    """Naučené vety na precvičenie hovorenia (povedz vetu podľa prekladu).

    Prednosť majú vety z gramatiky a textov; kým ich je málo, doplnia sa slovíčka.
    """
    refs = [language.items[key] for key in learned if key in language.items]
    sentences = [ref.item for ref in refs if ref.item.kind in ("sentences", "texts")]
    words = [ref.item for ref in refs if ref.item.kind == "words" and ref.item.meaning]
    chosen = random.sample(sentences, min(count, len(sentences)))
    if len(chosen) < count:
        chosen += random.sample(words, min(count - len(chosen), len(words)))
    return chosen
