"""Načítanie metadát jazykov zo súborov languages/<kód>/language.yaml."""

from pathlib import Path

import yaml
from pydantic import BaseModel, Field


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


class LanguageRegistry:
    """Zoznam dostupných jazykov načítaný z priečinka s obsahom."""

    def __init__(self, languages_dir: Path) -> None:
        self._languages: dict[str, LanguageInfo] = {}
        for manifest in sorted(languages_dir.glob("*/language.yaml")):
            data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
            info = LanguageInfo.model_validate(data)
            # Kód v súbore musí sedieť s názvom priečinka, inak by sa obsah ľahko pomiešal.
            if info.code != manifest.parent.name:
                raise ValueError(
                    f"{manifest}: kód '{info.code}' nezodpovedá priečinku '{manifest.parent.name}'"
                )
            self._languages[info.code] = info

    def all(self) -> list[LanguageInfo]:
        return list(self._languages.values())

    def get(self, code: str) -> LanguageInfo | None:
        return self._languages.get(code)
