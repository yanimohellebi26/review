import pytest

from ai_engine import detecter_signaux


def codes(texte, **kw):
    return [s.code for s in detecter_signaux(texte, **kw)]


@pytest.mark.parametrize(
    ("texte", "code"),
    [
        ("Un film culte que tout le monde a vu.", "reputation"),
        ("Les critiques l'ont adoré, il a eu la Palme.", "autorite"),
        ("Franchement surcoté, je ne vois pas la hype.", "anti_hype"),
        ("C'est sûrement du Debussy, je reconnais le style.", "identification"),
    ],
)
def test_signal_repere(texte, code):
    assert code in codes(texte)


def test_texte_sans_repere_social():
    assert codes("Une mélodie douce qui m'a apaisé.") == []


def test_indices_renvoyes():
    (signal,) = detecter_signaux("Un grand classique.")
    assert signal.code == "reputation"
    assert "grand classique" in signal.indices


def test_incoherence_note_texte():
    assert "incoherence" in codes("Ennuyeux.", note=9, score_sentiment=-0.6)
    assert "incoherence" in codes("Superbe.", note=2, score_sentiment=0.7)
    assert "incoherence" not in codes("Superbe.", note=9, score_sentiment=0.7)
    # Sans note ni score, pas de comparaison possible.
    assert "incoherence" not in codes("Ennuyeux.")
