"""Version anglaise : catalogue complet, et un moteur qui se tait devant un texte qu'il ne lit pas."""

import json

import pytest

from ai_engine import detecter_langue
from app.core.config import CATALOGUE_PATH
from app.services.identifiants import id_public

CATALOGUE = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["oeuvres"]
RACINE = CATALOGUE_PATH.parents[1]


def deposer(client, reviewer, texte, langue="en", oeuvre=CATALOGUE[0]):
    avis = {"oeuvre_id": id_public(oeuvre["id"]), "reviewer": reviewer, "note": 9, "texte": texte}
    return client.post("/avis/", json={**avis, "langue": langue})


@pytest.mark.parametrize(
    ("texte", "defaut", "attendu"),
    [
        ("This is a very calm picture.", "fr", "en"),
        ("It's slow and I don't like it.", "fr", "en"),
        ("Une lumière très douce.", "en", "fr"),
        ("Pas une seconde d'ennui.", "en", "fr"),
        ("Sublime, simple.", "fr", "fr"),
        ("Sublime, simple.", "en", "en"),
    ],
)
def test_langue(texte, defaut, attendu):
    assert detecter_langue(texte, defaut) == attendu


def test_avis_francais_connus_restent_lus():
    """Les 120 avis courts de l'évaluation et les avis d'exemple sont tous reconnus comme français."""
    courts = json.loads((RACINE / "evaluation" / "avis_courts.json").read_text(encoding="utf-8"))["avis"]
    textes = [a["texte"] for a in courts] + [e["texte"] for o in CATALOGUE for e in o["exemples"]]
    assert len(textes) == 120 + 39
    assert [t for t in textes if detecter_langue(t) != "fr"] == []


def test_exemples_anglais_reconnus():
    textes = [t for o in CATALOGUE for t in o["en"]["exemples"]]
    assert [t for t in textes if detecter_langue(t, "en") != "en"] == []


def test_avis_en_anglais_sans_verdict(client, reviewer):
    r = deposer(client, reviewer, "This is a very beautiful classic, but too long.")
    assert r.status_code == 201
    assert r.json()["analyse"] == {"langue": "en", "sentiment": None, "signaux": []}


def test_avis_francais_dans_l_interface_anglaise(client, reviewer):
    analyse = deposer(client, reviewer, "Un classique, mais vraiment magnifique.").json()["analyse"]
    assert analyse["sentiment"]["label"] == "positif"
    assert [s["code"] for s in analyse["signaux"]] == ["reputation"]


@pytest.mark.parametrize("oeuvre", CATALOGUE, ids=lambda o: id_public(o["id"]))
def test_revelation_traduite(client, reviewer, oeuvre):
    corps = deposer(client, reviewer, "A calm and lovely thing.", oeuvre=oeuvre).json()
    assert corps["oeuvre"]["en"]["titre"] == oeuvre["en"]["titre"]
    assert corps["oeuvre"]["en"]["credit"]
    assert [a["texte_en"] for a in corps["communaute"]["avis"]] == oeuvre["en"]["exemples"]
    historique = client.get(f"/profil/{reviewer}").json()["historique"]
    assert [h["oeuvre_en"] for h in historique] == [oeuvre["en"]["titre"]]


def test_langue_inconnue_refusee(client, reviewer):
    assert deposer(client, reviewer, "Ein schönes Bild.", langue="de").status_code == 422
