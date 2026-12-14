"""Configuration lue dans les variables d'environnement (voir `.env.example`)."""

import os
from pathlib import Path

from dotenv import load_dotenv

# En local, un fichier `.env` à la racine du dépôt est chargé s'il existe.
# Les variables déjà définies (docker compose, CI) restent prioritaires.
ROOT_DIR = Path(__file__).resolve().parents[3]
_ROOT_ENV = ROOT_DIR / ".env"
if _ROOT_ENV.is_file():
    load_dotenv(_ROOT_ENV, override=False)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./rawview.db")

# Catalogue des œuvres chargé au premier démarrage (base vide).
CATALOGUE_PATH = Path(os.getenv("RAWVIEW_CATALOGUE", ROOT_DIR / "data" / "oeuvres.json"))

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")
    if origin.strip()
]
