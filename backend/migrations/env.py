"""Alembic: spúšťa migrácie nad databázou z nastavení aplikácie.

Nová migrácia po zmene modelov:
    uv run alembic revision --autogenerate -m "popis zmeny"
Aplikovanie migrácií:
    uv run alembic upgrade head
"""

from logging.config import fileConfig

from alembic import context

import app.models  # noqa: F401  (zaregistruje modely v Base.metadata)
from app.core.config import get_settings
from app.core.db import Base, make_engine

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Vygeneruje SQL bez pripojenia k databáze (uv run alembic upgrade head --sql)."""
    context.configure(
        url=get_settings().database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = make_engine(get_settings().database_url)
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # SQLite nevie väčšinu ALTER TABLE; "batch" režim tabuľku prestavia.
            render_as_batch=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
