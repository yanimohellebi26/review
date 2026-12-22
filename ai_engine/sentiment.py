"""Ton d'un avis en français, par modèle linéaire lisible.

Chaque mot a un poids, positif ou négatif, appris sur des avis Allociné
(`evaluation/ton.py`) et exporté dans `poids_sentiment.json`. Ici, plus aucun
apprentissage ni dépendance : on additionne des poids.

- la négation (« pas », « sans », « aucun »…) marque les deux mots pleins
  suivants, jusqu'à la ponctuation. « pas beau » a son propre poids, auquel s'ajoute
  une part inversée de celui de « beau » : une négation rare garde ainsi le bon sens ;
- les intensifieurs (« très ») amplifient, les atténuateurs (« assez », « un peu »)
  réduisent ;
- après le dernier « mais », le texte compte davantage que ce qui précède.

Le score est dans [-1, 1]. Chaque terme est renvoyé avec sa contribution : le score
ne dépend que de leur somme.
"""

import json
import re
import unicodedata
from dataclasses import dataclass, field
from math import sqrt, tanh
from pathlib import Path

from .text import normaliser

NEGATEURS = {"pas", "jamais", "aucun", "aucune", "rien", "ni", "sans", "guere"}
# « j'aime pas » (oral) : ces mots nient aussi le mot placé juste avant.
NEGATEURS_POSTPOSES = {"pas", "jamais", "guere"}
INTENSIFIEURS = {
    "tres", "vraiment", "tellement", "extremement", "profondement",
    "absolument", "totalement", "super", "hyper", "incroyablement",
}
ATTENUATEURS = {"assez", "plutot", "moyennement", "relativement"}
MOTS_VIDES = set(
    "un une le la les l d de du des a au aux et en y ce c cet cette ces ca n ne est sont etait "
    "tout tous toute plus me m se s je j il elle on nous vous ils elles qu que qui mais ou "
    "ai as ont avons avait etre avoir suis cela ca comme si meme deux trois quatre cinq environ "
    "son sa ses mon ma mes par pour dans sur avec".split()
)
# Mots de la fiche technique ou de la note, propres aux avis de films : « 90 minutes »
# n'est pas un reproche, même si les avis négatifs comptent souvent les minutes.
HORS_SUJET = {
    "film", "films", "minute", "minutes", "heure", "heures", "etoile", "etoiles", "note",
    "notes", "dvd", "salle", "cinema",
}

# Réglés sur la partie validation d'Allociné.
FENETRE_NEGATION = 2
PART_INVERSEE = 0.75
FACTEUR_INTENSITE = 1.5
FACTEUR_ATTENUATION = 0.6
POIDS_AVANT_MAIS, POIDS_APRES_MAIS = 0.5, 1.5

# « neutre » : aucun mot ne pèse vraiment, ou le score reste près de zéro.
POIDS_NOTABLE = 0.6
SEUIL_NEUTRE = 0.2
# « mitigé » : les deux camps pèsent, et aucun ne l'emporte nettement.
PART_MINORITAIRE = 0.4
SEUIL_MITIGE = 0.7
NB_TERMES_AFFICHES = 8

_MORCEAU_RE = re.compile(r"[^\W_]+|[.!?;:,()\n…]")

_modele = json.loads((Path(__file__).parent / "poids_sentiment.json").read_text(encoding="utf-8"))
# Seul poids fixé à la main. Allociné écarte les avis moyens (2,5 à 3,5 sur 5) : « pas mal »
# n'y survit guère que comme concession dans un avis négatif, et le poids appris est négatif.
POIDS_FIXES = {"pas_mal": 1.5}
POIDS: dict[str, float] = _modele["poids"] | POIDS_FIXES
AMORTI: float = _modele["amorti"]


@dataclass
class Variable:
    """Un mot retenu : sa clé dans le modèle, le texte à montrer, sa valeur avant poids."""

    cle: str
    affiche: str
    valeur: float


@dataclass
class Sentiment:
    score: float
    label: str
    termes: list[tuple[str, float]] = field(default_factory=list)

    def as_dict(self) -> dict:
        """Pour l'API : les termes qui pèsent le plus, dans l'ordre du texte."""
        rangs = sorted(range(len(self.termes)), key=lambda i: -abs(self.termes[i][1]))
        gardes = [self.termes[i] for i in sorted(rangs[:NB_TERMES_AFFICHES])]
        return {
            "score": round(self.score, 3),
            "label": self.label,
            "termes": [{"terme": t, "poids": round(p, 2)} for t, p in gardes if abs(p) >= 0.1],
        }


def _effet_mais(i: int, pivot: int) -> float:
    if pivot < 0:
        return 1.0
    return POIDS_APRES_MAIS if i > pivot else POIDS_AVANT_MAIS


def extraire_variables(texte: str) -> list[Variable]:
    """Les mots pleins du texte, avec négation, intensité et effet de « mais »."""
    texte = unicodedata.normalize("NFC", texte)
    morceaux = [(m, normaliser(m)) for m in _MORCEAU_RE.findall(texte)]
    pivot = max((i for i, (_, mot) in enumerate(morceaux) if mot == "mais"), default=-1)

    variables: list[Variable] = []
    intensite, restant, negateur, precedent = 1.0, 0, "", -2
    for i, (brut, mot) in enumerate(morceaux):
        un_peu = mot == "peu" and i > 0 and morceaux[i - 1][1] == "un"
        suite = [m for _, m in morceaux[i + 1 : i + 3]]
        if not mot[:1].isalnum():
            intensite, restant = 1.0, 0
        elif mot == "pas" and suite[:1] == ["mal"]:
            # « pas mal » est un éloge, « pas mal de » une quantité : ni l'un ni l'autre ne nie.
            if suite[1:] not in (["de"], ["d"]):
                variables.append(Variable("pas_mal", "pas mal", intensite * _effet_mais(i, pivot)))
            intensite = 1.0
        elif mot == "mal" and i > 0 and morceaux[i - 1][1] == "pas":
            continue
        elif mot in NEGATEURS or (mot == "peu" and not un_peu):
            if mot in NEGATEURS_POSTPOSES and precedent == i - 1 and not variables[-1].cle.startswith("non_"):
                variables[-1].cle = "non_" + variables[-1].cle
                variables[-1].affiche += " " + brut.lower()
            restant, negateur = FENETRE_NEGATION, brut.lower()
        elif mot in INTENSIFIEURS:
            intensite = FACTEUR_INTENSITE
        elif mot in ATTENUATEURS or un_peu:
            intensite = FACTEUR_ATTENUATION
        elif not (mot in MOTS_VIDES or mot in HORS_SUJET or mot.isdigit() or len(mot) < 2):
            valeur = intensite * _effet_mais(i, pivot)
            if restant:
                variables.append(Variable("non_" + mot, f"{negateur} {brut.lower()}", valeur))
                restant -= 1
            else:
                variables.append(Variable(mot, brut.lower(), valeur))
            intensite, precedent = 1.0, i
    return variables


def totaliser(variables: list[Variable]) -> dict[str, float]:
    """Valeur de chaque variable du modèle ; un mot nié compte aussi à l'envers du mot."""
    totaux: dict[str, float] = {}
    for v in variables:
        totaux[v.cle] = totaux.get(v.cle, 0.0) + v.valeur
        if v.cle.startswith("non_"):
            mot = v.cle.removeprefix("non_")
            totaux[mot] = totaux.get(mot, 0.0) - PART_INVERSEE * v.valeur
    return totaux


def _poids(cle: str) -> float:
    if cle.startswith("non_"):
        return POIDS.get(cle, 0.0) - PART_INVERSEE * POIDS.get(cle.removeprefix("non_"), 0.0)
    return POIDS.get(cle, 0.0)


def _libeller(score: float, positif: float, negatif: float) -> str:
    """Règle fixée à la main : Allociné n'a ni avis neutre ni avis mitigé pour l'apprendre."""
    fort, faible = max(positif, negatif), min(positif, negatif)
    if fort < POIDS_NOTABLE:
        return "neutre"
    if faible >= PART_MINORITAIRE * fort and abs(score) < SEUIL_MITIGE:
        return "mitigé"
    if abs(score) < SEUIL_NEUTRE:
        return "neutre"
    return "positif" if score > 0 else "négatif"


def analyser_sentiment(texte: str) -> Sentiment:
    connues = [v for v in extraire_variables(texte) if _poids(v.cle)]
    if not connues:
        return Sentiment(score=0.0, label="neutre")

    # `AMORTI` garde un score prudent quand l'avis tient en un ou deux mots.
    norme = sqrt(sum(x * x for x in totaliser(connues).values()) + AMORTI)
    termes = [(v.affiche, _poids(v.cle) * v.valeur / norme) for v in connues]

    score = tanh(sum(p for _, p in termes) / 2)
    positif = sum(p for _, p in termes if p > 0)
    negatif = -sum(p for _, p in termes if p < 0)
    return Sentiment(score=score, label=_libeller(score, positif, negatif), termes=termes)
