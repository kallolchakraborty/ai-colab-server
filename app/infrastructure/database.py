"""Database mappings and initialization logic.

This module maps standard models to SQLAlchemy definitions and provides
connection generators dynamically configured by the config module.
"""

from typing import Any, Dict, Generator

from sqlalchemy import Column, String, JSON, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from app.core.config import settings

# Create engine dynamically based on configured connection string
engine = create_engine(
    settings.get_database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.get_database_url else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class CommitRecord(Base):
    """SQLAlchemy model for persisting Commit data.

    Maps top-level structured data to columns and dynamic structures like
    file mapping (snapshot) or parent IDs directly to JSON.
    """

    __tablename__ = "commits"

    id: str = Column(String, primary_key=True)
    message: str = Column(String)
    timestamp: str = Column(String)
    intent: str | None = Column(String, nullable=True)
    prompt: str | None = Column(String, nullable=True)
    model: str = Column(String)
    snapshot: Dict[str, Any] = Column(JSON, default=dict)
    parent_ids: list[str] = Column(JSON, default=list)


def init_db() -> None:
    """Initializes the database schema if it does not already exist."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Dependency generator for FastAPI resolving the session."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
