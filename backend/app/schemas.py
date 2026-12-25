"""Schémas d'entrée et de sortie de l'API."""

from typing import Literal

from pydantic import BaseModel, Field, field_validator

REVIEWER_PATTERN = r"^[A-Za-z0-9-]{8,64}$"


class Media(BaseModel):
    """Extrait à voir ou à écouter. L'URL ne contient qu'une empreinte."""

    genre: Literal["audio", "video", "image"]
    url: str
    affiche: str | None = None
    largeur: int | None = None
    hauteur: int | None = None
    duree: float | None = None
    onde: list[float] | None = Field(default=None, description="niveau sonore, de 0 à 1")


class Credit(BaseModel):
    texte: str
    licence: str
    licence_url: str
    source: str


class AnglaisMasque(BaseModel):
    """Version anglaise de ce que l'on voit avant de noter."""

    indice: str


class AnglaisRevele(AnglaisMasque):
    titre: str
    credit: str = Field(description="interprète, collection ou traducteur")


class OeuvreMasquee(BaseModel):
    """Ce que l'on voit avant de noter : ni titre, ni auteur, ni score."""

    id: str
    type: str
    indice: str
    media: Media | None = None
    en: AnglaisMasque | None = None


class OeuvreRevelee(OeuvreMasquee):
    titre: str
    auteur: str
    annee: int | None
    credit: Credit | None = None
    en: AnglaisRevele | None = None


class AvisEntree(BaseModel):
    oeuvre_id: str = Field(max_length=64)
    reviewer: str = Field(pattern=REVIEWER_PATTERN)
    note: int = Field(ge=1, le=10)
    texte: str = Field(min_length=10, max_length=2000)
    langue: Literal["fr", "en"] = Field(
        default="fr", description="langue de l'interface ; départage un texte trop court pour la deviner"
    )

    @field_validator("reviewer")
    @classmethod
    def pas_de_prefixe_reserve(cls, v: str) -> str:
        if v.startswith("exemple-"):
            raise ValueError("préfixe réservé aux avis d'exemple")
        return v

    @field_validator("texte")
    @classmethod
    def texte_non_vide(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("au moins 10 caractères")
        return v


class AvisCommunaute(BaseModel):
    note: int
    texte: str
    texte_en: str | None = None
    sentiment: str
    exemple: bool


class Communaute(BaseModel):
    nb_avis: int
    nb_exemples: int
    moyenne: float | None
    repartition: dict[int, int] = Field(description="nombre d'avis par note, sur tous les avis")
    sentiments: dict[str, int]
    signaux: dict[str, int]
    avis: list[AvisCommunaute] = Field(description="avis d'exemple seulement, jamais le texte d'un visiteur")


class Revelation(BaseModel):
    avis_id: int
    note: int
    analyse: dict
    oeuvre: OeuvreRevelee
    communaute: Communaute
    ecart: float | None = Field(description="ta note moins la moyenne des autres")


class Resume(BaseModel):
    oeuvre: OeuvreRevelee
    communaute: Communaute
