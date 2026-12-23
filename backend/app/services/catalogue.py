"""Ce que montre le catalogue courant : œuvres proposées, médias et crédits.

Ces informations viennent des fichiers `data/` et non de la base : une base déjà remplie
n'a pas besoin de migration, et une œuvre retirée du catalogue n'est plus proposée tout en
restant dans l'historique de ceux qui l'ont notée.
"""

import json
from functools import cache

from app.core.config import CATALOGUE_PATH
from app.schemas import Credit, Media

# Servis en statique à côté de l'interface (frontend/static/oeuvres).
BASE_MEDIAS = "/oeuvres/"


@cache
def _catalogue() -> dict[str, dict]:
    donnees = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
    return {o["id"]: o for o in donnees["oeuvres"]}


@cache
def _medias() -> dict[str, dict]:
    chemin = CATALOGUE_PATH.with_name("medias.json")
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.is_file() else {}


def au_catalogue(oeuvre_id: str) -> bool:
    return oeuvre_id in _catalogue()


def media(oeuvre_id: str, revelee: bool = False) -> Media | None:
    """Le fichier à montrer. Avant la note, un tableau signé a sa signature masquée."""
    m = _medias().get(oeuvre_id)
    if m is None:
        return None
    fichier = m.get("fichier_revele", m["fichier"]) if revelee else m["fichier"]
    return Media(
        genre=m["genre"],
        url=BASE_MEDIAS + fichier,
        affiche=BASE_MEDIAS + m["affiche"] if "affiche" in m else None,
        largeur=m.get("largeur"),
        hauteur=m.get("hauteur"),
        duree=m.get("duree"),
        onde=m.get("onde"),
    )


def credit(oeuvre_id: str) -> Credit | None:
    """Interprète ou collection, source et licence : seulement après la note."""
    m = _catalogue().get(oeuvre_id, {}).get("media")
    if m is None:
        return None
    return Credit(
        texte=m["credit"], licence=m["licence"], licence_url=m["licence_url"], source=m["source"]
    )
