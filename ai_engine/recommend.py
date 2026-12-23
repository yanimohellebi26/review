"""Choix de la prochaine œuvre à découvrir à l'aveugle.

Règle : jamais une œuvre déjà notée, et en priorité un type d'œuvre (film,
livre, musique…) que tu as peu noté, pour varier les points de vue. La toute
première est un tableau s'il y en a un : il se regarde d'emblée, sans lecture.
"""

import random
from collections import Counter
from collections.abc import Iterable


PREMIER_TYPE = "tableau"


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
    if not vus and PREMIER_TYPE in types.values():
        restantes = [(oid, t) for oid, t in restantes if t == PREMIER_TYPE]
    minimum = min(vus[t] for _, t in restantes)
    candidates = sorted(oid for oid, t in restantes if vus[t] == minimum)
    return (rng or random).choice(candidates)
