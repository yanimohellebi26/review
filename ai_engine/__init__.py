"""Moteur d'analyse de RAWVIEW : sentiment, signaux de biais, profil, recommandation.

Uniquement la bibliothèque standard Python : rien à télécharger, résultats
déterministes et explicables.
"""

from .bias_detection import Signal, detecter_signaux
from .langue import detecter_langue
from .profil import AvisProfil, calculer_profil
from .recommend import choisir_oeuvre
from .sentiment import Sentiment, analyser_sentiment

__all__ = [
    "AvisProfil",
    "Sentiment",
    "Signal",
    "analyser_sentiment",
    "calculer_profil",
    "choisir_oeuvre",
    "detecter_langue",
    "detecter_signaux",
]
