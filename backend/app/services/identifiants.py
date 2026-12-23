"""Identifiants publics des œuvres : opaques, pour ne rien révéler avant la note.

La clé primaire (« clair-de-lune ») trahirait l'œuvre dans l'onglet réseau. L'API
n'expose donc qu'une empreinte de cette clé. L'empreinte est fixe : la démo Vercel
recrée sa base à chaque instance, et l'œuvre tirée par l'une doit pouvoir être notée
sur une autre. Ce n'est pas un secret : le catalogue est public, et qui lit le code
peut recalculer la correspondance.
"""

from hashlib import sha256

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Oeuvre


def id_public(oeuvre_id: str) -> str:
    return sha256(f"rawview:{oeuvre_id}".encode()).hexdigest()[:16]


def id_revele(oeuvre_id: str) -> str:
    """Nom du fichier montré après la note, quand il diffère (tableau signé)."""
    return sha256(f"rawview-revele:{oeuvre_id}".encode()).hexdigest()[:16]


def trouver_oeuvre(db: Session, public: str) -> Oeuvre | None:
    """L'œuvre désignée par un identifiant public, ou None."""
    for oeuvre_id in db.scalars(select(Oeuvre.id)):
        if id_public(oeuvre_id) == public:
            return db.get(Oeuvre, oeuvre_id)
    return None
