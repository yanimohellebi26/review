"""Choix de la prochaine œuvre à découvrir à l'aveugle.

Règle : jamais une œuvre déjà notée, et en priorité un type d'œuvre (film,
livre, musique…) que tu as peu noté, pour varier les points de vue.
"""

import random
from collections import Counter
from collections.abc import Iterable


def choisir_oeuvre(
    oeuvres: Iterable[tuple[str, str]],
    deja_notees: set[str],
    rng: random.Random | None = None,
) -> str | None:
    """`oeuvres` : paires (id, type). Renvoie l'id choisi, ou None si tout est noté."""
    oeuvres = list(oeuvres)
    types = {oid: t for oid, t in oeuvres}
    restantes = [(oid, t) for oid, t in oeuvres if oid not in deja_notees]
    if not restantes:
        return None
    vus = Counter(types[oid] for oid in deja_notees if oid in types)
    minimum = min(vus[t] for _, t in restantes)
    candidates = sorted(oid for oid, t in restantes if vus[t] == minimum)
    return (rng or random).choice(candidates)
