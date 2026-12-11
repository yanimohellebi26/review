"""Le parcours à l'aveugle, de bout en bout, à travers l'API."""

import json

from app.core.config import CATALOGUE_PATH

CATALOGUE = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["oeuvres"]


def deposer(client, reviewer, oeuvre_id, note=7, texte="Une belle surprise, très touchante."):
    return client.post(
        "/avis/", json={"oeuvre_id": oeuvre_id, "reviewer": reviewer, "note": note, "texte": texte}
    )


def test_sante(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_oeuvre_masquee_ne_revele_ni_titre_ni_notes(client, reviewer):
    r = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer})
    assert r.status_code == 200
    assert set(r.json()) == {"id", "type", "indice"}
    oeuvre = next(o for o in CATALOGUE if o["id"] == r.json()["id"])
    assert oeuvre["titre"] not in r.text and oeuvre["auteur"] not in r.text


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
    oeuvre = next(o for o in CATALOGUE if o["id"] == oid)
    assert corps["oeuvre"]["titre"] == oeuvre["titre"]

    # La moyenne des autres exclut mon propre avis.
    notes_exemples = [e["note"] for e in oeuvre["exemples"]]
    communaute = corps["communaute"]
    assert communaute["nb_avis"] >= len(notes_exemples)
    assert communaute["nb_exemples"] == len(notes_exemples)
    assert all(a["texte"] != "Un classique, mais vraiment magnifique." for a in communaute["avis"])
    assert corps["ecart"] == round(9 - communaute["moyenne"], 2)

    assert corps["analyse"]["sentiment"]["label"] == "positif"
    assert [s["code"] for s in corps["analyse"]["signaux"]] == ["reputation"]


def test_un_seul_avis_par_oeuvre(client, reviewer):
    oid = client.get("/oeuvre/aleatoire", params={"reviewer": reviewer}).json()["id"]
    assert deposer(client, reviewer, oid).status_code == 201
    assert deposer(client, reviewer, oid).status_code == 409


def test_validation_des_entrees(client, reviewer):
    oid = CATALOGUE[0]["id"]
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
