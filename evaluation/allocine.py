"""Jeu Allociné (Théophile Blard, licence MIT) : téléchargement vérifié, puis lecture.

200 000 avis de films écrits entre 2006 et 2020, étiquetés 0 (note ≤ 2/5) ou 1
(note ≥ 4/5). Les fichiers vont dans `evaluation/donnees/`, ignoré par git.
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))  # pour `ai_engine`

DONNEES = RACINE / "evaluation" / "donnees"
URL = "https://huggingface.co/datasets/tblard/allocine/resolve/main/allocine/{}-00000-of-00001.parquet"
EMPREINTES = {
    "train": "5cdabde7b62d2d56a2bc24e790cb9697057645103b607c281d82092bc5d53307",
    "validation": "c2a25489c7f923475a11756071acc20df1a967b58042ca853698800164e731aa",
    "test": "0e313c31e2db65eae40072f525eb0bc3567817baad70a85f798836b1e5be5a88",
}


def charger(partie: str) -> pd.DataFrame:
    """Colonnes `review` et `label` de la partie demandée (train, validation ou test)."""
    fichier = DONNEES / f"{partie}.parquet"
    if not fichier.exists():
        DONNEES.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL.format(partie), fichier)
    if hashlib.sha256(fichier.read_bytes()).hexdigest() != EMPREINTES[partie]:
        raise SystemExit(f"{fichier} ne correspond pas à l'empreinte attendue : supprime-le et relance.")
    return pd.read_parquet(fichier)
