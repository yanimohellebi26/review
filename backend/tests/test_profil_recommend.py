import random

import pytest

from ai_engine import AvisProfil, calculer_profil, choisir_oeuvre


def profil(*paires):
    return calculer_profil([AvisProfil(note=n, moyenne_autres=m) for n, m in paires])


def test_profil_en_construction_sous_trois_avis_comparables():
    p = profil((3, 8), (2, 7), (5, None))
    assert p["profil"] == "en_construction"
    assert p["nb_avis"] == 3 and p["nb_comparables"] == 2
    assert p["ecart_moyen"] is None


@pytest.mark.parametrize(
    ("paires", "attendu"),
    [
        ([(3, 8), (4, 7), (5, 8)], "exigeant"),
        ([(9, 6), (10, 7), (8, 5)], "enthousiaste"),
        ([(10, 6), (2, 6), (9, 6), (3, 6)], "singulier"),
        ([(7, 7.3), (8, 8), (6, 6.5)], "aligne"),
        ([(9, 6.5), (5, 6.5), (7, 7)], "nuance"),
    ],
)
def test_profil(paires, attendu):
    assert profil(*paires)["profil"] == attendu


def test_signaux_frequents():
    p = calculer_profil(
        [AvisProfil(7, 6, ("reputation",)), AvisProfil(8, 6, ("reputation", "autorite"))]
    )
    assert p["signaux_frequents"][0] == {"code": "reputation", "nb": 2}


OEUVRES = [("a", "film"), ("b", "film"), ("c", "livre"), ("d", "musique")]


def test_jamais_une_oeuvre_deja_notee():
    rng = random.Random(0)
    for _ in range(50):
        assert choisir_oeuvre(OEUVRES, {"a", "c"}, rng) in {"b", "d"}


def test_privilegie_le_type_le_moins_note():
    # Un film et un livre déjà notés : la musique passe avant le second film.
    assert choisir_oeuvre(OEUVRES, {"a", "c"}, random.Random(1)) == "d"


def test_commence_par_un_tableau():
    oeuvres = [*OEUVRES, ("e", "tableau")]
    assert {choisir_oeuvre(oeuvres, set(), random.Random(i)) for i in range(20)} == {"e"}
    assert choisir_oeuvre(oeuvres, {"e"}, random.Random(0)) != "e"


def test_une_oeuvre_vue_ne_revient_qu_apres_les_autres():
    oeuvres = [*OEUVRES, ("e", "tableau"), ("f", "tableau")]
    for graine in range(20):
        rng, vues = random.Random(graine), []
        for _ in oeuvres:
            vues.append(choisir_oeuvre(oeuvres, set(), rng, vues))
        assert sorted(vues) == ["a", "b", "c", "d", "e", "f"]
        assert choisir_oeuvre(oeuvres, set(), rng, vues) != vues[-1]


def test_la_derniere_oeuvre_a_noter_revient_meme_deja_vue():
    assert choisir_oeuvre([("a", "film")], set(), deja_vues=["a"]) == "a"


def test_rien_a_proposer_quand_tout_est_note():
    assert choisir_oeuvre(OEUVRES, {"a", "b", "c", "d"}) is None
