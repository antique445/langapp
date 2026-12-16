"""Španielčina: jazyk v latinke (písanie na klávesnici, vety s medzerami)."""

from app.core.config import get_settings
from app.languages.registry import LanguageRegistry


def spanish():
    return LanguageRegistry(get_settings().languages_dir).language("es")


def test_spanish_language_settings():
    info = spanish().info
    assert info.speech_locale == "es-ES" and info.level_system == "CEFR"
    assert info.writing == "typing" and info.word_spacing is True
    assert "ñ" in info.keyboard and "¿" in info.keyboard


def test_spanish_decks():
    language = spanish()
    assert list(language.decks) == ["es-sounds", "es-a1-basics", "es-a1-grammar"]
    words = [
        item
        for deck_id in ("es-sounds", "es-a1-basics")
        for group in language.decks[deck_id].groups
        for item in group.items
    ]
    assert len(words) == 153
    # Latinka sa píše na klávesnici: bez ťahov, bez povinnej výslovnosti v latinke.
    assert all(not item.char_strokes and item.meaning for item in words)
    assert language.items["vocab:mañana"].item.text == "mañana"
    assert len(language.decks["es-a1-grammar"].groups) == 12


def test_spanish_sentence_is_spoken_with_spaces():
    item = spanish().items["grammar:ser-1"].item
    assert item.text == "Yo soy estudiante."
    assert item.spoken_text(word_spacing=True) == "Yo soy estudiante."
    assert item.spoken_text() == "Yosoyestudiante."


def test_api_returns_spanish_settings(client):
    languages = {lang["code"]: lang for lang in client.get("/api/languages").json()}
    assert languages["ja"]["word_spacing"] is False
    assert languages["ja"]["writing"] == "strokes"
    assert languages["es"]["keyboard"][-1] == "¡"


def test_japanese_is_listed_first(client):
    codes = [lang["code"] for lang in client.get("/api/languages").json()]
    assert codes[:2] == ["ja", "es"]
