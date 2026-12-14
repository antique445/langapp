"""Vstupný bod backendu. Spustenie: uv run uvicorn app.main:app --reload"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import Engine

from app.api import auth, health, languages, learning, progress, speech
from app.core.config import Settings, get_settings
from app.core.db import make_engine, make_sessionmaker
from app.languages import LanguageRegistry


def create_app(settings: Settings | None = None, engine: Engine | None = None) -> FastAPI:
    """Zostaví aplikáciu; testy si sem môžu podstrčiť vlastné nastavenia a databázu."""
    settings = settings or get_settings()

    app = FastAPI(title=settings.app_name)
    app.state.settings = settings
    app.state.languages = LanguageRegistry(settings.languages_dir)
    # Tabuľky vytvára Alembic (uv run alembic upgrade head), nie aplikácia.
    app.state.sessionmaker = make_sessionmaker(engine or make_engine(settings.database_url))

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,  # prehliadač posiela session cookie
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix="/api")
    app.include_router(languages.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    app.include_router(learning.router, prefix="/api")
    app.include_router(progress.router, prefix="/api")
    app.include_router(speech.router, prefix="/api")
    return app


app = create_app()
