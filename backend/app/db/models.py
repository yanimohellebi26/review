"""Tables : les œuvres (masquées à l'affichage) et les avis."""

from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Oeuvre(Base):
    __tablename__ = "oeuvres"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    type: Mapped[str] = mapped_column(String(32))
    titre: Mapped[str] = mapped_column(String(200))
    auteur: Mapped[str] = mapped_column(String(200))
    annee: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Ce que l'on montre avant l'avis : extrait ou description, sans titre ni auteur.
    indice: Mapped[str] = mapped_column(Text)

    avis: Mapped[list["Avis"]] = relationship(back_populates="oeuvre")


class Avis(Base):
    __tablename__ = "avis"
    __table_args__ = (UniqueConstraint("oeuvre_id", "reviewer", name="un_avis_par_oeuvre"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    oeuvre_id: Mapped[str] = mapped_column(ForeignKey("oeuvres.id"), index=True)
    # Identifiant anonyme généré par le navigateur : pas de compte, pas de pseudo.
    reviewer: Mapped[str] = mapped_column(String(64), index=True)
    note: Mapped[int] = mapped_column(Integer)
    texte: Mapped[str] = mapped_column(Text)
    sentiment_score: Mapped[float] = mapped_column(Float)
    sentiment_label: Mapped[str] = mapped_column(String(16))
    signaux: Mapped[list] = mapped_column(JSON, default=list)
    # Avis fictifs fournis avec le catalogue de démonstration.
    exemple: Mapped[bool] = mapped_column(Boolean, default=False)
    cree_le: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    oeuvre: Mapped[Oeuvre] = relationship(back_populates="avis")
