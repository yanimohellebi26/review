"""Précision des signaux d'influence sociale sur des avis Allociné.

    python evaluation/signaux.py tirer       # tire l'échantillon à annoter (n'écrase rien)
    python evaluation/signaux.py precision   # tableau du README, depuis les annotations

Les règles ont été réglées sur les parties validation et test ; l'échantillon vient
des 40 000 premiers avis de la partie train, jamais regardés avant. Seule la
précision est mesurée : on lit des déclenchements, pas les avis où le moteur n'a
rien vu, donc le rappel est inconnu.

Consigne d'annotation (« juste » : true ou false ; false en cas de doute) :
- reputation : l'extrait évoque la notoriété ou le statut consacré de l'œuvre notée,
  pas ceux d'un acteur, d'un roman adapté ou d'un autre film ;
- autorite : il évoque l'avis de critiques (presse ou internautes) ou une récompense,
  obtenue ou souhaitée, à propos de l'œuvre notée ou de ses artistes ;
- anti_hype : il juge excessif l'accueil fait par les autres à l'œuvre notée ou à son
  auteur ;
- identification : il montre que l'auteur de l'avis sait de quelle œuvre ou de quel
  artiste il s'agit, ou qu'il l'a déjà vue ; une simple comparaison ne compte pas.
"""

import argparse
import json
import random
from math import sqrt

from allocine import RACINE, charger

from ai_engine import detecter_signaux
from ai_engine.bias_detection import CATEGORIES

ANNOTATIONS = RACINE / "evaluation" / "annotations_signaux.json"
PAR_CATEGORIE = 60
NB_AVIS = 40_000
MARGE = 80
GRAINE = 20261222


def extrait(texte: str, indices: tuple[str, ...]) -> str:
    """Quelques mots autour de chaque expression, l'expression entre crochets."""
    morceaux = []
    for indice in indices[:3]:
        p = texte.find(indice)
        avant, apres = texte[max(0, p - MARGE) : p], texte[p + len(indice) : p + len(indice) + MARGE]
        morceaux.append(" ".join(f"{avant}[{indice}]{apres}".split()))
    return " (…) ".join(morceaux)


def tirer() -> None:
    if ANNOTATIONS.exists():
        raise SystemExit(f"{ANNOTATIONS} existe déjà : supprime-le pour refaire toute l'annotation.")
    trouves: dict[str, list] = {code: [] for code in CATEGORIES}
    for ligne, texte in enumerate(charger("train").review[:NB_AVIS]):
        for s in detecter_signaux(texte):
            trouves[s.code].append(
                {"ligne": ligne, "indices": list(s.indices), "extrait": extrait(texte, s.indices), "juste": None}
            )
    rng = random.Random(GRAINE)
    sortie = {
        code: {
            "declenchements": len(liste),
            "echantillon": sorted(rng.sample(liste, min(PAR_CATEGORIE, len(liste))), key=lambda e: e["ligne"]),
        }
        for code, liste in trouves.items()
    }
    ANNOTATIONS.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Intervalle de confiance à 95 % d'une proportion."""
    p, d = k / n, 1 + z * z / n
    centre, demi = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - demi) / d, (centre + demi) / d


def precision() -> None:
    print("| Catégorie | Déclenchements (40 000 avis) | Annotés | Justes | Précision | IC 95 % |")
    print("|---|---:|---:|---:|---:|---:|")
    for code, bloc in json.loads(ANNOTATIONS.read_text(encoding="utf-8")).items():
        verdicts = [e["juste"] for e in bloc["echantillon"]]
        if None in verdicts:
            raise SystemExit(f"{code} : annotation incomplète.")
        k, n = sum(verdicts), len(verdicts)
        bas, haut = wilson(k, n)
        print(
            f"| {CATEGORIES[code]['libelle']} | {bloc['declenchements']} | {n} | {k} "
            f"| {100 * k / n:.0f} % | {100 * bas:.0f}–{100 * haut:.0f} % |"
        )


if __name__ == "__main__":
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["tirer", "precision"])
    {"tirer": tirer, "precision": precision}[analyseur.parse_args().action]()
