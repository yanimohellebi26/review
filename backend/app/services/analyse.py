"""Pont entre l'API et le moteur d'analyse `ai_engine`."""

from dataclasses import dataclass

from ai_engine import analyser_sentiment, detecter_signaux


@dataclass
class Analyse:
    sentiment: dict
    signaux: list[dict]

    @property
    def codes(self) -> list[str]:
        return [s["code"] for s in self.signaux]


def analyser_avis(texte: str, note: int) -> Analyse:
    sentiment = analyser_sentiment(texte)
    signaux = detecter_signaux(texte, note=note, score_sentiment=sentiment.score)
    return Analyse(sentiment=sentiment.as_dict(), signaux=[s.as_dict() for s in signaux])
