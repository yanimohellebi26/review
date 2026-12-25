"""Ton des avis courts : le signe du score comparé à l'étiquette, sur `avis_courts.json`.

    python evaluation/ton_court.py   # tableaux du README, sans dépendance ni téléchargement
"""

import json
import sys
from collections import Counter
from math import sqrt
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from ai_engine import analyser_sentiment  # noqa: E402

AVIS = json.loads((RACINE / "evaluation" / "avis_courts.json").read_text(encoding="utf-8"))["avis"]


def wilson(k: int, n: int) -> str:
    """Intervalle de confiance à 95 %, en pourcentage."""
    p, z = k / n, 1.96
    centre, marge = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    bas, haut = (centre - marge) / (1 + z * z / n), (centre + marge) / (1 + z * z / n)
    return f"{100 * bas:.0f}–{100 * haut:.0f} %"


def main() -> None:
    mesures = [(a, analyser_sentiment(a["texte"])) for a in AVIS]
    justes = [(a, s, s.score * (1 if a["ton"] == "positif" else -1) > 0) for a, s in mesures]

    print("| Œuvre | Avis | Bon signe | Exactitude | IC 95 % |\n|---|---:|---:|---:|---:|")
    for genre in [*dict.fromkeys(a["genre"] for a in AVIS), None]:
        lot = [juste for a, _, juste in justes if genre in (None, a["genre"])]
        k, n = sum(lot), len(lot)
        print(f"| {genre or '**Ensemble**'} | {n} | {k} | {100 * k / n:.0f} % | {wilson(k, n)} |")

    print("\n| Étiquette | négatif | mitigé | neutre | positif |\n|---|---:|---:|---:|---:|")
    for ton in ("négatif", "positif"):
        compte = Counter(s.label for a, s in mesures if a["ton"] == ton)
        print(f"| {ton} | " + " | ".join(str(compte[lib]) for lib in ("négatif", "mitigé", "neutre", "positif")) + " |")

    print("\nQuand le moteur tranche (« positif » ou « négatif »), selon la force du score :")
    for bas, haut in ((0, 0.5), (0.5, 0.8), (0.8, 1.01)):
        lot = [juste for _, s, juste in justes if s.label in ("positif", "négatif") and bas <= abs(s.score) < haut]
        if lot:
            print(f"- score entre {bas} et {min(haut, 1)} : {sum(lot)} justes sur {len(lot)}")

    print("\nErreurs :")
    for a, s, juste in justes:
        if not juste:
            print(f"- {a['ton']}, score {s.score:+.2f} ({s.label}) : « {a['texte']} »")


if __name__ == "__main__":
    main()
