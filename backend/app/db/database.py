"""Connexion SQLAlchemy (SQLite en local, PostgreSQL avec docker compose)."""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DATABASE_URL


def creer_engine(url: str):
    options = {}
    if url.startswith("sqlite"):
        # FastAPI sert les requêtes depuis plusieurs threads.
        options["connect_args"] = {"check_same_thread": False}
    return create_engine(url, pool_pre_ping=True, **options)


engine = creer_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dépendance FastAPI : une session par requête."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
