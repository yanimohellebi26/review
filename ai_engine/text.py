"""Outils de texte partagés par les modules d'analyse."""

import re
import unicodedata

_TOKEN_RE = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?")


def normaliser(texte: str) -> str:
    """Minuscules, sans accents, apostrophes typographiques unifiées."""
    texte = texte.lower().replace("’", "'").replace("`", "'")
    decompose = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c))


def tokeniser(texte: str) -> list[str]:
    """Découpe un texte normalisé en mots ; « l'ennui » donne « l' » + « ennui »."""
    tokens: list[str] = []
    for brut in _TOKEN_RE.findall(normaliser(texte)):
        if "'" in brut:
            tete, queue = brut.split("'", 1)
            tokens.extend([tete, queue])
        else:
            tokens.append(brut)
    return tokens
