"""Choix de la prochaine œuvre à découvrir à l'aveugle.

Règle : jamais une œuvre déjà notée, et en priorité un type d'œuvre (film,
livre, musique…) que tu as peu noté, pour varier les points de vue. La toute
première est un tableau s'il y en a un : il se regarde d'emblée, sans lecture.
Une œuvre déjà montrée, même sans avoir été notée, ne revient qu'une fois les autres
montrées : recharger la page parcourt ainsi tout le catalogue.
"""

import random
from collections import Counter
from collections.abc import Iterable, Sequence


PREMIER_TYPE = "tableau"


def choisir_oeuvre(
    oeuvres: Iterable[tuple[str, str]],
    deja_notees: set[str],
    rng: random.Random | None = None,
    deja_vues: Sequence[str] = (),
) -> str | None:
    """`oeuvres` : paires (id, type) ; `deja_vues` : de la plus ancienne à la dernière. Renvoie l'id choisi, ou None si tout est noté."""
    oeuvres = list(oeuvres)
    types = {oid: t for oid, t in oeuvres}
    restantes = [(oid, t) for oid, t in oeuvres if oid not in deja_notees]
    if not restantes:
        return None
    fraiches = [(oid, t) for oid, t in restantes if oid not in deja_vues]
    # Tour complet : tout peut revenir, sauf l'œuvre que l'on vient de quitter.
    restantes = fraiches or [(oid, t) for oid, t in restantes if oid != deja_vues[-1]] or restantes
    vus = Counter(types[oid] for oid in deja_notees.union(deja_vues) if oid in types)
    if not vus and PREMIER_TYPE in types.values():
        restantes = [(oid, t) for oid, t in restantes if t == PREMIER_TYPE]
    minimum = min(vus[t] for _, t in restantes)
    candidates = sorted(oid for oid, t in restantes if vus[t] == minimum)
    return (rng or random).choice(candidates)
