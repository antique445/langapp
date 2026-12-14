"""Štatistiky pokroku používateľa v jednom jazyku."""

from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.db import utcnow
from app.languages import Language
from app.models import ReviewCard, ReviewLog, User

DAYS = 30


def progress(db: Session, user: User, language: Language, tz_offset_minutes: int = 0) -> dict:
    """Súhrn pokroku.

    `tz_offset_minutes` je posun časovej zóny prehliadača tak, ako ho vracia
    JavaScript `Date.getTimezoneOffset()` (UTC − miestny čas v minútach);
    podľa neho sa opakovania zaradia do miestnych dní.
    """
    code = language.info.code
    now = utcnow()
    offset = timedelta(minutes=tz_offset_minutes)

    learned = set(
        db.scalars(
            select(ReviewCard.item_key)
            .where(ReviewCard.user_id == user.id, ReviewCard.language == code)
            .distinct()
        )
    )
    due_now = db.scalar(
        select(func.count()).where(
            ReviewCard.user_id == user.id,
            ReviewCard.language == code,
            ReviewCard.due <= now,
        )
    )

    decks = []
    for deck in language.decks.values():
        keys = [item.key for group in deck.groups for item in group.items]
        decks.append(
            {
                "id": deck.id,
                "title": deck.title,
                "learned": sum(1 for key in keys if key in learned),
                "total": len(keys),
            }
        )

    # Opakovania za posledných 30 miestnych dní (vrátane dneška).
    today = (now - offset).date()
    first_day = today - timedelta(days=DAYS - 1)
    logs = db.execute(
        select(ReviewLog.reviewed_at, ReviewLog.rating)
        .join(ReviewCard)
        .where(
            ReviewCard.user_id == user.id,
            ReviewCard.language == code,
            ReviewLog.reviewed_at >= now - timedelta(days=DAYS + 1),
        )
    ).all()
    per_day: dict[date, list[int]] = {first_day + timedelta(days=i): [0, 0] for i in range(DAYS)}
    for reviewed_at, rating in logs:
        day = (reviewed_at - offset).date()
        if day in per_day:
            per_day[day][0] += 1
            per_day[day][1] += 1 if rating > 1 else 0  # 1 = znovu (nevedel), ostatné = vedel

    reviews = sum(total for total, _ in per_day.values())
    correct = sum(ok for _, ok in per_day.values())
    return {
        "learned_items": len(learned & set(language.items)),
        "total_items": len(language.items),
        "due_now": due_now or 0,
        "reviews_30d": reviews,
        "success_rate_30d": correct / reviews if reviews else None,
        "decks": decks,
        "daily": [
            {"date": day.isoformat(), "reviews": total, "correct": ok}
            for day, (total, ok) in sorted(per_day.items())
        ],
    }
