"""Spoločné rozhranie pre jazykové moduly.

Jadro aplikácie nepozná konkrétny jazyk. Každý jazyk je priečinok
languages/<kód>/ so súborom language.yaml a balíčkami obsahu, ktoré tento modul načíta.
"""

from .content import Deck, Example, Group, Item
from .registry import ItemRef, Language, LanguageInfo, LanguageRegistry, Level, Script

__all__ = [
    "Deck",
    "Example",
    "Group",
    "Item",
    "ItemRef",
    "Language",
    "LanguageInfo",
    "LanguageRegistry",
    "Level",
    "Script",
]
