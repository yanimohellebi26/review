"""Rien, dans ce qui est montré avant la note, ne nomme l'œuvre : texte, URL, octets du fichier."""

import json
import re
from pathlib import Path

import pytest

from ai_engine.text import tokeniser
from app.core.config import CATALOGUE_PATH
from app.services import catalogue
from app.services.identifiants import id_public

RACINE = Path(__file__).resolve().parents[2]
STATIQUE = RACINE / "frontend" / "static"
OEUVRES = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["oeuvres"]
AVEC_MEDIA = [o for o in OEUVRES if "media" in o]
# Mots trop courants pour trahir quoi que ce soit, ou qui sont le type de l'œuvre.
BANALS = {"les", "des", "chez", "cote", "dans", "sous", "grand", "van", "mille", "vingt", "the", "under"}


def cles(oeuvre: dict) -> set[str]:
    """Mots significatifs du titre, de l'auteur et de la clé interne, sans accents."""
    texte = f"{oeuvre['titre']} {oeuvre['en']['titre']} {oeuvre['auteur']} {oeuvre['id'].replace('-', ' ')}"
    return {m for m in tokeniser(texte) if len(m) >= 3} - BANALS


def chemin(url: str) -> Path:
    return STATIQUE / url.lstrip("/")


def metadonnees(octets: bytes) -> str:
    """Suites de caractères lisibles d'un fichier (titres ID3, EXIF, atomes mp4…)."""
    return " ".join(m.decode() for m in re.findall(rb"[\x20-\x7e]{6,}", octets)).lower()


def test_huit_oeuvres_se_voient_ou_s_ecoutent():
    assert len(OEUVRES) == 13
    genres = {"musique": "audio", "film": "video", "tableau": "image"}
    for o in OEUVRES:
        m = catalogue.media(o["id"])
        assert (m.genre if m else None) == genres.get(o["type"]), o["id"]


@pytest.mark.parametrize("oeuvre", OEUVRES, ids=lambda o: id_public(o["id"]))
def test_l_extrait_ne_nomme_pas_l_oeuvre(oeuvre):
    for indice in (oeuvre["indice"], oeuvre["en"]["indice"]):
        assert not cles(oeuvre) & set(tokeniser(indice))


@pytest.mark.parametrize("oeuvre", AVEC_MEDIA, ids=lambda o: id_public(o["id"]))
def test_media_anonyme(oeuvre):
    m = catalogue.media(oeuvre["id"])
    for url in filter(None, (m.url, m.affiche)):
        assert re.fullmatch(r"/oeuvres/[0-9a-f]{16}\.(mp3|mp4|webp)", url)
        octets = chemin(url).read_bytes()
        # x264 inscrit ses réglages dans le fichier : « constrained_intra » contient « train ».
        lisible = metadonnees(octets).replace("constrained_intra", "")
        assert not [mot for mot in cles(oeuvre) if mot in url]
        # Trois lettres se retrouvent par hasard dans des données compressées.
        assert not [mot for mot in cles(oeuvre) if len(mot) >= 4 and mot in lisible]
        # Aucun bloc de métadonnées : ID3 en tête ou en queue, EXIF/XMP, étiquettes mp4.
        assert not octets.startswith(b"ID3") and octets[-128:-125] != b"TAG"
        assert b"EXIF" not in octets[:64] and b"XMP " not in octets and b"\xa9nam" not in octets
        assert len(octets) < 1_800_000, "trop lourd pour un mobile"
    if m.duree is not None:
        assert m.duree <= 30


@pytest.mark.parametrize("oeuvre", AVEC_MEDIA, ids=lambda o: id_public(o["id"]))
def test_credits_seulement_apres_la_note(oeuvre):
    c = catalogue.credit(oeuvre["id"])
    assert c.source.startswith("https://commons.wikimedia.org/wiki/File:")
    assert c.texte and c.licence and c.licence_url.startswith("https://creativecommons.org/")


def test_reponse_masquee_sans_credit_puis_revelee(client, reviewer):
    r = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer})
    masquee = r.json()
    oeuvre = next(o for o in OEUVRES if id_public(o["id"]) == masquee["id"])
    assert masquee["type"] == "tableau"
    assert oeuvre["media"]["credit"] not in r.text and "commons" not in r.text
    avis = {"oeuvre_id": masquee["id"], "reviewer": reviewer, "note": 7, "texte": "Très lumineux, j'aime."}
    revelee = client.post("/avis/", json=avis).json()["oeuvre"]
    assert revelee["credit"]["texte"] == oeuvre["media"]["credit"]
    assert chemin(revelee["media"]["url"]).is_file()


def test_signature_masquee_avant_la_note():
    avant, apres = catalogue.media("impression"), catalogue.media("impression", revelee=True)
    assert avant.url != apres.url
    assert chemin(apres.url).is_file()


def test_pas_de_fichier_orphelin():
    servis = {
        chemin(u).name
        for o in AVEC_MEDIA
        for m in (catalogue.media(o["id"]), catalogue.media(o["id"], revelee=True))
        for u in (m.url, m.affiche) if u
    }
    assert {f.name for f in (STATIQUE / "oeuvres").iterdir()} == servis


def test_oeuvre_retiree_du_catalogue_plus_proposee(client, reviewer):
    """Une base remplie avant le changement de catalogue garde l'œuvre, sans la proposer."""
    from sqlalchemy.orm import Session

    from app.db.database import engine
    from app.db.models import Oeuvre

    with Session(engine) as db:
        db.add(Oeuvre(id="retiree", type="tableau", titre="Retirée", auteur="X", annee=1900, indice="…"))
        db.commit()
    try:
        vus = {
            client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).json()["id"] for _ in range(20)
        }
        assert id_public("retiree") not in vus
    finally:
        with Session(engine) as db:
            db.delete(db.get(Oeuvre, "retiree"))
            db.commit()
