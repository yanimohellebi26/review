"""Parcours « avis à l'aveugle » : découvrir, noter, puis seulement comparer."""

from collections import Counter
from statistics import mean

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ai_engine import AvisProfil, calculer_profil, choisir_oeuvre
from app.db.database import get_db
from app.db.models import Avis, Oeuvre
from app.schemas import (
    REVIEWER_PATTERN,
    AvisCommunaute,
    AvisEntree,
    Communaute,
    OeuvreMasquee,
    OeuvreRevelee,
    Resume,
    Revelation,
)
from app.services import catalogue
from app.services.analyse import analyser_avis
from app.services.identifiants import id_public, trouver_oeuvre

router = APIRouter()

NB_AVIS_AFFICHES = 5


def _communaute(db: Session, oeuvre_id: str, sauf: str) -> Communaute:
    """Notes des autres sur l'œuvre (celle du demandeur exclue).

    Le texte d'un visiteur n'est jamais renvoyé à un autre : seuls les avis d'exemple sont cités.
    """
    autres = list(
        db.scalars(
            select(Avis)
            .where(Avis.oeuvre_id == oeuvre_id, Avis.reviewer != sauf)
            .order_by(Avis.id)
        )
    )
    return Communaute(
        nb_avis=len(autres),
        nb_exemples=sum(a.exemple for a in autres),
        moyenne=round(mean(a.note for a in autres), 2) if autres else None,
        repartition=dict(Counter(a.note for a in autres)),
        sentiments=dict(Counter(a.sentiment_label for a in autres)),
        signaux=dict(Counter(code for a in autres for code in a.signaux)),
        avis=[
            AvisCommunaute(
                note=a.note, texte=a.texte, texte_en=catalogue.exemple_anglais(oeuvre_id, a.texte),
                sentiment=a.sentiment_label, exemple=a.exemple,
            )
            for a in [a for a in autres if a.exemple][:NB_AVIS_AFFICHES]
        ],
    )


def _revelee(o: Oeuvre) -> OeuvreRevelee:
    return OeuvreRevelee(
        id=id_public(o.id), type=o.type, indice=o.indice, titre=o.titre, auteur=o.auteur, annee=o.annee,
        media=catalogue.media(o.id, revelee=True), credit=catalogue.credit(o.id),
        en=catalogue.anglais(o.id, revelee=True),
    )


@router.get("/oeuvre/aleatoire", response_model=OeuvreMasquee, tags=["parcours"])
def oeuvre_a_l_aveugle(
    reviewer: str = Query(pattern=REVIEWER_PATTERN),
    vues: str = Query(default="", max_length=2000, pattern=r"^[0-9a-f,]*$"),
    db: Session = Depends(get_db),
):
    """Une œuvre pas encore notée, masquée : identifiant opaque, type, extrait et média anonyme.

    `vues` : identifiants publics déjà montrés, séparés par des virgules, du plus ancien au
    dernier. Le navigateur les retient ; ils ne sont proposés à nouveau qu'après les autres.
    """
    oeuvres = [
        (oid, t) for oid, t in db.execute(select(Oeuvre.id, Oeuvre.type)).tuples()
        if catalogue.au_catalogue(oid)
    ]
    deja = set(db.scalars(select(Avis.oeuvre_id).where(Avis.reviewer == reviewer)))
    cles = {id_public(oid): oid for oid, _ in oeuvres}
    deja_vues = [cles[v] for v in vues.split(",") if v in cles]
    choix = choisir_oeuvre(oeuvres, deja, deja_vues=deja_vues)
    if choix is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tu as noté toutes les œuvres du catalogue.")
    o = db.get(Oeuvre, choix)
    return OeuvreMasquee(
        id=id_public(o.id), type=o.type, indice=o.indice, media=catalogue.media(o.id),
        en=catalogue.anglais(o.id),
    )


@router.post("/avis/", response_model=Revelation, status_code=status.HTTP_201_CREATED, tags=["parcours"])
def deposer_avis(entree: AvisEntree, db: Session = Depends(get_db)):
    """Enregistre l'avis, l'analyse, puis révèle l'œuvre et l'avis des autres."""
    oeuvre = trouver_oeuvre(db, entree.oeuvre_id)
    if oeuvre is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Œuvre inconnue.")

    analyse = analyser_avis(entree.texte, entree.note, entree.langue)
    avis = Avis(
        oeuvre_id=oeuvre.id, reviewer=entree.reviewer, note=entree.note, texte=entree.texte,
        sentiment_score=analyse.score, sentiment_label=analyse.label,
        signaux=analyse.codes,
    )
    db.add(avis)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Tu as déjà noté cette œuvre.") from None
    db.refresh(avis)

    communaute = _communaute(db, oeuvre.id, sauf=entree.reviewer)
    ecart = round(entree.note - communaute.moyenne, 2) if communaute.moyenne is not None else None
    return Revelation(
        avis_id=avis.id,
        note=avis.note,
        analyse={"langue": analyse.langue, "sentiment": analyse.sentiment, "signaux": analyse.signaux},
        oeuvre=_revelee(oeuvre),
        communaute=communaute,
        ecart=ecart,
    )


@router.get("/avis/summary/{oeuvre_id}", response_model=Resume, tags=["parcours"])
def resume_des_avis(
    oeuvre_id: str,
    reviewer: str = Query(pattern=REVIEWER_PATTERN),
    db: Session = Depends(get_db),
):
    """Notes des autres et avis d'exemple, seulement après avoir soi-même noté l'œuvre."""
    oeuvre = trouver_oeuvre(db, oeuvre_id)
    if oeuvre is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Œuvre inconnue.")
    a_note = db.scalar(
        select(Avis.id).where(Avis.oeuvre_id == oeuvre.id, Avis.reviewer == reviewer)
    )
    if a_note is None:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Note l'œuvre à l'aveugle avant de voir l'avis des autres.",
        )
    return Resume(oeuvre=_revelee(oeuvre), communaute=_communaute(db, oeuvre.id, sauf=reviewer))


@router.get("/profil/{reviewer}", tags=["profil"])
def profil(
    reviewer: str = Path(pattern=REVIEWER_PATTERN), db: Session = Depends(get_db)
):
    """Ton profil de critique : écart de tes notes à l'aveugle avec celles des autres."""
    mes_avis = list(
        db.scalars(select(Avis).where(Avis.reviewer == reviewer).order_by(Avis.cree_le))
    )
    elements, historique = [], []
    for a in mes_avis:
        autres = list(
            db.scalars(select(Avis.note).where(Avis.oeuvre_id == a.oeuvre_id, Avis.reviewer != reviewer))
        )
        moyenne = round(mean(autres), 2) if autres else None
        elements.append(AvisProfil(note=a.note, moyenne_autres=moyenne, signaux=tuple(a.signaux)))
        en = catalogue.anglais(a.oeuvre_id, revelee=True)
        historique.append(
            {
                "oeuvre": a.oeuvre.titre, "oeuvre_en": en.titre if en else None,
                "type": a.oeuvre.type, "note": a.note, "moyenne_autres": moyenne,
            }
        )
    return {**calculer_profil(elements), "historique": historique}
