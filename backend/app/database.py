"""
Database setup for NutriBite AI.

- Uses SQLite through SQLAlchemy.
- The database file is backend/nutribite.db (Git-ignored).
- You can change the location with the DATABASE_URL environment variable.
"""

import os
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Default: backend/nutribite.db
BACKEND_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = BACKEND_DIR / "nutribite.db"

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")

# check_same_thread=False is required because FastAPI handles requests in
# different threads, and SQLite by default blocks that.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Base class for all database models."""


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency: gives one database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create all tables and load the seed food data (safe to run again)."""
    # Imported here so models register themselves on Base before create_all.
    from . import models  # noqa: F401
    from .seed import seed_foods

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        seed_foods(db)
