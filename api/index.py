"""Point d'entrée Vercel : l'API FastAPI servie sous /api, à côté de l'interface statique.

La démo en ligne n'a ni base externe ni secret : une base SQLite est créée dans /tmp
(seul dossier inscriptible d'une fonction Vercel) et remplie avec le catalogue au
démarrage de l'instance. Elle disparaît quand l'instance s'arrête.
"""

import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
# `app` vit dans backend/, `ai_engine` à la racine du dépôt.
sys.path[:0] = [str(RACINE), str(RACINE / "backend")]
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/rawview.db")

from starlette.applications import Starlette  # noqa: E402
from starlette.routing import Mount  # noqa: E402

from app.core.config import CATALOGUE_PATH  # noqa: E402
from app.db.database import engine  # noqa: E402
from app.db.seed import initialiser  # noqa: E402
from app.main import app as api  # noqa: E402

# Une application montée ne reçoit pas l'événement de démarrage : on initialise ici.
initialiser(engine, CATALOGUE_PATH)

# Même préfixe que le proxy nginx de docker compose : l'interface appelle /api/...
app = Starlette(routes=[Mount("/api", app=api)])
