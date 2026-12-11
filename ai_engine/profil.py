"""Profil de critique : comment tes notes à l'aveugle se situent face aux autres.

Règles explicites (pas d'apprentissage) calculées sur l'écart entre ta note
et la moyenne des autres avis de la même œuvre, connue seulement après coup.
"""

from collections import Counter
from dataclasses import dataclass
from statistics import mean

MIN_AVIS = 3

PROFILS = {
    "en_construction": "Note encore quelques œuvres pour voir ton profil se dessiner.",
    "exigeant": "Tu notes nettement plus sévèrement que les autres.",
    "enthousiaste": "Tu notes nettement plus généreusement que les autres.",
    "singulier": "Tes notes s'écartent souvent de la moyenne, dans un sens comme dans l'autre.",
    "aligne": "À l'aveugle, ton ressenti rejoint celui des autres.",
    "nuance": "Tu t'écartes parfois de la moyenne, sans tendance marquée.",
}


@dataclass(frozen=True)
class AvisProfil:
    note: int
    moyenne_autres: float | None
    signaux: tuple[str, ...] = ()


def calculer_profil(avis: list[AvisProfil]) -> dict:
    comparables = [a for a in avis if a.moyenne_autres is not None]
    signaux = Counter(code for a in avis for code in a.signaux)
    resultat = {
        "nb_avis": len(avis),
        "nb_comparables": len(comparables),
        "note_moyenne": round(mean(a.note for a in avis), 2) if avis else None,
        "ecart_moyen": None,
        "ecart_absolu_moyen": None,
        "signaux_frequents": [{"code": c, "nb": n} for c, n in signaux.most_common(3)],
    }
    if len(comparables) < MIN_AVIS:
        code = "en_construction"
    else:
        ecarts = [a.note - a.moyenne_autres for a in comparables]
        ecart_moyen = mean(ecarts)
        ecart_absolu = mean(abs(e) for e in ecarts)
        resultat["ecart_moyen"] = round(ecart_moyen, 2)
        resultat["ecart_absolu_moyen"] = round(ecart_absolu, 2)
        if ecart_moyen <= -1.5:
            code = "exigeant"
        elif ecart_moyen >= 1.5:
            code = "enthousiaste"
        elif ecart_absolu >= 2.5:
            code = "singulier"
        elif ecart_absolu <= 1.0:
            code = "aligne"
        else:
            code = "nuance"
    resultat["profil"] = code
    resultat["description"] = PROFILS[code]
    return resultat
