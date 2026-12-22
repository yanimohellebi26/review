"""Repérage de signaux d'influence sociale dans le texte d'un avis.

RAWVIEW fait noter une œuvre à l'aveugle ; ce module signale quand le texte
laisse malgré tout entrer des repères sociaux : réputation de l'œuvre,
autorité d'un critique ou d'un prix, posture anti-hype, ou identification
de l'œuvre. Il signale aussi une note en contradiction avec le ton du texte.

Ce sont des indices lexicaux, pas un diagnostic : chaque signal renvoie les
extraits qui l'ont déclenché. Un mot isolé trompe souvent (« en prime »,
« du déjà vu », « la critique sociale ») : chaque règle est donc un motif qui
exige un contexte. Les motifs portent sur les mots normalisés (minuscules,
sans accents), séparés par une espace, ou par « | » en fin de phrase. Leur précision est
mesurée dans `evaluation/` ; le README donne les chiffres et leurs limites.
"""

import re
from dataclasses import dataclass

from .text import reperer_mots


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


@dataclass(frozen=True)
class Regle:
    """Un motif sur les mots normalisés, et au besoin un second sur le texte d'origine.

    Le second sert quand l'accent ou la majuscule lève l'ambiguïté : « primé »
    est une récompense, « en prime » non.
    """

    motif: re.Pattern
    origine: re.Pattern | None = None


def _regle(motif: str, origine: str | None = None) -> Regle:
    return Regle(re.compile(rf"\b(?:{motif})\b"), re.compile(origine) if origine else None)


# Ce que l'on note : « un film culte », « ce tableau est célèbre »…
_OEUVRE = (
    r"(?:film|livre|roman|poeme|recueil|texte|tableau|toile|peinture|oeuvre|morceau|musique|"
    r"symphonie|piece|chanson|serie|saga|comedie|western|thriller|polar|classique)s?"
)
_ETRE = r"(?:est|etait|reste|restera|demeure|devenue?|deviendra)(?: (?:deja|si|tres|aussi|tellement|bien))?"
# « le remake du film culte de… » parle d'une autre œuvre que celle qu'on note.
_PAS_UNE_AUTRE = r"(?<!\bdu )(?<!\bau )(?<!\bde la )(?<!\bd autres )(?<!\bni un )"
_SUCCES = r"(?:engouement|enthousiasme|succes|unanimite|eloges|hype|battage|buzz)"

CATEGORIES: dict[str, dict] = {
    "reputation": {
        "libelle": "Appel à la réputation",
        "explication": "L'avis s'appuie sur la notoriété de l'œuvre plus que sur ton ressenti.",
        "regles": [
            _regle(rf"{_PAS_UNE_AUTRE}{_OEUVRE} (?:\w+ )?(?:cultes?|mythiques?|legendaires?|celebres?)"),
            _regle(rf"{_ETRE} (?:culte|mythique|legendaire|celebre)"),
            _regle(r"(?<!\bd )un (?:pur |vrai |veritable |grand |immense )?classique"),
            _regle(r"(?:un des|partie des|parmi les|rang des) (?:plus )?grands classiques"),
            _regle(r"un (?:\w+ )?incontournable"),
            _regle(r"monument (?:du|de la|de l) (?:cinema|litterature|musique|peinture|poesie|art|7eme art)"),
            _regle(
                r"tout le monde (?:(?:l|le|la|en|a|ait|avait|deja) ){0,3}"
                r"(?:adore|adorait|aime|connait|vue?|lue?|encense|vante|recommande)"
            ),
            _regle(r"tout le monde (?:en parle|en parlait|parle d[eu])"),
            _regle(r"(?:mondialement|unanimement|universellement) (?:reconnue?|connue?|celebre|salue?e?|admiree?)"),
            _regle(r"consideree? comme (?:un|une|le|la|l un|l une) (?:des )?(?:chefs?|classiques?|meilleure?s?|plus)"),
            _regle(r"(?<!\bl )on dit que c est|il parait que c est"),
            _regle(r"(?:de|sa|la|une?|bonne|mauvaise) reputation (?:du film|du livre|de ce|de cette|de l oeuvre)"),
        ],
    },
    "autorite": {
        "libelle": "Argument d'autorité",
        "explication": "L'avis invoque des critiques, des experts ou une récompense.",
        "regles": [
            _regle(
                r"les critiques(?! (?:sociales?|politiques?|envers|contre|sur|de la societe|des ours|que je|"
                r"adressees|faites))"
            ),
            _regle(r"(?:bonnes|mauvaises|excellentes) critiques"),
            _regle(
                r"la critique (?:(?:l|n|en) )?(?:a (?:ete|encense|adore|aime|deteste|salue|boude|encore)|"
                r"presse|professionnelle|francaise|internationale|unanime|encense|adore|s emballe|s extasie)"
            ),
            _regle(r"(?:par|aupres de|engouement de|chouchou de|eloges de) la critique(?! (?:de|du|des|d|sociale))"),
            _regle(r"la critique et le public|le public et la critique"),
            _regle(r"(?:selon|d apres|pour) les (?:experts|specialistes)|les (?:experts|specialistes) (?:disent|s accordent)"),
            _regle(r"(?:l|un|son|aux) oscars?|(?:des|aux|les|\d+|deux|trois|quatre|cinq|d) (?:oscars|cesars)(?! (?:de l|du ridicule|du pire))"),
            _regle(r"cesars? (?:du|de la|des) (?:meilleure?s?|film|scenario|public)|(?:un|son|le) cesar (?:pour|merite)"),
            _regle(r"palme d or(?! (?:de|du|des|a|pour))"),
            _regle(r"(?:eue?|recue?|obtenue?|gagnee?|remportee?|decrochee?|meritee?) (?:\w+ )?(?:la|une|sa) palme"),
            _regle(r"prix nobel|goncourt|golden globes?|lion d or|ours d or"),
            _regle(r"primee?s?", r"(?i:prim(?:é|és|ée|ées))$"),
            _regle(r"primee?s? (?:a|au|aux|par) (?:festival|cannes|venise|berlin|oscars?|cesars?|sundance|deauville)"),
            _regle(r"recompensee?s? (?:par|a|au|aux|de|d un|d une)|(?:une|des|ses|les|aux|de) recompenses?"),
        ],
    },
    "anti_hype": {
        "libelle": "Posture anti-hype",
        "explication": "L'avis réagit à l'engouement des autres plutôt qu'à l'œuvre.",
        "regles": [
            _regle(r"sur(?:cot|estim|evalu)ee?s?|survendue?s?|overrated"),
            _regle(r"surnotee?s?", r"(?i:surnot(?:é|és|ée|ées))$"),
            _regle(
                rf"(?:comprends?|explique|partage|vois|saisis) (?:\w+ )?pas (?:du tout )?(?:\w+ )?"
                rf"(?:l|cet|cette|le|la|ce|un tel|tant d|autant d|ces|les) {_SUCCES}"
            ),
            _regle(r"(?:tant|autant) (?:d|de) (?:engouement|eloges|hype|battage|buzz)"),
            _regle(r"malgre (?:l|le|la|tout le|tout l|les) (?:engouement|eloges|hype|battage|buzz)"),
            _regle(r"battage(?: mediatique)?"),
            _regle(r"(?:la|cette) hype (?:autour|engendree|qui|est|etait)|pas la hype"),
            _regle(r"(?:on|certains|beaucoup|tous|presse|critiques?|gens|monde|qui) (?:\w+ )?cri(?:e|ent|ait|aient) au (?:genie|chef d oeuvre)"),
            _regle(
                r"comprends? (?:\w+ )?pas (?:pourquoi|comment|qu on|que l on) (?:\w+ ){0,4}"
                r"(?:aiment?|aimer|adorent?|adorer|encensent?|encenser)"
            ),
        ],
    },
    "identification": {
        "libelle": "Œuvre identifiée",
        "explication": "Tu sembles avoir reconnu l'œuvre : sa réputation peut colorer ton avis.",
        "regles": [
            _regle(
                r"(?:on|je|j ai) (?:reconnais|reconnait|reconnu)(?: (?!que\b|qu\b|a\b)\w+)? "
                r"(?:l|le|la|ce|cet|cette|son|sa) (?:oeuvre|film|livre|roman|poeme|tableau|morceau|musique|"
                r"auteure?|peintre|compositeur|realisateur|style|patte|touche|griffe|univers|influence)"
            ),
            _regle(
                r"(?:c est|ca doit etre|c est peut etre|on dirait|ca ressemble a) "
                r"(?:(?:surement|forcement|certainement|probablement|sans doute|evidemment) )?"
                r"(?:du|un) (?!francais|americain|anglais|italien|nanar|navet|dieu)\w+",
                r"[\s'’][A-ZÀ-Þ][a-zà-ÿ]+$",
            ),
            _regle(
                r"je l (?:ai|avais) deja (?:vue?|lue?|entendue?|ecoutee?)"
            ),
            _regle(
                r"(?:deja|re)\s?(?:vu|lu|entendu|ecoute) (?:ce|cet|cette) "
                r"(?:oeuvre|film|livre|roman|poeme|tableau|morceau|musique|piece)"
            ),
        ],
    },
}


# Ton assez marqué pour contredire une note très haute ou très basse.
SEUIL_TON = 0.5

_FIN_DE_PHRASE = re.compile(r"[.!?;:\n…]")


class _Texte:
    """Un avis découpé une fois, sur lequel on essaie toutes les règles."""

    def __init__(self, texte: str) -> None:
        self.origine, mots = reperer_mots(texte)
        # `debuts` et `fins` ramènent une position dans `normes` au texte d'origine.
        self.debuts: dict[int, int] = {}
        self.fins: dict[int, int] = {}
        morceaux: list[str] = []
        curseur = precedent = 0
        for i, mot in enumerate(mots):
            if i:
                # Un motif ne doit pas enjamber deux phrases.
                rupture = _FIN_DE_PHRASE.search(self.origine, precedent, mot.debut)
                separateur = " | " if rupture else " "
                morceaux.append(separateur)
                curseur += len(separateur)
            self.debuts[curseur] = mot.debut
            morceaux.append(mot.norme)
            curseur += len(mot.norme)
            self.fins[curseur] = precedent = mot.fin
        self.normes = "".join(morceaux)

    def indices(self, regles: list[Regle]) -> tuple[str, ...]:
        """Extraits d'origine reconnus par au moins une règle, sans doublon."""
        trouves: set[tuple[int, int]] = set()
        for regle in regles:
            for m in regle.motif.finditer(self.normes):
                debut, fin = self.debuts[m.start()], self.fins[m.end()]
                if regle.origine is None or regle.origine.search(self.origine[debut:fin]):
                    trouves.add((debut, fin))
        # Une expression contenue dans une autre n'apporte rien de plus.
        retenus = [
            (d, f) for d, f in sorted(trouves)
            if not any((a, b) != (d, f) and a <= d and f <= b for a, b in trouves)
        ]
        return tuple(dict.fromkeys(self.origine[d:f] for d, f in retenus))


def detecter_signaux(texte: str, note: int | None = None, score_sentiment: float | None = None) -> list[Signal]:
    """Renvoie les signaux repérés, dans l'ordre des catégories.

    `note` (1 à 10) et `score_sentiment` (-1 à 1) permettent en plus de
    repérer une note en contradiction avec le ton du texte.
    """
    decoupe = _Texte(texte)
    signaux: list[Signal] = []
    for code, cat in CATEGORIES.items():
        trouves = decoupe.indices(cat["regles"])
        if trouves:
            signaux.append(Signal(code, cat["libelle"], cat["explication"], trouves))

    if note is not None and score_sentiment is not None:
        if (note >= 8 and score_sentiment <= -SEUIL_TON) or (note <= 3 and score_sentiment >= SEUIL_TON):
            signaux.append(
                Signal(
                    "incoherence",
                    "Note et texte divergent",
                    "Ta note ne va pas dans le même sens que le ton de ton texte.",
                    (f"note {note}/10", f"ton {score_sentiment:+.2f}"),
                )
            )
    return signaux
