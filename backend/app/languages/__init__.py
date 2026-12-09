"""Spoločné rozhranie pre jazykové moduly.

Jadro aplikácie nepozná konkrétny jazyk. Každý jazyk je priečinok
languages/<kód>/ so súborom language.yaml, ktorý tento modul načíta.
"""

from .registry import LanguageInfo, LanguageRegistry, Level, Script

__all__ = ["LanguageInfo", "LanguageRegistry", "Level", "Script"]
