from datetime import timedelta

from fsrs import Rating

from app.core.db import utcnow
from app.models import ReviewCard, Skill
from app.services import srs


def make_card(db, user) -> ReviewCard:
    card = ReviewCard(user_id=user.id, language="ja", item_key="hiragana:a", skill=Skill.READING)
    db.add(card)
    db.commit()
    return card


def test_good_answer_moves_due_date_forward(db, user):
    card = make_card(db, user)
    now = utcnow()
    srs.review(card, Rating.Good, now=now, duration_ms=2500)
    db.commit()

    db.refresh(card)
    assert card.due > now
    assert card.last_review == now
    assert card.stability is not None
    assert len(card.logs) == 1
    assert card.logs[0].rating == Rating.Good.value
    assert card.logs[0].duration_ms == 2500


def test_easy_is_scheduled_later_than_again(db, user):
    now = utcnow()
    again = make_card(db, user)
    easy = ReviewCard(user_id=user.id, language="ja", item_key="hiragana:i", skill=Skill.READING)
    db.add(easy)
    db.commit()

    srs.review(again, Rating.Again, now=now)
    srs.review(easy, Rating.Easy, now=now)
    assert easy.due > again.due


def test_repeated_good_answers_grow_interval(db, user):
    card = make_card(db, user)
    now = utcnow()
    intervals = []
    for _ in range(4):
        srs.review(card, Rating.Good, now=now)
        intervals.append(card.due - now)
        now = card.due
    assert intervals[-1] > intervals[0]
    assert intervals[-1] >= timedelta(days=1)


def test_skill_is_stored_as_text(db, user):
    make_card(db, user)
    raw = db.connection().exec_driver_sql("SELECT skill FROM review_cards").scalar()
    assert raw == "reading"
