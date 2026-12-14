from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  (zaregistruje modely)
from app.core.config import Settings
from app.core.db import Base, make_engine, make_sessionmaker, utcnow
from app.main import create_app
from app.models import ReviewCard
from app.services import auth


@pytest.fixture
def engine():
    # Databáza v pamäti; StaticPool zaistí, že všetky spojenia vidia tú istú.
    engine = make_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine):
    with make_sessionmaker(engine)() as session:
        yield session


@pytest.fixture
def client(engine) -> TestClient:
    return TestClient(create_app(Settings(), engine=engine))


@pytest.fixture
def user(db):
    return auth.create_user(db, "Lukas", "tajne-heslo", "Lukáš")


@pytest.fixture
def logged_in(client, user):
    client.post("/api/auth/login", json={"username": "lukas", "password": "tajne-heslo"})
    return client


def make_all_due(db):
    """Posunie všetky karty tak, aby boli hneď na rade."""
    for card in db.query(ReviewCard):
        card.due = utcnow() - timedelta(minutes=1)
    db.commit()
