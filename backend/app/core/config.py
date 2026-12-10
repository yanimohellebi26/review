"""Configuration lue dans les variables d'environnement (voir `.env.example`)."""

import os
from pathlib import Path

from dotenv import load_dotenv

# En local, un fichier `.env` à la racine du dépôt est chargé s'il existe.
# Les variables déjà définies (docker compose, CI) restent prioritaires.
_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"
if _ROOT_ENV.is_file():
    load_dotenv(_ROOT_ENV, override=False)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./rawview.db")

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")
    if origin.strip()
]
