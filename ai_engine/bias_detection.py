"""Repérage de signaux d'influence sociale dans le texte d'un avis.

RAWVIEW fait noter une œuvre à l'aveugle ; ce module signale quand le texte
laisse malgré tout entrer des repères sociaux : réputation de l'œuvre,
autorité d'un critique ou d'un prix, posture anti-hype, ou identification
de l'œuvre. Il signale aussi une note en contradiction avec le ton du texte.

Ce sont des indices lexicaux, pas un diagnostic : chaque signal renvoie les
expressions qui l'ont déclenché.
"""

from dataclasses import dataclass

from .text import tokeniser


@dataclass(frozen=True)
class Signal:
    code: str
    libelle: str
    explication: str
    indices: tuple[str, ...]

    def as_dict(self) -> dict:
        return {
            "code": self.code,
            "libelle": self.libelle,
            "explication": self.explication,
            "indices": list(self.indices),
        }


CATEGORIES: dict[str, dict] = {
    "reputation": {
        "libelle": "Appel à la réputation",
        "explication": "L'avis s'appuie sur la notoriété de l'œuvre plus que sur ton ressenti.",
        "expressions": [
            "tout le monde", "culte", "incontournable", "chef d oeuvre",
            "un classique", "grand classique", "mythique", "legendaire",
            "celebre", "a voir absolument", "on dit", "il parait", "reconnu",
            "unanimement", "monument",
        ],
    },
    "autorite": {
        "libelle": "Argument d'autorité",
        "explication": "L'avis invoque l'opinion d'experts ou une récompense.",
        "expressions": [
            "les critiques", "la critique", "les experts", "les specialistes",
            "oscar", "oscars", "palme", "cesar", "nobel", "goncourt", "prime",
            "recompense",
        ],
    },
    "anti_hype": {
        "libelle": "Posture anti-hype",
        "explication": "L'avis réagit à l'engouement des autres plutôt qu'à l'œuvre.",
        "expressions": [
            "surcote", "surcotee", "surestime", "surestimee", "overrated",
            "hype", "engouement", "pour faire genre", "snob", "branche",
            "je ne comprends pas pourquoi",
        ],
    },
    "identification": {
        "libelle": "Œuvre identifiée",
        "explication": "Tu sembles avoir reconnu l'œuvre : sa réputation peut colorer ton avis.",
        "expressions": [
            "je reconnais", "on reconnait", "ca doit etre", "c est surement",
            "c est forcement", "je pense que c est", "ca ressemble a du",
            "deja lu", "deja vu", "deja entendu",
        ],
    },
}

_COMPILE = {
    code: [tuple(tokeniser(e)) for e in cat["expressions"]]
    for code, cat in CATEGORIES.items()
}


def _contient(tokens: list[str], expression: tuple[str, ...]) -> bool:
    n = len(expression)
    return any(tuple(tokens[i : i + n]) == expression for i in range(len(tokens) - n + 1))


def detecter_signaux(texte: str, note: int | None = None, score_sentiment: float | None = None) -> list[Signal]:
    """Renvoie les signaux repérés, dans l'ordre des catégories.

    `note` (1 à 10) et `score_sentiment` (-1 à 1) permettent en plus de
    repérer une note en contradiction avec le ton du texte.
    """
    tokens = tokeniser(texte)
    signaux: list[Signal] = []
    for code, expressions in _COMPILE.items():
        trouves = tuple(" ".join(e) for e in expressions if _contient(tokens, e))
        if trouves:
            cat = CATEGORIES[code]
            signaux.append(Signal(code, cat["libelle"], cat["explication"], trouves))

    if note is not None and score_sentiment is not None:
        if (note >= 8 and score_sentiment <= -0.3) or (note <= 3 and score_sentiment >= 0.3):
            signaux.append(
                Signal(
                    "incoherence",
                    "Note et texte divergent",
                    "Ta note ne va pas dans le même sens que le ton de ton texte.",
                    (f"note {note}/10", f"ton {score_sentiment:+.2f}"),
                )
            )
    return signaux
