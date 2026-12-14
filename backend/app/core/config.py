"""Nastavenia aplikácie načítané z premenných prostredia alebo zo súboru .env.

Každú hodnotu sa dá prepísať premennou s predponou LINGUARA_,
napr. LINGUARA_DATABASE_URL=postgresql+psycopg://...
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Koreň repozitára: backend/app/core/config.py -> o tri úrovne vyššie.
REPO_ROOT = Path(__file__).resolve().parents[3]
BACKEND_DIR = REPO_ROOT / "backend"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LINGUARA_", env_file=".env", extra="ignore")

    app_name: str = "Linguara"
    # Priečinok s obsahom jednotlivých jazykov (languages/<kód>/).
    languages_dir: Path = REPO_ROOT / "languages"
    # Adresy, z ktorých môže frontend volať API (vývojový server SvelteKitu).
    cors_origins: list[str] = ["http://localhost:5173"]

    # Lokálne SQLite súbor v priečinku backend/, online PostgreSQL.
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'linguara.db').as_posix()}"

    # Prihlásenie cez session cookie.
    session_cookie_name: str = "linguara_session"
    session_days: int = 30
    # Online (frontend a backend na rôznych doménach) treba secure=True a samesite="none".
    session_cookie_secure: bool = False
    session_cookie_samesite: Literal["lax", "strict", "none"] = "lax"

    # Hodnotenie výslovnosti cez Azure Speech (bezplatná úroveň F0). Bez kľúča je vypnuté.
    # Kľúč patrí len do backend/.env (LINGUARA_AZURE_SPEECH_KEY), nikdy do gitu.
    azure_speech_key: SecretStr | None = None
    # Oblasť prostriedku, napr. "westeurope".
    azure_speech_region: str | None = None
    # Voliteľne celá adresa rozpoznávania (ak prostriedok používa vlastnú doménu).
    azure_speech_endpoint: str | None = None

    @property
    def pronunciation_enabled(self) -> bool:
        return self.azure_speech_key is not None and bool(
            self.azure_speech_region or self.azure_speech_endpoint
        )


@lru_cache
def get_settings() -> Settings:
    """Vráti jednu zdieľanú inštanciu nastavení (dá sa prepísať v testoch)."""
    return Settings()
