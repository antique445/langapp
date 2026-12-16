"""Načítanie jazykov zo súborov languages/<kód>/language.yaml a ich balíčkov."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from .content import Deck, Group, Item, attach_char_strokes, load_deck


class Script(BaseModel):
    """Písmo, ktoré sa jazyk učí (napr. hiragana, kanji)."""

    id: str
    name: str


class Level(BaseModel):
    """Úroveň v rámci jazyka (napr. JLPT N5 alebo CEFR A1)."""

    id: str
    name: str


class LanguageInfo(BaseModel):
    """Metadáta jedného jazyka, ako ich popisuje language.yaml."""

    code: str = Field(description="Kód jazyka podľa ISO 639-1, napr. 'ja'.")
    name: str = Field(description="Názov jazyka v jazyku rozhrania.")
    native_name: str = Field(description="Názov jazyka v danom jazyku, napr. '日本語'.")
    level_system: str = Field(description="Systém úrovní, napr. 'JLPT' alebo 'CEFR'.")
    levels: list[Level]
    scripts: list[Script] = []
    speech_locale: str | None = Field(
        default=None, description="Locale pre rozpoznávanie a syntézu reči, napr. 'ja-JP'."
    )
    word_spacing: bool = Field(
        default=True,
        description="Píšu sa slová oddelene medzerami? (japončina nie, vety sú bez medzier)",
    )
    writing: Literal["strokes", "typing"] = Field(
        default="strokes",
        description="Ako sa píšu slovíčka: ťahmi znakov (japončina) alebo na klávesnici (latinka).",
    )
    keyboard: list[str] = Field(
        default=[], description="Znaky navyše pri písaní na klávesnici, napr. á, ñ, ¿."
    )
    order: int = Field(default=100, description="Poradie jazyka na prehľade (menšie = vyššie).")
    decks: list[str] = Field(default=[], exclude=True, description="Cesty k balíčkom obsahu.")


@dataclass(frozen=True)
class ItemRef:
    """Položka spolu s miestom, kde v obsahu je."""

    deck: Deck
    group: Group
    item: Item


class Language:
    """Jeden jazyk: metadáta, balíčky a rýchle vyhľadanie položky podľa kľúča."""

    def __init__(self, info: LanguageInfo, folder: Path) -> None:
        self.info = info
        self.decks: dict[str, Deck] = {}
        self.items: dict[str, ItemRef] = {}
        # Ťahy všetkých znakov zo všetkých balíčkov jazyka (napr. kana pre slovíčka).
        strokes: dict[str, list[str]] = {}
        for relative in info.decks:
            deck, deck_strokes = load_deck(folder / relative)
            strokes.update(deck_strokes)
            self.decks[deck.id] = deck
            for group in deck.groups:
                for item in group.items:
                    if item.key in self.items:
                        raise ValueError(
                            f"{info.code}: kľúč '{item.key}' je vo viacerých balíčkoch"
                        )
                    self.items[item.key] = ItemRef(deck, group, item)
        # Ťahy sa pripájajú len jazykom, ktoré sa píšu ťahmi; latinka sa píše na klávesnici.
        if info.writing == "strokes":
            for deck in self.decks.values():
                attach_char_strokes(deck, strokes)


class LanguageRegistry:
    """Zoznam dostupných jazykov načítaný z priečinka s obsahom."""

    def __init__(self, languages_dir: Path) -> None:
        self._languages: dict[str, Language] = {}
        for manifest in sorted(languages_dir.glob("*/language.yaml")):
            data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
            info = LanguageInfo.model_validate(data)
            # Kód v súbore musí sedieť s názvom priečinka, inak by sa obsah ľahko pomiešal.
            if info.code != manifest.parent.name:
                raise ValueError(
                    f"{manifest}: kód '{info.code}' nezodpovedá priečinku '{manifest.parent.name}'"
                )
            self._languages[info.code] = Language(info, manifest.parent)

    def all(self) -> list[LanguageInfo]:
        languages = sorted(
            self._languages.values(), key=lambda lang: (lang.info.order, lang.info.code)
        )
        return [language.info for language in languages]

    def get(self, code: str) -> LanguageInfo | None:
        language = self._languages.get(code)
        return language.info if language else None

    def language(self, code: str) -> Language | None:
        return self._languages.get(code)
