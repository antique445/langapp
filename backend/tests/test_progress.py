from datetime import timedelta

from fsrs import Rating

from app.core.db import utcnow
from app.models import ReviewCard, ReviewLog
from tests.conftest import make_all_due


def test_progress_requires_login(client):
    assert client.get("/api/progress?language=ja").status_code == 401


def test_empty_progress(logged_in):
    data = logged_in.get("/api/progress?language=ja").json()
    assert data["learned_items"] == 0
    assert data["total_items"] > 400
    assert data["reviews_30d"] == 0
    assert data["success_rate_30d"] is None
    assert len(data["daily"]) == 30
    assert data["decks"][0] == {"id": "hiragana", "title": "Hiragana", "learned": 0, "total": 104}


def test_lesson_does_not_count_as_review(logged_in, db):
    logged_in.post("/api/languages/ja/decks/hiragana/groups/a/learn")
    data = logged_in.get("/api/progress?language=ja").json()
    assert data["learned_items"] == 5
    assert data["decks"][0]["learned"] == 5
    assert data["reviews_30d"] == 0
    assert db.query(ReviewLog).count() == 0


def test_reviews_are_counted_per_day(logged_in, db):
    logged_in.post("/api/languages/ja/decks/hiragana/groups/a/learn")
    make_all_due(db)
    cards = logged_in.get("/api/reviews/due?language=ja&limit=3").json()
    logged_in.post(f"/api/reviews/{cards[0]['card_id']}", json={"rating": Rating.Good.value})
    logged_in.post(f"/api/reviews/{cards[1]['card_id']}", json={"rating": Rating.Again.value})

    # Jedno staršie opakovanie spred 3 dní.
    card = db.get(ReviewCard, cards[2]["card_id"])
    card.logs.append(ReviewLog(rating=3, reviewed_at=utcnow() - timedelta(days=3)))
    db.commit()

    data = logged_in.get("/api/progress?language=ja").json()
    assert data["reviews_30d"] == 3
    assert data["success_rate_30d"] == 2 / 3
    assert data["daily"][-1]["reviews"] == 2
    assert data["daily"][-1]["correct"] == 1
    assert data["daily"][-4]["reviews"] == 1
    assert data["due_now"] == 13


def test_timezone_shifts_days(logged_in, db):
    logged_in.post("/api/languages/ja/decks/hiragana/groups/a/learn")
    card = db.query(ReviewCard).first()
    # Opakovanie tesne pred polnocou UTC; v UTC+2 je to už nasledujúci deň.
    today_utc = utcnow().replace(hour=23, minute=30, second=0, microsecond=0) - timedelta(days=1)
    card.logs.append(ReviewLog(rating=3, reviewed_at=today_utc))
    db.commit()
    utc = logged_in.get("/api/progress?language=ja&tz_offset=0").json()["daily"]
    plus2 = logged_in.get("/api/progress?language=ja&tz_offset=-120").json()["daily"]
    assert utc[-2]["reviews"] == 1
    assert plus2[-1]["reviews"] == 1
