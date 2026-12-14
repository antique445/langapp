"""Formát obsahu: balíčky (decks) so skupinami položiek.

Balíček je YAML súbor v languages/<kód>/ (napr. kana/hiragana.yaml).
Položka je čokoľvek, čo sa dá naučiť a opakovať: znak, slovo, fráza.
Formát je spoločný pre všetky jazyky; jazykovo špecifické sú len dáta.
"""

import json
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

from app.models.review import Skill


class Example(BaseModel):
    text: str
    reading: str
    meaning: str


# Druh obsahu balíčka určuje typ cvičení:
# - characters: znaky (čítanie = výslovnosť, písanie = znak),
# - words: slovíčka (čítanie a počúvanie = význam, písanie = slovo znak po znaku),
# - sentences: vety (čítanie a počúvanie = význam, písanie = skladanie vety z dielikov),
# - kanji: znaky s významom (čítanie = význam, počúvanie = slovo z príkladu → znak,
#   písanie = znak podľa významu).
Kind = Literal["characters", "words", "sentences", "kanji"]


class Item(BaseModel):
    key: str = Field(description="Trvalý identifikátor, napr. 'hiragana:a'. Viaže sa naň pokrok.")
    text: str = Field(
        description="Ako sa položka píše, napr. 'あ'. Vo vetách oddeľujú medzery dieliky."
    )
    reading: str = Field(description="Výslovnosť v latinke, napr. 'a'.")
    meaning: str | None = Field(default=None, description="Význam v jazyku rozhrania (slovíčka).")
    kanji: str | None = Field(default=None, description="Bežný zápis s kanji, ak existuje.")
    onyomi: list[str] = Field(default=[], description="Kanji: čínske čítania (katakanou).")
    kunyomi: list[str] = Field(
        default=[], description="Kanji: japonské čítania (hiraganou, okurigana v zátvorke)."
    )
    note: str | None = None
    examples: list[Example] = []
    skills: list[Skill] = Field(
        default=[], description="Precvičované zručnosti; prázdne = podľa balíčka."
    )
    strokes: list[str] = Field(default=[], description="SVG cesty ťahov v poradí písania.")
    kind: Kind = Field(default="characters", description="Preberá sa z balíčka.")
    char_strokes: list[list[str]] = Field(
        default=[],
        description="Ťahy po znakoch na písanie celej položky (doplní sa pri načítaní jazyka).",
    )

    def spoken_text(self) -> str:
        """Text, ktorý sa vyslovuje (syntéza aj hodnotenie výslovnosti).

        Kanji má viac čítaní, preto sa vyslovuje prvé príkladové slovo;
        vety sa vyslovujú bez medzier medzi dielikmi.
        """
        if self.kind == "kanji" and self.examples:
            return self.examples[0].text
        if self.kind == "sentences":
            return "".join(self.text.split())
        return self.text


class Group(BaseModel):
    """Skupina položiek, ktorá sa učí naraz v jednej lekcii (napr. riadok か)."""

    id: str
    title: str
    note: str | None = None
    pattern: str | None = Field(default=None, description="Gramatický vzor, napr. 'A は B です'.")
    explanation: str | None = Field(
        default=None, description="Vysvetlenie (gramatika); odseky oddelené prázdnym riadkom."
    )
    items: list[Item]


class Deck(BaseModel):
    id: str
    title: str
    description: str = ""
    level: str | None = None
    kind: Kind = "characters"
    skills: list[Skill]
    strokes: str | None = Field(default=None, description="JSON súbor s ťahmi (voliteľné).")
    extra_strokes: str = Field(
        default="", description="Ďalšie znaky, ktorých ťahy sa stiahnu (napr. malé ゃ, ー)."
    )
    groups: list[Group]

    def group(self, group_id: str) -> Group | None:
        return next((g for g in self.groups if g.id == group_id), None)


def load_deck(path: Path) -> tuple[Deck, dict[str, list[str]]]:
    """Načíta balíček, doplní ťahy zo súboru a predvolené zručnosti položkám.

    Vráti aj slovník ťahov podľa znaku, aby ich mohli použiť iné balíčky
    (slovíčka sa píšu znakmi, ktorých ťahy sú v balíčkoch kany).
    """
    deck = Deck.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    strokes: dict[str, list[str]] = {}
    if deck.strokes:
        strokes = json.loads((path.parent / deck.strokes).read_text(encoding="utf-8"))

    keys: set[str] = set()
    for group in deck.groups:
        for item in group.items:
            if item.key in keys:
                raise ValueError(f"{path}: duplicitný kľúč položky '{item.key}'")
            keys.add(item.key)
            item.skills = item.skills or list(deck.skills)
            item.kind = deck.kind
            item.strokes = item.strokes or strokes.get(item.text, [])
    return deck, strokes


def attach_char_strokes(deck: Deck, strokes: dict[str, list[str]]) -> None:
    """Položkám na písanie doplní ťahy po znakoch; chýbajúci znak je chyba obsahu."""
    for group in deck.groups:
        for item in group.items:
            if Skill.WRITING not in item.skills or item.kind == "sentences":
                continue  # vety sa „píšu“ skladaním z dielikov, nie ťahmi
            chars = [char for char in item.text if not char.isspace()]
            missing = [char for char in chars if char not in strokes]
            if missing:
                raise ValueError(
                    f"{deck.id}: položka '{item.key}' sa má písať, ale chýbajú ťahy pre {missing}"
                )
            item.char_strokes = [strokes[char] for char in chars]
