"""Schémas d'entrée et de sortie de l'API."""

from pydantic import BaseModel, Field, field_validator

REVIEWER_PATTERN = r"^[A-Za-z0-9-]{8,64}$"


class OeuvreMasquee(BaseModel):
    """Ce que l'on voit avant de noter : ni titre, ni auteur, ni score."""

    id: str
    type: str
    indice: str


class OeuvreRevelee(OeuvreMasquee):
    titre: str
    auteur: str
    annee: int | None


class AvisEntree(BaseModel):
    oeuvre_id: str = Field(max_length=64)
    reviewer: str = Field(pattern=REVIEWER_PATTERN)
    note: int = Field(ge=1, le=10)
    texte: str = Field(min_length=10, max_length=2000)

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
    sentiment: str
    exemple: bool


class Communaute(BaseModel):
    nb_avis: int
    nb_exemples: int
    moyenne: float | None
    sentiments: dict[str, int]
    signaux: dict[str, int]
    avis: list[AvisCommunaute]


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
