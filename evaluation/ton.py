"""Moteur de ton : apprentissage des poids, puis mesure sur le jeu de test Allociné.

    python evaluation/ton.py entrainer   # réécrit ai_engine/poids_sentiment.json
    python evaluation/ton.py mesurer     # tableaux du README, sur les 20 000 avis de test

Les poids viennent de 40 000 avis de la partie train ; les réglages sont choisis sur
la partie validation. La partie test ne sert qu'à `mesurer`.
"""

import argparse
import json

import numpy as np
from allocine import RACINE, charger
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

from ai_engine.sentiment import extraire_variables, totaliser
from ai_engine.text import tokeniser

FICHIER_POIDS = RACINE / "ai_engine" / "poids_sentiment.json"
NB_TRAIN = 40_000
GRAINE = 0
FREQUENCE_MIN = 15
POIDS_MIN = 0.25  # en dessous, le mot n'explique rien et alourdit le fichier


def entrainement():
    return charger("train").sample(NB_TRAIN, random_state=GRAINE)


def amortir(matrice, amorti: float):
    matrice = matrice.tocsr(copy=True)
    normes = np.sqrt(np.asarray(matrice.multiply(matrice).sum(1)).ravel() + amorti)
    matrice.data /= np.repeat(normes, np.diff(matrice.indptr))
    return matrice


def compter(textes) -> list[dict]:
    return [totaliser(extraire_variables(texte)) for texte in textes]


def entrainer() -> None:
    train, validation = entrainement(), charger("validation")
    vectoriseur = DictVectorizer(dtype=np.float32)
    x_train = vectoriseur.fit_transform(compter(train.review))
    x_val = vectoriseur.transform(compter(validation.review))
    gardes = np.flatnonzero(np.asarray((x_train != 0).sum(0)).ravel() >= FREQUENCE_MIN)
    x_train, x_val = x_train[:, gardes], x_val[:, gardes]

    essais = []
    for amorti in (1.0, 4.0):
        a, b = amortir(x_train, amorti), amortir(x_val, amorti)
        for c in (2.0, 4.0, 8.0):
            # Sans constante : un avis sans mot connu doit rester à zéro.
            modele = LogisticRegression(C=c, solver="liblinear", fit_intercept=False).fit(a, train.label)
            essais.append((modele.score(b, validation.label), amorti, c, modele.coef_[0]))
            print(f"amorti={amorti} C={c} validation={essais[-1][0]:.4f}")
    exactitude, amorti, c, coefs = max(essais, key=lambda e: e[0])
    noms = vectoriseur.get_feature_names_out()[gardes]
    poids = {str(n): round(float(p), 2) for n, p in sorted(zip(noms, coefs)) if abs(p) >= POIDS_MIN}
    sortie = {
        "_note": "Poids appris par evaluation/ton.py sur le jeu Allociné (T. Blard, licence MIT). "
        "Ne pas éditer à la main.",
        "reglages": {"avis_train": NB_TRAIN, "C": c, "exactitude_validation": round(exactitude, 4)},
        "amorti": amorti,
        "poids": poids,
    }
    FICHIER_POIDS.write_text(json.dumps(sortie, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(poids)} poids, {FICHIER_POIDS.stat().st_size // 1024} Ko")


def tfidf(train, validation, test) -> np.ndarray:
    """Repère : TF-IDF (mots et paires de mots) et régression logistique, mêmes 40 000 avis."""
    vectoriseur = TfidfVectorizer(
        tokenizer=tokeniser, token_pattern=None, lowercase=False, ngram_range=(1, 2), min_df=3, sublinear_tf=True
    )
    x_train, x_val = vectoriseur.fit_transform(train.review), vectoriseur.transform(validation.review)
    modeles = [LogisticRegression(C=c, solver="liblinear").fit(x_train, train.label) for c in (3.0, 10.0)]
    meilleur = max(modeles, key=lambda m: m.score(x_val, validation.label))
    return meilleur.predict(vectoriseur.transform(test.review))


def signe(sentiments) -> np.ndarray:
    """1 positif, 0 négatif ; un score nul ne désigne aucune classe et compte faux (-1)."""
    return np.array([1 if s.score > 0 else 0 if s.score < 0 else -1 for s in sentiments])


def mesurer() -> None:
    import lexique_v1

    from ai_engine import analyser_sentiment

    train, test = entrainement(), charger("test")
    vrai = test.label.to_numpy()
    nouveau = [analyser_sentiment(t) for t in test.review]
    ancien = [lexique_v1.analyser_sentiment(t) for t in test.review]
    lignes = [
        ("Classe majoritaire du train", np.full(len(vrai), int(train.label.mean() >= 0.5))),
        ("Ancien lexique écrit à la main", signe(ancien)),
        ("**Moteur actuel (poids exportés)**", signe(nouveau)),
        ("TF-IDF + régression logistique", tfidf(train, charger("validation"), test)),
    ]
    print(f"Test : {len(vrai)} avis, {int((vrai == 0).sum())} négatifs et {int((vrai == 1).sum())} positifs.\n")
    print("| Méthode | Exactitude | F1 macro | Avis sans verdict |\n|---|---:|---:|---:|")
    for nom, predit in lignes:
        f1 = f1_score(vrai, predit, labels=[0, 1], average="macro", zero_division=0)
        print(f"| {nom} | {100 * (predit == vrai).mean():.1f} % | {f1:.3f} | {int((predit == -1).sum())} |")

    libelles = ["négatif", "mitigé", "neutre", "positif"]
    for nom, sentiments in (("Moteur actuel", nouveau), ("Ancien lexique", ancien)):
        print(f"\n| {nom} | " + " | ".join(libelles) + " |\n|---|" + "---:|" * 4)
        for classe, titre in ((0, "Avis négatifs"), (1, "Avis positifs")):
            compte = [sum(s.label == lib and v == classe for s, v in zip(sentiments, vrai)) for lib in libelles]
            print(f"| {titre} | " + " | ".join(map(str, compte)) + " |")

    print("\nQuand le moteur tranche, avis de moins de 100 caractères justes selon la force du score :")
    for nom, fort in (("sous 0,8", False), ("0,8 et plus", True)):
        lot = [
            (s.score > 0) == bool(v) for s, t, v in zip(nouveau, test.review, vrai)
            if len(t) < 100 and s.label in ("positif", "négatif") and (abs(s.score) >= 0.8) == fort
        ]
        print(f"- {nom} : {sum(lot)} sur {len(lot)}")

    print("\nErreurs les plus nettes parmi les avis de moins de 160 caractères :")
    for classe in (0, 1):
        fautes = [
            (s, t) for s, t, v in zip(nouveau, test.review, vrai)
            if v == classe and len(t) < 160 and (s.score > 0) != bool(v)
        ]
        for s, t in sorted(fautes, key=lambda e: -abs(e[0].score))[:6]:
            termes = ", ".join(f"{e['terme']} {e['poids']:+.1f}" for e in s.as_dict()["termes"])
            nom = "positif" if classe else "négatif"
            print(f"- étiquette {nom}, score {s.score:+.2f} : « {' '.join(t.split())} » ({termes})")


if __name__ == "__main__":
    analyseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    analyseur.add_argument("action", choices=["entrainer", "mesurer"])
    {"entrainer": entrainer, "mesurer": mesurer}[analyseur.parse_args().action]()
