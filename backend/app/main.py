from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import reviews

app = FastAPI()

app.include_router(reviews.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Autorise toutes les origines
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "RAWVIEW API est en ligne"}
