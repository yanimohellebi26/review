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
