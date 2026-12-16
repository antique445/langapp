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
    assert list(language.decks) == [
        "es-sounds",
        "es-a1-basics",
        "es-a1-grammar",
        "es-a1-texts",
        "es-a1-listening",
        "es-a1-words-2",
        "es-a1-grammar-2",
        "es-a2-words",
        "es-a2-grammar",
        "es-a2-texts",
        "es-a2-listening",
        "es-b1-words",
        "es-b1-grammar",
        "es-b1-texts",
        "es-b1-listening",
        "es-b1-words-2",
        "es-b1-grammar-2",
        "es-b1-texts-2",
        "es-b1-listening-2",
        "es-b2-words",
        "es-b2-grammar",
        "es-b2-texts",
        "es-b2-listening",
        "es-b2-words-2",
        "es-b2-grammar-2",
        "es-b2-texts-2",
        "es-b2-listening-2",
    ]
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


def test_spanish_texts_and_listening():
    language = spanish()
    texts = language.decks["es-a1-texts"]
    listening = language.decks["es-a1-listening"]
    assert len(texts.groups) == 5 and not texts.listening
    assert len(listening.groups) == 6 and listening.listening
    for group in texts.groups + listening.groups:
        assert group.questions and group.items, group.id
        assert all(not item.reading for item in group.items)
    assert all(item.note for group in listening.groups for item in group.items)


def test_spanish_second_part():
    language = spanish()
    words = [item for group in language.decks["es-a1-words-2"].groups for item in group.items]
    assert len(words) == 103
    # la mañana (ráno) a mañana (zajtra) sú dve rôzne položky.
    assert (
        language.items["vocab:la-mañana"].item.meaning
        != language.items["vocab:mañana"].item.meaning
    )
    grammar = language.decks["es-a1-grammar-2"]
    assert len(grammar.groups) == 12
    assert language.items["grammar:perfect-2"].item.text == "¿Has comido ya?"


def test_spanish_a2():
    language = spanish()
    assert language.decks["es-a2-words"].level == "A2"
    assert sum(len(g.items) for g in language.decks["es-a2-words"].groups) == 97
    assert len(language.decks["es-a2-grammar"].groups) == 12
    assert language.items["grammar:a2-preterite-irregular-1"].item.text == "Fui a Madrid en tren."
    assert len(language.decks["es-a2-texts"].groups) == 5
    listening = language.decks["es-a2-listening"]
    assert listening.listening and len(listening.groups) == 5


def test_spanish_b1():
    language = spanish()
    words = language.decks["es-b1-words"]
    assert words.level == "B1"
    assert sum(len(g.items) for g in words.groups) == 110
    assert language.items["vocab:el-medio-ambiente"].item.meaning == "životné prostredie"
    grammar = language.decks["es-b1-grammar"]
    assert len(grammar.groups) == 12
    assert sum(len(g.items) for g in grammar.groups) == 63
    assert language.items["grammar:b1-subjunctive-1"].item.text == "Quiero que vengas a mi fiesta."
    texts = language.decks["es-b1-texts"]
    assert len(texts.groups) == 5 and all(g.questions for g in texts.groups)
    listening = language.decks["es-b1-listening"]
    assert listening.listening and len(listening.groups) == 5
    for group in listening.groups:
        assert group.questions and all(item.note for item in group.items), group.id


def test_spanish_b1_second_part():
    language = spanish()
    assert sum(len(g.items) for g in language.decks["es-b1-words-2"].groups) == 99
    grammar = language.decks["es-b1-grammar-2"]
    assert len(grammar.groups) == 12
    assert sum(len(g.items) for g in grammar.groups) == 60
    item = language.items["grammar:b1-si-unreal-1"].item
    assert item.text == "Si tuviera más dinero, viajaría por todo el mundo."
    assert len(language.decks["es-b1-texts-2"].groups) == 5
    listening = language.decks["es-b1-listening-2"]
    assert listening.listening and len(listening.groups) == 5
    for group in listening.groups:
        assert group.questions and all(item.note for item in group.items), group.id


def test_spanish_b2():
    language = spanish()
    words = language.decks["es-b2-words"]
    assert words.level == "B2" and sum(len(g.items) for g in words.groups) == 93
    assert language.items["vocab:meter-la-pata"].item.meaning.startswith("šliapnuť vedľa")
    grammar = language.decks["es-b2-grammar"]
    assert len(grammar.groups) == 12 and sum(len(g.items) for g in grammar.groups) == 62
    assert language.items["grammar:b2-third-conditional-1"].item.text.startswith("Si hubiera")
    assert len(language.decks["es-b2-texts"].groups) == 5
    listening = language.decks["es-b2-listening"]
    assert listening.listening and len(listening.groups) == 5
    for group in listening.groups:
        assert group.questions and all(item.note for item in group.items), group.id


def test_spanish_b2_second_part():
    language = spanish()
    words = language.decks["es-b2-words-2"]
    assert words.level == "B2" and sum(len(g.items) for g in words.groups) == 96
    # Hovorová reč zo Španielska.
    assert language.items["vocab:currar"].item.meaning == "makať, pracovať"
    grammar = language.decks["es-b2-grammar-2"]
    assert len(grammar.groups) == 12 and sum(len(g.items) for g in grammar.groups) == 61
    assert language.items["grammar:b2-cuyo-1"].item.text.startswith("Es el chico cuya")
    assert len(language.decks["es-b2-texts-2"].groups) == 5
    listening = language.decks["es-b2-listening-2"]
    assert listening.listening and len(listening.groups) == 5
    for group in listening.groups:
        assert group.questions and all(item.note for item in group.items), group.id
