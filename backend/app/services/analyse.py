"""Pont entre l'API et le moteur d'analyse `ai_engine`."""

from dataclasses import dataclass

from ai_engine import analyser_sentiment, detecter_langue, detecter_signaux


@dataclass
class Analyse:
    langue: str
    sentiment: dict | None  # None : texte dans une langue que le moteur ne lit pas
    signaux: list[dict]

    @property
    def codes(self) -> list[str]:
        return [s["code"] for s in self.signaux]

    @property
    def score(self) -> float:
        return self.sentiment["score"] if self.sentiment else 0.0

    @property
    def label(self) -> str:
        return self.sentiment["label"] if self.sentiment else "non lu"


def analyser_avis(texte: str, note: int, langue_interface: str = "fr") -> Analyse:
    langue = detecter_langue(texte, defaut=langue_interface)
    if langue != "fr":
        return Analyse(langue=langue, sentiment=None, signaux=[])
    sentiment = analyser_sentiment(texte)
    signaux = detecter_signaux(texte, note=note, score_sentiment=sentiment.score)
    return Analyse(langue=langue, sentiment=sentiment.as_dict(), signaux=[s.as_dict() for s in signaux])
