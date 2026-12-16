import pytest

from app.core.config import get_settings
from app.languages import LanguageRegistry
from app.models import ReviewCard
from app.services import learning
from tests.conftest import make_all_due


def test_learning_requires_login(client):
    assert client.get("/api/languages/ja/decks").status_code == 401
    assert client.get("/api/reviews/due?language=ja").status_code == 401


def test_hiragana_content_is_valid():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["hiragana"]
    basic = [item for group in deck.groups if group.id != "yoon" for item in group.items]
    assert len(basic) == 71  # 46 základných + 25 s ゛/゜
    assert all(item.strokes for item in basic)
    assert language.items["hiragana:a"].item.text == "あ"
    assert language.items["hiragana:no"].item.reading == "no"  # YAML nesmie urobiť z "no" False
    assert language.items["hiragana:kya"].item.text == "きゃ"


def test_list_decks(logged_in):
    decks = logged_in.get("/api/languages/ja/decks").json()
    assert decks[0]["id"] == "hiragana"
    first = decks[0]["groups"][0]
    assert first["preview"] == "あ い う え お"
    assert first["learned"] is False


def test_group_detail_has_strokes(logged_in):
    group = logged_in.get("/api/languages/ja/decks/hiragana/groups/a").json()
    assert [item["text"] for item in group["items"]] == ["あ", "い", "う", "え", "お"]
    assert len(group["items"][0]["strokes"]) == 3
    assert logged_in.get("/api/languages/ja/decks/hiragana/groups/xx").status_code == 404


def test_learn_group_creates_cards_once(logged_in, db):
    url = "/api/languages/ja/decks/hiragana/groups/a/learn"
    assert logged_in.post(url).json() == {"created": 15}  # 5 znakov × 3 zručnosti
    assert logged_in.post(url).json() == {"created": 0}

    decks = logged_in.get("/api/languages/ja/decks").json()
    assert decks[0]["groups"][0]["learned"] is True

    # Hneď po lekcii nie je nič na opakovanie, ale karty existujú.
    summary = logged_in.get("/api/reviews/summary?language=ja").json()
    assert summary["due"] == 0
    assert summary["total"] == 15
    assert summary["next_due"] is not None


def test_review_flow(logged_in, db):
    logged_in.post("/api/languages/ja/decks/hiragana/groups/ka/learn")
    make_all_due(db)

    due = logged_in.get("/api/reviews/due?language=ja&limit=100").json()
    assert len(due) == 15
    card = due[0]
    assert len(card["distractors"]) == 3
    readings = {d["reading"] for d in card["distractors"]}
    assert card["item"]["reading"] not in readings

    result = logged_in.post(f"/api/reviews/{card['card_id']}", json={"rating": 3})
    assert result.status_code == 200
    assert logged_in.get("/api/reviews/summary?language=ja").json()["due"] == 14


def test_yoon_has_no_writing_cards(logged_in):
    created = logged_in.post("/api/languages/ja/decks/hiragana/groups/yoon/learn").json()
    assert created == {"created": 33 * 2}


def test_cannot_review_someone_elses_card(logged_in, db):
    from app.services import auth

    other = auth.create_user(db, "jana", "ine-heslo-123")
    card = ReviewCard(user_id=other.id, language="ja", item_key="hiragana:a", skill="reading")
    db.add(card)
    db.commit()
    response = logged_in.post(f"/api/reviews/{card.id}", json={"rating": 3})
    assert response.status_code == 404


def test_invalid_rating(logged_in, db):
    logged_in.post("/api/languages/ja/decks/hiragana/groups/a/learn")
    card_id = db.query(ReviewCard).first().id
    assert logged_in.post(f"/api/reviews/{card_id}", json={"rating": 5}).status_code == 422


def test_katakana_content_is_valid():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    assert list(language.decks)[:2] == ["hiragana", "katakana"]
    deck = language.decks["katakana"]
    writable = [item for group in deck.groups for item in group.items if "writing" in item.skills]
    assert len(writable) == 71  # 46 základných + 25 s ゛/゜
    assert all(item.strokes for item in writable)
    assert language.items["katakana:tsu"].item.text == "ツ"
    assert language.items["katakana:x-fa"].item.text == "ファ"
    # Kľúče hiragany a katakany sa nesmú prekrývať.
    assert language.items["hiragana:a"].deck.id == "hiragana"
    assert language.items["katakana:a"].deck.id == "katakana"


def test_both_decks_are_listed(logged_in):
    decks = logged_in.get("/api/languages/ja/decks").json()
    assert [deck["id"] for deck in decks][:2] == ["hiragana", "katakana"]
    assert decks[1]["groups"][0]["preview"] == "ア イ ウ エ オ"


def test_vocabulary_content(logged_in):
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["n5-basics"]
    assert sum(len(group.items) for group in deck.groups) == 90
    coffee = language.items["vocab:kohi"].item
    assert (coffee.text, coffee.meaning) == ("コーヒー", "káva")
    # Písanie slova: ťahy po znakoch z balíčkov kany, vrátane ー.
    assert len(coffee.char_strokes) == 4
    assert all(coffee.char_strokes)
    # Malé znaky (っ) musia mať ťahy, inak by sa slovo nedalo napísať.
    assert len(language.items["vocab:gakko"].item.char_strokes) == 4
    # Frázy sa nepíšu.
    assert "writing" not in language.items["vocab:arigato"].item.skills

    decks = logged_in.get("/api/languages/ja/decks").json()
    assert [deck["id"] for deck in decks][:3] == ["hiragana", "katakana", "n5-basics"]
    assert decks[2]["groups"][1]["preview"] == "わたし、ひと、ともだち…"


def test_vocabulary_due_card_has_meaning(logged_in, db):
    logged_in.post("/api/languages/ja/decks/n5-basics/groups/food/learn")
    make_all_due(db)
    card = logged_in.get("/api/reviews/due?language=ja&limit=1").json()[0]
    assert card["item"]["meaning"]
    assert all(d["meaning"] for d in card["distractors"])


def test_grammar_content(logged_in):
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["n5-grammar"]
    assert [group.id for group in deck.groups] == ["desu", "ja-arimasen", "ka", "no", "mo"]
    sentence = language.items["grammar:desu-1"].item
    assert sentence.kind == "sentences"
    assert sentence.text.split() == ["わたし", "は", "がくせい", "です"]
    assert sentence.char_strokes == []  # vety sa skladajú z dielikov, nepíšu sa ťahmi
    assert language.items["vocab:kohi"].item.kind == "words"
    assert language.items["hiragana:a"].item.kind == "characters"

    decks = {deck["id"]: deck for deck in logged_in.get("/api/languages/ja/decks").json()}
    assert decks["n5-grammar"]["groups"][0]["preview"] == "A は B です"
    group = logged_in.get("/api/languages/ja/decks/n5-grammar/groups/desu").json()
    assert group["pattern"] == "A は B です"
    assert "\n\n" in group["explanation"]


def test_second_batch_of_vocabulary_and_grammar():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    assert list(language.decks) == [
        "hiragana",
        "katakana",
        "n5-basics",
        "n5-grammar",
        "n5-everyday",
        "n5-grammar-verbs",
        "n5-describing",
        "n5-grammar-adjectives",
        "n5-more",
        "n5-grammar-more",
        "n5-texts",
        "n5-listening",
        "kanji-n5",
        "n5-kanji-words",
        "n4-verbs",
        "n4-verb-forms",
        "kanji-n4-1",
        "kanji-words-2",
        "texts-2",
        "n4-words-2",
        "n4-grammar-2",
        "kanji-n4-2",
        "n4-words-3",
        "n4-grammar-3",
        "n4-listening",
        "kanji-words-3",
        "texts-3",
        "n4-words-4",
        "n4-grammar-4",
        "kanji-n4-3",
        "kanji-words-4",
        "texts-4",
        "n4-listening-2",
        "n4-words-5",
        "n4-grammar-5",
        "texts-5",
        "n4-listening-3",
        "kanji-n4-4",
        "kanji-words-5",
        "n3-words-1",
        "n3-grammar-1",
        "texts-6",
        "n3-listening-1",
        "kanji-n3-1",
        "kanji-words-6",
        "n3-words-2",
        "n3-grammar-2",
        "texts-7",
        "n3-listening-2",
    ]
    assert sum(len(g.items) for g in language.decks["n5-everyday"].groups) == 50
    assert language.items["vocab:kinyobi"].item.text == "きんようび"
    assert language.items["grammar:wo-1"].item.text.split() == ["みず", "を", "のみます"]
    # Dvakrát に vo vete: dieliky sa musia dať rozlíšiť (rieši frontend), obsah ich má oba.
    assert language.items["grammar:ni-e-4"].item.text.split().count("に") == 2


def test_kanji_deck():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["kanji-n5"]
    items = [item for group in deck.groups for item in group.items]
    assert len(items) == 104
    assert all(item.kind == "kanji" and len(item.text) == 1 for item in items)
    # Každé kanji má význam, aspoň jedno čítanie, ťahy a príklad, v ktorom sa vyskytuje.
    for item in items:
        assert item.meaning and (item.onyomi or item.kunyomi), item.key
        assert item.strokes and item.char_strokes == [item.strokes], item.key
        assert item.examples and item.text in item.examples[0].text, item.key
    nichi = language.items["kanji:日"].item
    assert nichi.onyomi == ["ニチ", "ジツ"] and nichi.kunyomi == ["ひ", "か"]
    assert nichi.reading == "nichi, jitsu / hi, ka"


def test_kanji_distractors_skip_characters_from_heard_word():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    sen = language.items["kanji:先"].item  # počúvanie: 先生
    for _ in range(30):
        assert "生" not in [other.text for other in learning.distractors(language, sen)]


def test_third_batch_of_vocabulary_and_grammar():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    describing = language.decks["n5-describing"]
    assert sum(len(g.items) for g in describing.groups) == 60
    assert language.items["vocab:kirei"].item.kanji == "綺麗"
    assert language.items["vocab:too"].item.text == "とお"
    grammar = language.decks["n5-grammar-adjectives"]
    assert [g.id for g in grammar.groups] == [
        "i-adj",
        "i-adj-forms",
        "na-adj",
        "adj-noun",
        "suki",
        "arimasu-imasu",
        "counting",
    ]
    item = language.items["grammar:arimasu-imasu-3"].item
    assert item.text.split() == ["つくえ", "の", "うえ", "に", "ほん", "が", "あります"]
    assert item.spoken_text() == "つくえのうえにほんがあります"


def test_reading_texts(logged_in):
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    texts = language.decks["n5-texts"]
    assert texts.kind == "texts" and len(texts.groups) == 6
    for group in texts.groups:
        assert group.questions and all(q.answer in q.options for q in group.questions)
        assert all(item.kind == "texts" and not item.char_strokes for item in group.items)
    shop = language.items["text:shop-1"].item
    assert shop.note == "Zákazník"
    assert shop.spoken_text() == "すみません、りんごはいくらですか。"

    group = logged_in.get("/api/languages/ja/decks/n5-texts/groups/shop").json()
    assert group["questions"][0]["answer"] == "100 jenov"
    assert group["glossary"][0]["text"] == "じゃ"
    decks = {deck["id"]: deck for deck in logged_in.get("/api/languages/ja/decks").json()}
    assert decks["n5-texts"]["groups"][0]["preview"] == "わたしはがくせいです。"


def test_question_answer_must_be_an_option():
    from pydantic import ValidationError

    from app.languages.content import Question

    with pytest.raises(ValidationError):
        Question(question="?", options=["a", "b"], answer="c")


def test_kanji_written_words():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["n5-kanji-words"]
    items = [item for group in deck.groups for item in group.items]
    assert len(items) == 89
    # Každé slovo je známe z kany: rovnaké čítanie aj význam ako pôvodné slovíčko.
    for item in items:
        original = language.items["vocab:" + item.key.split(":", 1)[1]].item
        assert (item.kana, item.reading, item.meaning) == (
            original.text,
            original.reading,
            original.meaning,
        )
        assert len(item.char_strokes) == len(item.text)
    yama = language.items["kword:yama"].item
    assert (yama.text, yama.kana) == ("山", "やま")


def test_n4_verbs_and_verb_forms():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    verbs = language.decks["n4-verbs"]
    assert verbs.level == "N4"
    assert sum(len(g.items) for g in verbs.groups) == 41
    forms = language.decks["n4-verb-forms"]
    assert [g.id for g in forms.groups] == [
        "te-kudasai",
        "te-imasu",
        "te-sequence",
        "tai",
        "nai",
        "koto",
        "ta-koto",
    ]
    item = language.items["grammar:te-sequence-1"].item
    assert item.text.split() == ["あさ", "おきて、", "シャワー", "を", "あびます"]
    assert item.reading == "asa okite, shawā o abimasu"


def test_fourth_batch_of_vocabulary_and_grammar():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    assert sum(len(g.items) for g in language.decks["n5-more"].groups) == 90
    assert language.items["vocab:kazoku"].item.kanji == "家族"
    grammar = language.decks["n5-grammar-more"]
    assert len(grammar.groups) == 7
    item = language.items["grammar:giving-3"].item
    assert item.text.split() == ["あね", "が", "わたし", "に", "かばん", "を", "くれました"]


def test_kanji_n4_first_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["kanji-n4-1"]
    items = [item for group in deck.groups for item in group.items]
    assert len(items) == 94 and deck.level == "N4"
    for item in items:
        assert item.meaning and item.strokes, item.key
        assert item.examples and item.text in item.examples[0].text, item.key
    assert language.items["kanji:家"].item.kunyomi == ["いえ", "うち", "や"]


def test_kanji_words_second_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["kanji-words-2"]
    items = [item for group in deck.groups for item in group.items]
    assert len(items) == 98
    known_kanji = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    for item in items:
        assert all(char in known_kanji for char in item.text if "\u4e00" <= char <= "\u9fff")
        original = language.items["vocab:" + item.key.split(":", 1)[1]].item
        assert item.kana == original.text and item.meaning == original.meaning


def test_texts_with_kanji():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["texts-2"]
    assert len(deck.groups) == 8
    item = language.items["text2:library-2"].item
    assert item.text == "図書館 で 食べ物 を 食べては いけません。"
    assert item.kana == "としょかん で たべもの を たべては いけません。"
    assert item.reading == "Toshokan de tabemono o tabete wa ikemasen."


def test_n4_second_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    assert sum(len(g.items) for g in language.decks["n4-words-2"].groups) == 68
    grammar = language.decks["n4-grammar-2"]
    assert len(grammar.groups) == 8
    item = language.items["grammar:tara-1"].item
    assert item.text.split() == ["あめ", "が", "ふったら、", "うち", "に", "います"]
    assert item.reading == "ame ga futtara, uchi ni imasu"


def test_kanji_n4_second_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["kanji-n4-2"]
    items = [item for group in deck.groups for item in group.items]
    assert len(items) == 70 and deck.level == "N4"
    earlier = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    for item in items:
        # Žiadne kanji sa neopakuje z predchádzajúcich balíčkov.
        assert item.text not in earlier, item.key
        assert item.meaning and item.strokes, item.key
        assert item.examples and item.text in item.examples[0].text, item.key
    # Koncové ッ v čítaní (ガッ) sa v latinke píše ako t.
    au = language.items["kanji:合"].item
    assert au.onyomi == ["ゴウ", "ガッ"] and au.reading == "gō, gat / a(u)"


def test_n4_third_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    assert sum(len(g.items) for g in language.decks["n4-words-3"].groups) == 72
    # Dve rôzne slová きる majú rôzne kľúče.
    assert language.items["vocab:kiru"].item.kanji == "着る"
    assert language.items["vocab:kiru-cut"].item.kanji == "切る"
    grammar = language.decks["n4-grammar-3"]
    assert len(grammar.groups) == 8
    item = language.items["grammar:volitional-4"].item
    assert item.reading == "rainen nihon ni ikō to omotte imasu"
    # Podstatné meno so する sa v latinke píše oddelene, koncové う slovesa nie je ō.
    assert language.items["grammar:te-oku-2"].item.reading.endswith("renshū shite okimasu")
    assert language.items["vocab:omo"].item.reading == "omou"


def test_listening_deck(logged_in):
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["n5-listening"]
    assert deck.listening and deck.kind == "texts" and len(deck.groups) == 8
    for group in deck.groups:
        # Rozhovor: každá replika má rečníka, k textu patria otázky.
        assert group.listening and group.questions
        assert all(item.note for item in group.items), group.id
    data = logged_in.get("/api/languages/ja/decks/n5-listening/groups/shop").json()
    assert data["listening"] is True
    # Text na počúvanie sa v prehľade lekcií vopred neprezrádza.
    decks = logged_in.get("/api/languages/ja/decks").json()
    listening = next(deck for deck in decks if deck["id"] == "n5-listening")
    assert listening["groups"][0]["preview"] == "🎧"


def test_n4_listening_uses_learned_kanji():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    known = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1", "kanji-n4-2")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    for deck_id in ("n4-listening", "n4-listening-2", "n4-listening-3"):
        deck = language.decks[deck_id]
        assert deck.listening and len(deck.groups) >= 6
        for group in deck.groups:
            for item in group.items:
                assert item.kana and item.note, item.key
                assert len(item.text.split()) == len(item.kana.split()), item.key
                unknown = [c for c in item.text if "\u4e00" <= c <= "\u9fff" and c not in known]
                assert not unknown, (item.key, unknown)
        # Druhá časť počíta aj s kanji N4 3. časti.
        known |= {
            item.text for group in language.decks["kanji-n4-3"].groups for item in group.items
        }


def test_kanji_words_and_texts_third_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    known = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1", "kanji-n4-2")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    words = [item for group in language.decks["kanji-words-3"].groups for item in group.items]
    assert len(words) == 76
    for item in words:
        assert item.kana and item.char_strokes, item.key
        assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key
    texts = language.decks["texts-3"]
    assert len(texts.groups) == 8
    for group in texts.groups:
        assert group.questions
        for item in group.items:
            assert item.kana and len(item.text.split()) == len(item.kana.split()), item.key
            assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key


def test_n4_fourth_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    words = [item for group in language.decks["n4-words-4"].groups for item in group.items]
    assert len(words) == 96
    # Rovnaký zápis kanou, iné slovo: kľúč ich rozlišuje.
    assert language.items["vocab:hashi-bridge"].item.kanji == "橋"
    assert language.items["vocab:hashi-chopsticks"].item.kanji == "箸"
    assert language.items["vocab:shinpaisuru"].item.reading == "shinpai suru"
    grammar = language.decks["n4-grammar-4"]
    assert len(grammar.groups) == 10
    assert sum(len(group.items) for group in grammar.groups) == 66
    for group in grammar.groups:
        assert group.pattern and group.explanation, group.id
    reading = language.items["grammar:you-ni-4"].item.reading
    assert reading == "nihongo ga hanaseru yō ni narimashita"
    # Každé slovíčko sa dá písať: ťahy má každý znak.
    assert all(item.char_strokes for item in words)


def test_kanji_n4_third_part_words_and_texts():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    deck = language.decks["kanji-n4-3"]
    items = [item for group in deck.groups for item in group.items]
    assert len(items) == 71
    for item in items:
        assert item.char_strokes and item.examples, item.key
        assert item.text in item.examples[0].text, item.key
    known = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1", "kanji-n4-2", "kanji-n4-3")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    words = [item for group in language.decks["kanji-words-4"].groups for item in group.items]
    assert len(words) == 80
    for item in words:
        assert item.kana and item.char_strokes, item.key
        assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key
    for deck_id, count in (("texts-4", 8), ("texts-5", 6)):
        texts = language.decks[deck_id]
        assert len(texts.groups) == count
        for group in texts.groups:
            assert group.questions
            for item in group.items:
                assert item.kana and len(item.text.split()) == len(item.kana.split()), item.key
                assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key


def test_n4_fifth_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    words = [item for group in language.decks["n4-words-5"].groups for item in group.items]
    assert len(words) == 79 and all(item.char_strokes for item in words)
    # はる (jar) a はる (nalepiť) sa líšia kľúčom.
    assert language.items["vocab:haru-stick"].item.kanji == "貼る"
    grammar = language.decks["n4-grammar-5"]
    assert len(grammar.groups) == 12
    assert sum(len(group.items) for group in grammar.groups) == 56
    reading = language.items["grammar:tame-ni-1"].item.reading
    assert reading == "nihon de hataraku tame ni, nihongo o benkyō shite imasu"


def test_kanji_n4_fourth_part_and_words():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    items = [item for group in language.decks["kanji-n4-4"].groups for item in group.items]
    assert len(items) == 70
    for item in items:
        assert item.char_strokes and item.examples and item.reading, item.key
        assert item.text in item.examples[0].text, item.key
    # Kanji bez bežného čítania on: v latinke je len kun.
    assert language.items["kanji:箱"].item.reading == "hako"
    known = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1", "kanji-n4-2", "kanji-n4-3", "kanji-n4-4")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    words = [item for group in language.decks["kanji-words-5"].groups for item in group.items]
    assert len(words) == 87
    for item in words:
        assert item.kana and item.char_strokes, item.key
        assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key


def test_n3_first_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    words = [item for group in language.decks["n3-words-1"].groups for item in group.items]
    assert len(words) == 70 and all(item.char_strokes for item in words)
    assert language.decks["n3-words-1"].level == "N3"
    grammar = language.decks["n3-grammar-1"]
    assert len(grammar.groups) == 10
    assert sum(len(group.items) for group in grammar.groups) == 43
    # Príslovky s に sa v latinke píšu oddelene.
    assert language.items["vocab:tamani"].item.reading == "tama ni"


def test_n3_texts_and_listening():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    known = {
        item.text
        for deck_id in ("kanji-n5", "kanji-n4-1", "kanji-n4-2", "kanji-n4-3", "kanji-n4-4")
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    for deck_id in ("texts-6", "n3-listening-1"):
        deck = language.decks[deck_id]
        assert deck.level == "N3" and len(deck.groups) == 6
        for group in deck.groups:
            assert group.questions and group.glossary, group.id
            for item in group.items:
                assert item.kana and item.reading, item.key
                assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key
    assert language.decks["n3-listening-1"].listening
    # Každý rozhovor má dvoch rečníkov (iný hlas).
    for group in language.decks["n3-listening-1"].groups:
        assert len({item.note for item in group.items}) == 2, group.id


def test_kanji_n3_first_part_and_words():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    items = [item for group in language.decks["kanji-n3-1"].groups for item in group.items]
    assert len(items) == 70
    for item in items:
        assert item.char_strokes and item.examples and item.reading, item.key
        assert item.text in item.examples[0].text, item.key
    assert language.items["kanji:娘"].item.reading == "musume"
    known = {
        item.text
        for deck_id in (
            "kanji-n5",
            "kanji-n4-1",
            "kanji-n4-2",
            "kanji-n4-3",
            "kanji-n4-4",
            "kanji-n3-1",
        )
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    words = [item for group in language.decks["kanji-words-6"].groups for item in group.items]
    assert len(words) == 65
    for item in words:
        assert item.kana and item.char_strokes, item.key
        assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key
    assert language.items["kword:musuko"].item.text == "息子"


def test_n3_second_part():
    language = LanguageRegistry(get_settings().languages_dir).language("ja")
    words = [item for group in language.decks["n3-words-2"].groups for item in group.items]
    assert len(words) == 72 and all(item.char_strokes for item in words)
    # じしん (sebavedomie) a せいかく (presný) sa líšia kľúčom od skorších slov.
    assert language.items["vocab:jishin-confidence"].item.kanji == "自信"
    assert language.items["vocab:seikaku-exact"].item.kanji == "正確"
    grammar = language.decks["n3-grammar-2"]
    assert len(grammar.groups) == 12
    assert sum(len(group.items) for group in grammar.groups) == 49
    known = {
        item.text
        for deck_id in (
            "kanji-n5",
            "kanji-n4-1",
            "kanji-n4-2",
            "kanji-n4-3",
            "kanji-n4-4",
            "kanji-n3-1",
        )
        for group in language.decks[deck_id].groups
        for item in group.items
    }
    for deck_id, count in (("texts-7", 4), ("n3-listening-2", 4)):
        deck = language.decks[deck_id]
        assert deck.level == "N3" and len(deck.groups) == count
        for group in deck.groups:
            assert group.questions and group.glossary, group.id
            for item in group.items:
                assert item.kana and item.reading, item.key
                assert all(c in known for c in item.text if "\u4e00" <= c <= "\u9fff"), item.key
    assert language.decks["n3-listening-2"].listening
