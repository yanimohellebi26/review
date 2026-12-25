from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api import reviews
from app.core.config import CATALOGUE_PATH, CORS_ORIGINS
from app.db.database import engine, get_db
from app.db.seed import initialiser


@asynccontextmanager
async def lifespan(_app: FastAPI):
    initialiser(engine, CATALOGUE_PATH)
    yield


app = FastAPI(
    title="RAWVIEW API",
    description="Avis culturels à l'aveugle : noter d'abord, comparer ensuite.",
    version="0.2.0",
    lifespan=lifespan,
)

app.include_router(reviews.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "RAWVIEW API est en ligne"}


@app.get("/health")
def health(db: Session = Depends(get_db)):
    """Interroge la base : 503 si elle ne répond pas."""
    try:
        db.execute(select(1))
    except SQLAlchemyError:
        raise HTTPException(503, "La base de données ne répond pas.") from None
    return {"status": "ok"}
