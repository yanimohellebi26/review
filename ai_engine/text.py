"""Outils de texte partagés par les modules d'analyse."""

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

# Une suite de lettres ou de chiffres ; l'apostrophe sépare : « l'ennui » donne « l » + « ennui ».
_MOT_RE = re.compile(r"[^\W_]+")
_LIGATURES = str.maketrans({"œ": "oe", "Œ": "Oe", "æ": "ae", "Æ": "Ae"})


@dataclass(frozen=True)
class Mot:
    """Un mot du texte : forme normalisée, et position dans le texte composé (NFC)."""

    norme: str
    debut: int
    fin: int


@lru_cache(maxsize=50_000)
def normaliser(texte: str) -> str:
    """Minuscules, sans accents ni ligatures, apostrophes typographiques unifiées."""
    texte = texte.translate(_LIGATURES).lower().replace("’", "'").replace("`", "'")
    decompose = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c))


def reperer_mots(texte: str) -> tuple[str, list[Mot]]:
    """Le texte composé (NFC) et ses mots, pour retrouver l'extrait d'origine."""
    texte = unicodedata.normalize("NFC", texte)
    return texte, [Mot(normaliser(m.group()), m.start(), m.end()) for m in _MOT_RE.finditer(texte)]


def tokeniser(texte: str) -> list[str]:
    """Les mots normalisés du texte, dans l'ordre."""
    return [m.norme for m in reperer_mots(texte)[1]]
