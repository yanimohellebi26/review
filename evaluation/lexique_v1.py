"""Ancien moteur de ton (lexique écrit à la main), gardé comme point de comparaison.

Remplacé dans l'application par `ai_engine/sentiment.py` ; utilisé par `evaluation/ton.py`.

Méthode volontairement simple et explicable (pas de modèle à télécharger) :
- un lexique de mots et d'expressions polarisés, avec un poids de 1 à 3 ;
- la négation (« pas », « jamais », « aucun »…) inverse et atténue les
  trois mots suivants ;
- les intensifieurs (« très », « vraiment ») amplifient, les atténuateurs
  (« assez », « un peu ») réduisent ;
- après « mais », la suite du texte compte davantage que ce qui précède.

Le score final est ramené dans [-1, 1] ; les termes retenus sont renvoyés
pour que l'utilisateur voie d'où vient le verdict.
"""

from dataclasses import dataclass, field
from math import sqrt

from ai_engine.text import tokeniser

POSITIFS: dict[str, float] = {
    # sensations fortes
    "magnifique": 3, "sublime": 3, "superbe": 3, "splendide": 3, "grandiose": 3,
    "bouleversant": 3, "bouleversante": 3, "inoubliable": 3, "merveilleux": 3,
    "merveilleuse": 3, "genial": 3, "geniale": 3, "excellent": 3, "excellente": 3,
    "chef d oeuvre": 3, "coup de coeur": 3, "adore": 3, "adoree": 3,
    # appréciation
    "beau": 2, "belle": 2, "beaux": 2, "belles": 2, "beaute": 2,
    "emouvant": 2, "emouvante": 2, "touchant": 2, "touchante": 2,
    "poignant": 2, "poignante": 2, "fascinant": 2, "fascinante": 2,
    "captivant": 2, "captivante": 2, "passionnant": 2, "passionnante": 2,
    "brillant": 2, "brillante": 2, "remarquable": 2, "reussi": 2, "reussie": 2,
    "puissant": 2, "puissante": 2, "lumineux": 2, "lumineuse": 2,
    "envoutant": 2.5, "envoutante": 2.5, "harmonieux": 2, "harmonieuse": 2,
    "maitrise": 2, "maitrisee": 2, "aime": 2, "plu": 2, "plaisir": 2,
    "recommande": 2, "reussite": 2,
    # nuances positives
    "interessant": 1.5, "interessante": 1.5, "poetique": 1.5, "intense": 1.5,
    "elegant": 1.5, "elegante": 1.5, "delicat": 1.5, "delicate": 1.5,
    "subtil": 1.5, "subtile": 1.5, "apaisant": 1.5, "apaisante": 1.5,
    "drole": 1.5, "emotion": 1.5, "emotions": 1.5, "original": 1, "originale": 1,
    "bien": 1, "bon": 1, "bonne": 1, "vivant": 1, "vivante": 1, "juste": 1,
    "pas mal": 1,
}

NEGATIFS: dict[str, float] = {
    "ennuyeux": 3, "ennuyeuse": 3, "mauvais": 3, "mauvaise": 3, "nul": 3,
    "nulle": 3, "mediocre": 3, "horrible": 3, "affreux": 3, "affreuse": 3,
    "insupportable": 3, "deteste": 3, "perte de temps": 3, "aucun interet": 3,
    "ennui": 2.5, "ennuye": 2.5, "ennuyee": 2.5, "decevant": 2.5,
    "decevante": 2.5, "decu": 2.5, "decue": 2.5, "deception": 2.5,
    "pretentieux": 2.5, "pretentieuse": 2.5, "ridicule": 2.5, "penible": 2.5,
    "sans interet": 2.5,
    "plat": 2, "plate": 2, "fade": 2, "rate": 2, "ratee": 2, "pompeux": 2,
    "pompeuse": 2, "incomprehensible": 2, "agacant": 2, "agacante": 2,
    "vide": 2, "creux": 2, "creuse": 2, "inutile": 2,
    "lourd": 1.5, "lourde": 1.5, "confus": 1.5, "confuse": 1.5,
    "longueurs": 1.5, "cliche": 1.5, "cliches": 1.5, "faible": 1.5,
    "pas terrible": 1.5, "kitsch": 1,
}

NEGATEURS = {"pas", "jamais", "aucun", "aucune", "rien", "ni", "sans", "guere"}
INTENSIFIEURS = {
    "tres", "vraiment", "tellement", "extremement", "profondement",
    "absolument", "totalement", "si", "super", "trop", "hyper", "incroyablement",
}
ATTENUATEURS = {"assez", "plutot", "moyennement", "relativement"}

FENETRE_NEGATION = 3
FACTEUR_NEGATION = -0.75
FACTEUR_INTENSITE = 1.5
FACTEUR_ATTENUATION = 0.6
# Normalisation à la VADER : s / sqrt(s² + alpha)
ALPHA = 15.0


def _compiler(lexique: dict[str, float], signe: int) -> dict[tuple[str, ...], float]:
    return {tuple(tokeniser(expr)): signe * poids for expr, poids in lexique.items()}


_LEXIQUE: dict[tuple[str, ...], float] = {**_compiler(POSITIFS, 1), **_compiler(NEGATIFS, -1)}
_LONGUEUR_MAX = max(len(cle) for cle in _LEXIQUE)
_VERBES = {("aime",), ("adore",), ("recommande",), ("deteste",), ("plu",)}


@dataclass
class Sentiment:
    score: float
    label: str
    termes: list[tuple[str, float]] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "score": round(self.score, 3),
            "label": self.label,
            "termes": [{"terme": t, "poids": round(p, 2)} for t, p in self.termes],
        }


def _correspondance(tokens: list[str], i: int) -> tuple[tuple[str, ...], float] | None:
    for longueur in range(min(_LONGUEUR_MAX, len(tokens) - i), 0, -1):
        cle = tuple(tokens[i : i + longueur])
        if cle in _LEXIQUE:
            return cle, _LEXIQUE[cle]
    return None


def analyser_sentiment(texte: str) -> Sentiment:
    tokens = tokeniser(texte)
    # Position du dernier « mais » : ce qui suit pèse plus lourd.
    pivot = max((i for i, t in enumerate(tokens) if t == "mais"), default=-1)

    termes: list[tuple[str, float]] = []
    negation = 0
    i = 0
    while i < len(tokens):
        trouve = _correspondance(tokens, i)
        if trouve is None:
            tok = tokens[i]
            precedent = tokens[i - 1] if i > 0 else ""
            if tok == "peu" and precedent != "un":
                negation = FENETRE_NEGATION + 1  # « peu intéressant » ≈ négation
            elif tok in NEGATEURS:
                negation = FENETRE_NEGATION + 1
            negation = max(negation - 1, 0)
            i += 1
            continue

        cle, poids = trouve
        precedent = tokens[i - 1] if i > 0 else ""
        if precedent in INTENSIFIEURS:
            poids *= FACTEUR_INTENSITE
        elif precedent in ATTENUATEURS or (precedent == "peu" and i > 1 and tokens[i - 2] == "un"):
            poids *= FACTEUR_ATTENUATION
        suivant = tokens[i + len(cle)] if i + len(cle) < len(tokens) else ""
        # « j'ai pas aimé » est couvert par la fenêtre ; « j'aime pas » (oral)
        # place la négation après le verbe.
        post_negation = cle in _VERBES and suivant in {"pas", "jamais", "guere"}
        if negation > 0 or post_negation:
            poids *= FACTEUR_NEGATION
            negation = 0
        if pivot >= 0:
            poids *= 1.5 if i > pivot else 0.5
        termes.append((" ".join(cle), poids))
        # La négation postposée est consommée : elle ne doit pas porter plus loin.
        i += len(cle) + (1 if post_negation else 0)

    brut = sum(p for _, p in termes)
    score = brut / sqrt(brut * brut + ALPHA) if termes else 0.0
    positif = sum(p for _, p in termes if p > 0)
    negatif = -sum(p for _, p in termes if p < 0)

    if not termes:
        label = "neutre"
    elif positif >= 1 and negatif >= 1 and abs(score) < 0.3:
        label = "mitigé"
    elif score >= 0.2:
        label = "positif"
    elif score <= -0.2:
        label = "négatif"
    else:
        label = "neutre"
    return Sentiment(score=score, label=label, termes=termes)
