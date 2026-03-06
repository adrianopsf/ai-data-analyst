"""Shared test fixtures — uses SQLite for all tests (no external DB needed)."""

import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Override database URL BEFORE importing app modules
os.environ["DATABASE_URL"] = "sqlite:///test_crm.db"
os.environ["LLM_API_KEY"] = "test-key"

from app.db.models import Base
from app.db.seed import seed_database


@pytest.fixture(scope="session")
def engine():
    """Create a test SQLite engine."""
    eng = create_engine("sqlite:///test_crm.db", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=eng)
    yield eng
    Base.metadata.drop_all(bind=eng)
    eng.dispose()
    try:
        os.remove("test_crm.db")
    except OSError:
        pass


@pytest.fixture(scope="session")
def seeded_engine(engine):
    """Engine with seeded data (session-scoped for speed)."""
    Session = sessionmaker(bind=engine)
    session = Session()
    try:
        seed_database(session, n_customers=100, n_sales=3000)
    except Exception:
        session.rollback()
    finally:
        session.close()
    return engine


@pytest.fixture
def session(seeded_engine):
    """Provide a transactional session for each test."""
    Session = sessionmaker(bind=seeded_engine)
    session = Session()
    yield session
    session.close()
