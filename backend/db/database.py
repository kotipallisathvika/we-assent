"""PostgreSQL Database Engine & Session Management."""

import logging
from typing import Generator, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from backend.config import DATABASE_URL

logger = logging.getLogger(__name__)

Base = declarative_base()

engine = None
SessionLocal = None

def get_normalized_database_url(url: str) -> str:
    """Ensures PostgreSQL dialect uses psycopg2 driver if not specified."""
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg2://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg2://", 1)
    return url

if DATABASE_URL:
    try:
        norm_url = get_normalized_database_url(DATABASE_URL)
        engine = create_engine(
            norm_url,
            pool_pre_ping=True,
            pool_size=10,
            max_overflow=20,
            echo=False,
            connect_args={"connect_timeout": 3},
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        logger.info("[Database] PostgreSQL engine initialized.")
    except Exception as e:
        logger.warning(f"[Database] Could not create database engine with DATABASE_URL: {e}")
        engine = None
        SessionLocal = None


def is_db_connected() -> bool:
    """Verifies active connectivity to PostgreSQL database."""
    if not engine:
        return False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as err:
        logger.debug(f"[Database] Connection check failed: {err}")
        return False


from contextlib import contextmanager

def get_db() -> Generator[Optional[Session], None, None]:
    """Dependency / generator for obtaining a thread-safe database session."""
    if not SessionLocal:
        yield None
        return

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_session():
    """Context manager for obtaining a thread-safe database session in Flask."""
    if not SessionLocal:
        yield None
        return

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



def init_db():
    """Creates database tables automatically if PostgreSQL is connected."""
    if engine and is_db_connected():
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("[Database] PostgreSQL tables verified/created successfully.")
        except Exception as e:
            logger.error(f"[Database] Failed to initialize database tables: {e}")
    else:
        logger.info("[Database] PostgreSQL not configured or unreachable; operating in file-storage mode.")
