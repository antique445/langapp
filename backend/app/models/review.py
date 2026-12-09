"""Opakovanie s rozostupmi: karty a história opakovaní.

Karta = jedna položka obsahu (napr. znak あ) precvičovaná v jednej zručnosti.
Položku určuje jazyk a kľúč z obsahu (napr. "ja" + "hiragana:a"), takže
jadro nepotrebuje poznať štruktúru obsahu konkrétneho jazyka.
"""

import enum
from datetime import datetime

from sqlalchemy import Enum, Float, ForeignKey, Integer, SmallInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base, UTCDateTime, utcnow


class Skill(enum.StrEnum):
    """Štyri zručnosti z CLAUDE.md."""

    READING = "reading"
    WRITING = "writing"
    LISTENING = "listening"
    SPEAKING = "speaking"


class ReviewCard(Base):
    __tablename__ = "review_cards"
    __table_args__ = (UniqueConstraint("user_id", "language", "item_key", "skill"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    language: Mapped[str] = mapped_column(String(8))
    item_key: Mapped[str] = mapped_column(String(128))
    skill: Mapped[Skill] = mapped_column(
        Enum(Skill, native_enum=False, length=16, values_callable=lambda e: [m.value for m in e])
    )

    # Stav podľa algoritmu FSRS (knižnica `fsrs`), viď app/services/srs.py.
    state: Mapped[int] = mapped_column(SmallInteger, default=1)  # 1 učenie, 2 opakovanie, 3 znovu
    step: Mapped[int | None] = mapped_column(Integer, default=0)
    stability: Mapped[float | None] = mapped_column(Float)
    difficulty: Mapped[float | None] = mapped_column(Float)
    due: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow, index=True)
    last_review: Mapped[datetime | None] = mapped_column(UTCDateTime())

    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow)

    logs: Mapped[list["ReviewLog"]] = relationship(
        back_populates="card", cascade="all, delete-orphan"
    )


class ReviewLog(Base):
    """Jedno opakovanie karty. Slúži na štatistiky pokroku a neskoršiu optimalizáciu FSRS."""

    __tablename__ = "review_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int] = mapped_column(
        ForeignKey("review_cards.id", ondelete="CASCADE"), index=True
    )
    rating: Mapped[int] = mapped_column(SmallInteger)  # 1 znovu, 2 ťažké, 3 dobré, 4 ľahké
    reviewed_at: Mapped[datetime] = mapped_column(UTCDateTime())
    duration_ms: Mapped[int | None] = mapped_column(Integer)

    card: Mapped[ReviewCard] = relationship(back_populates="logs")
