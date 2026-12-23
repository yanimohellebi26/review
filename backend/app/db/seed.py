"""Création des tables et chargement du catalogue de démonstration."""

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import Avis, Oeuvre
from app.services.analyse import analyser_avis


def initialiser(engine, catalogue: Path) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        charger_catalogue(db, catalogue)


def charger_catalogue(db: Session, catalogue: Path) -> int:
    """Ajoute les œuvres absentes et leurs avis d'exemple, met à jour l'extrait des autres. Idempotent."""
    donnees = json.loads(catalogue.read_text(encoding="utf-8"))
    existantes = {o.id: o for o in db.scalars(select(Oeuvre))}
    ajoutees = 0
    for o in donnees["oeuvres"]:
        if o["id"] in existantes:
            existantes[o["id"]].indice = o["indice"]
            continue
        db.add(
            Oeuvre(
                id=o["id"], type=o["type"], titre=o["titre"], auteur=o["auteur"],
                annee=o.get("annee"), indice=o["indice"],
            )
        )
        for i, ex in enumerate(o.get("exemples", []), start=1):
            analyse = analyser_avis(ex["texte"], ex["note"])
            db.add(
                Avis(
                    oeuvre_id=o["id"], reviewer=f"exemple-{o['id']}-{i}",
                    note=ex["note"], texte=ex["texte"],
                    sentiment_score=analyse.sentiment["score"],
                    sentiment_label=analyse.sentiment["label"],
                    signaux=analyse.codes, exemple=True,
                )
            )
        ajoutees += 1
    db.commit()
    return ajoutees
