"""Nastavenia aplikácie načítané z premenných prostredia alebo zo súboru .env.

Každú hodnotu sa dá prepísať premennou s predponou LINGUARA_,
napr. LINGUARA_CORS_ORIGINS='["http://localhost:5173"]'.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Koreň repozitára: backend/app/core/config.py -> o tri úrovne vyššie.
REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LINGUARA_", env_file=".env", extra="ignore")

    app_name: str = "Linguara"
    # Priečinok s obsahom jednotlivých jazykov (languages/<kód>/).
    languages_dir: Path = REPO_ROOT / "languages"
    # Adresy, z ktorých môže frontend volať API (vývojový server SvelteKitu).
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    """Vráti jednu zdieľanú inštanciu nastavení (dá sa prepísať v testoch)."""
    return Settings()
