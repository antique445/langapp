"""Vstupný bod backendu. Spustenie: uv run uvicorn app.main:app --reload"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health, languages
from app.core.config import Settings, get_settings
from app.languages import LanguageRegistry


def create_app(settings: Settings | None = None) -> FastAPI:
    """Zostaví aplikáciu; testy si sem môžu podstrčiť vlastné nastavenia."""
    settings = settings or get_settings()

    app = FastAPI(title=settings.app_name)
    app.state.languages = LanguageRegistry(settings.languages_dir)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,  # potrebné neskôr pre prihlásenie cez session cookie
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix="/api")
    app.include_router(languages.router, prefix="/api")
    return app


app = create_app()
