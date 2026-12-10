from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import reviews
from app.core.config import CORS_ORIGINS

app = FastAPI()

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
