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


@pytest.mark.parametrize(
    ("texte", "code"),
    [
        ("Primé trois fois à Cannes, ça se comprend.", "autorite"),
        ("Un film qui a eu l'Oscar.", "autorite"),
        ("La critique l'a encensé, moi non.", "autorite"),
        ("Je ne comprends pas cet engouement.", "anti_hype"),
        ("Je l'ai déjà lu au lycée.", "identification"),
        ("On dirait du Satie.", "identification"),
        ("Un tableau très célèbre, il me semble.", "reputation"),
    ],
)
def test_signal_en_contexte(texte, code):
    assert codes(texte) == [code]


@pytest.mark.parametrize(
    "texte",
    [
        "Une prime à la lenteur, la critique sociale est fine.",
        "J'ai reconnu mon enfance dans ce texte.",
        "Des arbres, une branche, le calme.",
        "Une mélodie douce, avec en prime un silence final.",
        "Un chasseur de primes sans relief.",
        "Du déjà vu, sans surprise.",
        "Une impression de déjà-vu un peu lassante.",
        "Comme on dit, ça se laisse regarder.",
        "Je reconnais que ce film m'a ennuyé.",
        "De prime abord, une image froide.",
        "Tout le monde court dans cette scène.",
        "C'est sûrement le plus doux des morceaux.",
        "Je l'ai revu. Ce film reste triste.",
        "Un remake du grand classique, en moins fort.",
        "J'ai déjà vu bien pire.",
        "Encore un film pour bobos.",
        "C'est une Honte.",
    ],
)
def test_expression_ambigue_ignoree(texte):
    assert codes(texte) == []


def test_texte_sans_repere_social():
    assert codes("Une mélodie douce qui m'a apaisé.") == []


def test_indices_renvoyes():
    (signal,) = detecter_signaux("Un grand classique.")
    assert signal.code == "reputation"
    # L'extrait est celui du texte, avec ses accents et sa ponctuation.
    assert signal.indices == ("Un grand classique",)
    (signal,) = detecter_signaux("C'est sûrement du Debussy.")
    assert signal.indices == ("C'est sûrement du Debussy",)


def test_incoherence_note_texte():
    assert "incoherence" in codes("Ennuyeux.", note=9, score_sentiment=-0.6)
    assert "incoherence" in codes("Superbe.", note=2, score_sentiment=0.7)
    assert "incoherence" not in codes("Superbe.", note=9, score_sentiment=0.7)
    # Sans note ni score, pas de comparaison possible.
    assert "incoherence" not in codes("Ennuyeux.")
