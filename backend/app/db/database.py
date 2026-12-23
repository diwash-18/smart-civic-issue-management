from typing import Optional

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base class for future SQLAlchemy ORM models.

    Note: No business models or database tables are defined in the foundation phase.
    """


_engine: Optional[Engine] = None
_session_factory: Optional[sessionmaker[Session]] = None


def get_engine() -> Engine:
    """Lazily create and return the SQLAlchemy Engine for MySQL 8+.

    Lazy initialization allows the FastAPI application and non-DB health endpoint
    to start before database credentials are configured.
    """
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            settings.get_database_url(),
            pool_pre_ping=True,
            pool_recycle=1800,
            echo=settings.app_debug,
        )
    return _engine


def get_session_factory() -> sessionmaker[Session]:
    """Lazily create and return the SQLAlchemy session factory."""
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(
            bind=get_engine(),
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
        )
    return _session_factory
