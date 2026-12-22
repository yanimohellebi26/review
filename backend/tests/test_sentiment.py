from math import tanh

import pytest

from ai_engine import analyser_sentiment


@pytest.mark.parametrize(
    ("texte", "label"),
    [
        ("Un film magnifique, vraiment bouleversant.", "positif"),
        ("Ennuyeux, plat et prétentieux.", "négatif"),
        ("Une pièce pour piano, d'environ trois minutes.", "neutre"),
        ("Visuellement superbe, mais le scénario est un peu creux.", "mitigé"),
    ],
)
def test_libelle(texte, label):
    assert analyser_sentiment(texte).label == label


@pytest.mark.parametrize(
    ("texte", "label"),
    [
        ("Pas une seconde d'ennui.", "positif"),
        ("Sans aucun défaut, magnifique.", "positif"),
        ("Trop long, trop lent, je me suis endormi.", "négatif"),
        ("Rien à redire, c'est parfait.", "positif"),
        ("Un poème sur la mer et les oiseaux.", "neutre"),
        ("Beau mais un peu trop solennel à mon goût.", "mitigé"),
    ],
)
def test_erreurs_de_l_ancien_lexique_et_libelles_gardes(texte, label):
    assert analyser_sentiment(texte).label == label


def test_termes_expliquent_le_score():
    s = analyser_sentiment("Pas beau, mais très émouvant. Aucun intérêt pour le décor.")
    assert tanh(sum(p for _, p in s.termes) / 2) == pytest.approx(s.score)
    termes = {t["terme"]: t["poids"] for t in s.as_dict()["termes"]}
    assert termes["pas beau"] < 0 < termes["émouvant"]
    assert termes["aucun intérêt"] < 0


def test_termes_affiches_limites_aux_plus_lourds():
    long = "Magnifique, sublime, superbe, excellent, génial, parfait, émouvant, touchant, drôle, intense, décor."
    affiches = analyser_sentiment(long).as_dict()["termes"]
    assert len(affiches) == 8
    assert "décor" not in [t["terme"] for t in affiches]


def test_texte_sans_mot_connu():
    s = analyser_sentiment("Zzz xqw, 1234 !")
    assert (s.score, s.label, s.termes) == (0.0, "neutre", [])


def test_score_borne_et_termes_explicatifs():
    s = analyser_sentiment("Sublime, sublime, sublime, magnifique et bouleversant !")
    assert 0 < s.score <= 1
    assert [t for t, _ in s.termes] == ["sublime", "sublime", "sublime", "magnifique", "bouleversant"]


def test_negation_inverse_le_sens():
    assert analyser_sentiment("C'est beau.").score > 0
    assert analyser_sentiment("Ce n'est pas beau.").score < 0
    assert analyser_sentiment("Ce n'est pas du tout beau.").score < 0


def test_negation_postposee_a_l_oral():
    s = analyser_sentiment("J'aime pas, c'est ennuyeux.")
    assert s.label == "négatif"
    # « pas » est consommé par « aime » : « ennuyeux » reste négatif.
    assert dict(s.termes)["ennuyeux"] < 0


def test_expressions_figees():
    assert analyser_sentiment("Pas mal du tout.").score > 0
    assert analyser_sentiment("Franchement pas terrible.").score < 0
    assert analyser_sentiment("Aucun intérêt.").score < 0


def test_intensifieur_et_attenuateur():
    base = analyser_sentiment("C'est beau.").score
    assert analyser_sentiment("C'est très beau.").score > base
    assert analyser_sentiment("C'est assez beau.").score < base


def test_ce_qui_suit_mais_pese_plus():
    assert analyser_sentiment("Beau, mais ennuyeux.").score < 0
    assert analyser_sentiment("Ennuyeux, mais beau.").score > 0


def test_insensible_aux_accents_et_a_la_casse():
    assert analyser_sentiment("DÉCEVANT").score == analyser_sentiment("decevant").score
