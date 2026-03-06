"""Database connection and session management."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.db.models import Base


def get_engine(url: str | None = None):
    """Create a SQLAlchemy engine."""
    db_url = url or settings.database_url
    connect_args = {}
    if db_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    return create_engine(db_url, connect_args=connect_args, pool_pre_ping=True)


engine = get_engine()
SessionLocal = sessionmaker(bind=engine)


def get_session() -> Session:
    """Get a new database session."""
    return SessionLocal()


def init_db(eng=None) -> None:
    """Create all tables."""
    target = eng or engine
    Base.metadata.create_all(bind=target)


def drop_db(eng=None) -> None:
    """Drop all tables."""
    target = eng or engine
    Base.metadata.drop_all(bind=target)


def check_connection(eng=None) -> bool:
    """Verify database connectivity."""
    target = eng or engine
    try:
        with target.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
