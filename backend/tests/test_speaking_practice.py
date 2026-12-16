"""Hovorenie: výber naučených viet na precvičenie."""


def test_speaking_needs_learned_items(logged_in):
    response = logged_in.get("/api/languages/ja/speaking")
    assert response.status_code == 200
    assert response.json() == []


def test_speaking_prefers_sentences(logged_in):
    logged_in.post("/api/languages/ja/decks/n5-basics/groups/greetings/learn")
    logged_in.post("/api/languages/ja/decks/n5-grammar/groups/desu/learn")
    items = logged_in.get("/api/languages/ja/speaking?count=8").json()
    assert len(items) == 8
    kinds = [item["kind"] for item in items]
    # Viet z lekcie です je menej ako 8, zvyšok doplnia slovíčka; vety idú prvé.
    sentences = kinds.count("sentences")
    assert sentences >= 1 and kinds[:sentences] == ["sentences"] * sentences
    assert set(kinds[sentences:]) <= {"words"}


def test_speaking_unknown_language(logged_in):
    assert logged_in.get("/api/languages/xx/speaking").status_code == 404
