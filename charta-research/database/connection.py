"""Database connection management."""

from contextlib import contextmanager
from typing import Generator

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config.settings import get_settings

settings = get_settings()

# Create engine with SQLite fallback for development
database_url = settings.database_url
use_sqlite = False

if database_url.startswith("postgresql://"):
    # Try PostgreSQL, but fall back to SQLite if connection fails
    try:
        engine = create_engine(
            database_url,
            pool_pre_ping=True,
            echo=False,
        )
        # Test connection
        with engine.connect() as conn:
            conn.execute("SELECT 1")
    except Exception as e:
        # Fall back to SQLite for development
        print(f"PostgreSQL connection failed: {e}")
        print("Falling back to SQLite for development...")
        db_path = os.path.join(os.path.dirname(__file__), "..", "charta_research.db")
        database_url = f"sqlite:///{db_path}"
        use_sqlite = True
        engine = create_engine(
            database_url,
            echo=False,
            connect_args={"check_same_thread": False},  # SQLite-specific
        )
else:
    # Use provided URL (could be SQLite)
    use_sqlite = database_url.startswith("sqlite://")
    engine = create_engine(
        database_url,
        pool_pre_ping=not use_sqlite,
        echo=False,
        connect_args={"check_same_thread": False} if use_sqlite else {},
    )

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Initialize database by creating all tables."""
    from .models import Base

    Base.metadata.create_all(bind=engine)


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """Get database session context manager."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
