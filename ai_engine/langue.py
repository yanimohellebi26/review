"""Français ou anglais ? Le moteur ne lit que le français : ailleurs, il doit se taire.

On compte les mots-outils propres à chaque langue. À égalité (« Sublime ! »), on suit
la langue de l'interface, qui est le meilleur indice restant.
"""

from .text import normaliser, reperer_mots

# Mots normalisés ; ceux qui existent dans les deux langues (« on », « me », « or »…) sont absents.
MOTS_FRANCAIS = set(
    "le la les l un une des du de d je j ne n pas et est c ce cet cette ces qui que qu il elle "
    "ils elles nous vous mais dans avec pour sans tres trop peu assez mon ma mes sa ses au aux "
    "en y ca plus tout toute bien rien jamais comme".split()
)
MOTS_ANGLAIS = set(
    "the and is are was were of to in it its this that these i my you your we they he she but "
    "with for from not very too so really just at by be have has had t no all more "
    "quite rather like what".split()
)


def detecter_langue(texte: str, defaut: str = "fr") -> str:
    """« fr » ou « en » ; `defaut` départage quand aucun indice ne l'emporte."""
    origine, mots = reperer_mots(texte)
    francais = anglais = 0
    for mot in mots:
        brut = origine[mot.debut : mot.fin].lower()
        if normaliser(brut) != brut or mot.norme in MOTS_FRANCAIS:
            francais += 1
        elif mot.norme in MOTS_ANGLAIS:
            anglais += 1
    if francais == anglais:
        return defaut
    return "fr" if francais > anglais else "en"
