"""Formát obsahu: balíčky (decks) so skupinami položiek.

Balíček je YAML súbor v languages/<kód>/ (napr. kana/hiragana.yaml).
Položka je čokoľvek, čo sa dá naučiť a opakovať: znak, slovo, fráza.
Formát je spoločný pre všetky jazyky; jazykovo špecifické sú len dáta.
"""

import json
from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from app.models.review import Skill


class Example(BaseModel):
    text: str
    reading: str
    meaning: str


class Item(BaseModel):
    key: str = Field(description="Trvalý identifikátor, napr. 'hiragana:a'. Viaže sa naň pokrok.")
    text: str = Field(description="Ako sa položka píše, napr. 'あ'.")
    reading: str = Field(description="Výslovnosť v latinke, napr. 'a'.")
    note: str | None = None
    examples: list[Example] = []
    skills: list[Skill] = Field(
        default=[], description="Precvičované zručnosti; prázdne = podľa balíčka."
    )
    strokes: list[str] = Field(default=[], description="SVG cesty ťahov v poradí písania.")


class Group(BaseModel):
    """Skupina položiek, ktorá sa učí naraz v jednej lekcii (napr. riadok か)."""

    id: str
    title: str
    note: str | None = None
    items: list[Item]


class Deck(BaseModel):
    id: str
    title: str
    description: str = ""
    level: str | None = None
    skills: list[Skill]
    strokes: str | None = Field(default=None, description="JSON súbor s ťahmi (voliteľné).")
    groups: list[Group]

    def group(self, group_id: str) -> Group | None:
        return next((g for g in self.groups if g.id == group_id), None)


def load_deck(path: Path) -> Deck:
    """Načíta balíček, doplní ťahy zo súboru a predvolené zručnosti položkám."""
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
            item.strokes = item.strokes or strokes.get(item.text, [])
            if Skill.WRITING in item.skills and not item.strokes:
                raise ValueError(f"{path}: položka '{item.key}' sa má písať, ale nemá ťahy")
    return deck
