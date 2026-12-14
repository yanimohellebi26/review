"""Le point d'entrée de la démo Vercel (api/index.py) : l'API sous /api, base prête à l'import."""

import importlib.util
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

RACINE = Path(__file__).resolve().parents[2]
ENTREE = RACINE / "api" / "index.py"


def _epingles(fichier: Path) -> set[str]:
    lignes = (ligne.split("#")[0].strip() for ligne in fichier.read_text().splitlines())
    return {ligne for ligne in lignes if ligne and not ligne.startswith("-")}


def test_dependances_vercel_identiques_au_backend():
    vercel = _epingles(RACINE / "requirements.txt")
    assert vercel and vercel <= _epingles(RACINE / "backend" / "requirements.txt")


@pytest.fixture(scope="module")
def vercel():
    spec = importlib.util.spec_from_file_location("rawview_vercel", ENTREE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Sans `with` : comme sur Vercel, rien ne garantit l'événement de démarrage.
    return TestClient(module.app)


def test_api_servie_sous_le_prefixe_api(vercel):
    assert vercel.get("/api/health").json() == {"status": "ok"}
    assert vercel.get("/health").status_code == 404


def test_parcours_a_l_aveugle_via_vercel(vercel, reviewer):
    r = vercel.get("/api/oeuvre/aleatoire", params={"reviewer": reviewer})
    assert r.status_code == 200
    oid = r.json()["id"]
    assert vercel.get(f"/api/avis/summary/{oid}", params={"reviewer": reviewer}).status_code == 403

    r = vercel.post(
        "/api/avis/",
        json={"oeuvre_id": oid, "reviewer": reviewer, "note": 8, "texte": "Très touchant."},
    )
    assert r.status_code == 201
    assert r.json()["communaute"]["nb_avis"] >= 3
    assert vercel.get(f"/api/profil/{reviewer}").json()["nb_avis"] == 1
