from dotenv import load_dotenv
from pathlib import Path
import os

# Charger le .env à la racine du projet
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=env_path)

# Variables principales
APP_NAME = os.getenv("APP_NAME")
APP_ENV = os.getenv("APP_ENV")
FRONTEND_URL = os.getenv("FRONTEND_URL")
DATABASE_URL = os.getenv("DATABASE_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")