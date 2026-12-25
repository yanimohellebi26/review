"""Le parcours à l'aveugle, de bout en bout, à travers l'API."""

import json
import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ai_engine.text import tokeniser
from app.core.config import CATALOGUE_PATH
from app.db.database import get_db
from app.main import app
from app.services.identifiants import id_public

CATALOGUE = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["oeuvres"]
PAR_ID_PUBLIC = {id_public(o["id"]): o for o in CATALOGUE}


def deposer(client, reviewer, oeuvre_id, note=7, texte="Une belle surprise, très touchante."):
    return client.post(
        "/avis/", json={"oeuvre_id": oeuvre_id, "reviewer": reviewer, "note": note, "texte": texte}
    )


def test_sante(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_sante_sans_base(client):
    absente = create_engine("sqlite:////dossier-absent/rawview.db")
    app.dependency_overrides[get_db] = lambda: Session(absente)
    try:
        assert client.get("/health").status_code == 503
    finally:
        app.dependency_overrides.clear()


def test_oeuvre_masquee_ne_revele_ni_titre_ni_notes(client, reviewer):
    r = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer})
    assert r.status_code == 200
    assert set(r.json()) == {"id", "type", "indice", "media", "en"}
    assert set(r.json()["en"]) == {"indice"}
    oeuvre = PAR_ID_PUBLIC[r.json()["id"]]
    assert oeuvre["titre"] not in r.text and oeuvre["auteur"] not in r.text
    assert oeuvre["en"]["titre"] not in r.text


def test_identifiants_opaques_sur_tout_le_catalogue(client, reviewer):
    """Aucun mot du titre, de l'auteur ou de la clé interne dans l'identifiant renvoyé."""
    recus = set()
    for _ in CATALOGUE:
        public = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).json()["id"]
        oeuvre = PAR_ID_PUBLIC[public]
        mots = tokeniser(f"{oeuvre['titre']} {oeuvre['auteur']} {oeuvre['id'].replace('-', ' ')}")
        assert not [m for m in mots if len(m) >= 3 and m in public.lower()]
        recus.add(public)
        assert deposer(client, reviewer, public).status_code == 201
    assert len(recus) == len(CATALOGUE)


def test_recharger_sans_noter_parcourt_tout_le_catalogue(client, reviewer):
    vues = []
    for _ in CATALOGUE:
        r = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer, "vues": ",".join(vues)})
        vues.append(r.json()["id"])
    assert set(vues) == set(PAR_ID_PUBLIC)
    assert client.get(
        "/oeuvre/aleatoire", params={"reviewer": reviewer, "vues": "clair-de-lune"}
    ).status_code == 422


def test_identifiant_public_stable():
    """Valeur figée : une autre instance (démo Vercel) doit retrouver la même œuvre."""
    assert id_public("clair-de-lune") == "a1d9941bc7ee80af"


@pytest.mark.parametrize("cle_interne", ["clair-de-lune", "fantasmagorie"])
def test_cle_interne_refusee(client, reviewer, cle_interne):
    assert deposer(client, reviewer, cle_interne).status_code == 404
    r = client.get(f"/avis/summary/{cle_interne}", params={"reviewer": reviewer})
    assert r.status_code == 404


def test_avis_des_autres_interdits_avant_de_noter(client, reviewer):
    oid = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).json()["id"]
    assert client.get(f"/avis/summary/{oid}", params={"reviewer": reviewer}).status_code == 403
    assert deposer(client, reviewer, oid).status_code == 201
    r = client.get(f"/avis/summary/{oid}", params={"reviewer": reviewer})
    assert r.status_code == 200
    assert r.json()["communaute"]["nb_avis"] >= 3


def test_revelation_apres_avis(client, reviewer):
    oid = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).json()["id"]
    r = deposer(client, reviewer, oid, note=9, texte="Un classique, mais vraiment magnifique.")
    assert r.status_code == 201
    corps = r.json()
    oeuvre = PAR_ID_PUBLIC[oid]
    assert corps["oeuvre"]["id"] == oid
    assert corps["oeuvre"]["titre"] == oeuvre["titre"]

    # La moyenne des autres exclut mon propre avis.
    notes_exemples = [e["note"] for e in oeuvre["exemples"]]
    communaute = corps["communaute"]
    assert communaute["nb_avis"] >= len(notes_exemples)
    assert communaute["nb_exemples"] == len(notes_exemples)
    assert all(a["texte"] != "Un classique, mais vraiment magnifique." for a in communaute["avis"])
    assert sum(communaute["repartition"].values()) == communaute["nb_avis"]
    assert corps["ecart"] == round(9 - communaute["moyenne"], 2)

    assert corps["analyse"]["sentiment"]["label"] == "positif"
    assert [s["code"] for s in corps["analyse"]["signaux"]] == ["reputation"]


def test_texte_d_un_visiteur_jamais_montre_aux_autres(client):
    """La note compte dans la moyenne ; le texte reste entre l'auteur et l'application."""
    oid = id_public(CATALOGUE[0]["id"])
    premier, second = str(uuid.uuid4()), str(uuid.uuid4())
    avant = deposer(client, premier, oid, note=1, texte="Phrase écrite par un visiteur.").json()["communaute"]
    r = deposer(client, second, oid)
    resume = client.get(f"/avis/summary/{oid}", params={"reviewer": second})
    for reponse in (r, resume):
        communaute = reponse.json()["communaute"]
        assert "Phrase écrite par un visiteur." not in reponse.text
        assert communaute["nb_avis"] == avant["nb_avis"] + 1
        assert {a["texte"] for a in communaute["avis"]} == {e["texte"] for e in CATALOGUE[0]["exemples"]}


def test_un_seul_avis_par_oeuvre(client, reviewer):
    oid = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).json()["id"]
    assert deposer(client, reviewer, oid).status_code == 201
    assert deposer(client, reviewer, oid).status_code == 409


def test_validation_des_entrees(client, reviewer):
    oid = id_public(CATALOGUE[0]["id"])
    assert deposer(client, reviewer, oid, note=0).status_code == 422
    assert deposer(client, reviewer, oid, note=11).status_code == 422
    assert deposer(client, reviewer, oid, texte="   court   ").status_code == 422
    assert deposer(client, "exemple-albatros-9", oid).status_code == 422
    assert deposer(client, "x", oid).status_code == 422
    assert deposer(client, reviewer, "inconnue").status_code == 404
    assert client.get("/oeuvre/aleatoire", params={"reviewer": "../x"}).status_code == 422


def test_catalogue_epuise_puis_profil(client, reviewer):
    vues = set()
    for _ in CATALOGUE:
        r = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer})
        assert r.status_code == 200
        oid = r.json()["id"]
        assert oid not in vues, "une œuvre déjà notée a été reproposée"
        vues.add(oid)
        assert deposer(client, reviewer, oid, note=2, texte="Plat et ennuyeux pour moi.").status_code == 201
    assert client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).status_code == 404

    p = client.get(f"/profil/{reviewer}").json()
    assert p["nb_avis"] == len(CATALOGUE)
    assert p["profil"] == "exigeant"
    assert len(p["historique"]) == len(CATALOGUE)


def test_chargement_du_catalogue_idempotent(client):
    from sqlalchemy.orm import Session

    from app.db.database import engine
    from app.db.seed import charger_catalogue

    with Session(engine) as db:
        assert charger_catalogue(db, CATALOGUE_PATH) == 0
