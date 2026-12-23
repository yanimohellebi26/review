"""Prépare les médias montrés à l'aveugle : extraits courts, légers, sans rien qui nomme l'œuvre.

    pip install -r medias/requirements.txt
    python medias/preparer.py            # tout le catalogue
    python medias/preparer.py cinquieme  # une œuvre

Pour chaque œuvre qui a un bloc « media » dans data/oeuvres.json, le script télécharge la
source (medias/sources/, hors dépôt), coupe l'extrait et écrit dans frontend/static/oeuvres/
un fichier nommé par l'identifiant opaque de l'API. Les fichiers sont encodés à neuf depuis
les images ou les échantillons : aucune métadonnée de la source (ID3, EXIF, titre) n'est reprise.
Il met aussi à jour data/medias.json, que l'API lit : fichier, durée, dimensions, forme d'onde.
"""

import json
import sys
import time
import urllib.request
from pathlib import Path

import av
import numpy as np
from PIL import Image, ImageDraw

RACINE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RACINE), str(RACINE / "backend")]

from app.services.identifiants import id_public, id_revele  # noqa: E402

SOURCES = RACINE / "medias" / "sources"
SORTIE = RACINE / "frontend" / "static" / "oeuvres"
MANIFESTE = RACINE / "data" / "medias.json"
DUREE_MAX = 30
FREQ = 44100
BARRES = 96


def source(cle: str, media: dict) -> Path:
    url = media["telechargement"]
    chemin = SOURCES / f"{cle}{Path(url).suffix}"
    if not chemin.exists():
        SOURCES.mkdir(parents=True, exist_ok=True)
        # Wikimedia refuse les rafales (HTTP 429) : on espace les téléchargements.
        time.sleep(8)
        requete = urllib.request.Request(url, headers={"User-Agent": "rawview-medias/1.0"})
        with urllib.request.urlopen(requete, timeout=120) as r:
            chemin.write_bytes(r.read())
    return chemin


def musique(cle: str, media: dict) -> dict:
    debut, duree = media["debut"], min(media["duree"], DUREE_MAX)
    reechantillonneur = av.AudioResampler("fltp", "mono", FREQ)
    with av.open(str(source(cle, media))) as c:
        morceaux = [
            o.to_ndarray()[0] for f in c.decode(audio=0) for o in reechantillonneur.resample(f)
        ]
    x = np.concatenate(morceaux)[int(debut * FREQ) : int((debut + duree) * FREQ)]

    # Fondus, puis même niveau moyen d'un extrait à l'autre sans dépasser la pleine échelle.
    entree, sortie = int(0.4 * FREQ), int(1.5 * FREQ)
    x[:entree] *= np.linspace(0, 1, entree)
    x[-sortie:] *= np.linspace(1, 0, sortie)
    gain = 10 ** (-20 / 20) / np.sqrt(np.mean(x**2))
    x = (x * min(gain, 0.95 / np.abs(x).max())).astype(np.float32)

    nom = f"{id_public(cle)}.mp3"
    options = {"write_xing": "0", "id3v2_version": "0", "fflags": "+bitexact"}
    with av.open(str(SORTIE / nom), "w", format="mp3", options=options) as c:
        flux = c.add_stream("libmp3lame", rate=FREQ, layout="mono")
        flux.bit_rate = 96_000
        for i in range(0, len(x), 1152):
            trame = av.AudioFrame.from_ndarray(x[None, i : i + 1152].copy(), "fltp", "mono")
            trame.sample_rate, trame.pts = FREQ, i
            c.mux(flux.encode(trame))
        c.mux(flux.encode(None))

    niveaux = [float(np.sqrt(np.mean(b**2))) for b in np.array_split(x, BARRES)]
    haut = max(niveaux)
    return {
        "fichier": nom,
        "duree": round(len(x) / FREQ, 1),
        "onde": [round(n / haut, 2) for n in niveaux],
    }


def film(cle: str, media: dict) -> dict:
    debut, duree = media["debut"], min(media["duree"], DUREE_MAX)
    nom, affiche = f"{id_public(cle)}.mp4", f"{id_public(cle)}.webp"
    with av.open(str(source(cle, media))) as c, av.open(
        str(SORTIE / nom), "w", format="mp4", options={"movflags": "+faststart", "fflags": "+bitexact"}
    ) as s:
        entree = c.streams.video[0]
        flux = s.add_stream("libx264", rate=entree.average_rate)
        flux.width, flux.height, flux.pix_fmt = 640, 480, "yuv420p"
        flux.options = {"crf": str(media.get("crf", 30)), "preset": "slow", "tune": "film"}
        flux.gop_size = 96
        c.seek(int(debut / entree.time_base), stream=entree)
        n = 0
        for image in c.decode(entree):
            if image.time < debut:
                continue
            if image.time >= debut + duree:
                break
            rgb = image.to_image()
            if "cadre" in media:  # rogne les bords noirs de la copie
                g, h, d, b = media["cadre"]
                rgb = rgb.crop((g * rgb.width, h * rgb.height, d * rgb.width, b * rgb.height))
            rgb = rgb.resize((640, 480), Image.Resampling.LANCZOS)
            if n == 0:
                Image.fromarray(np.asarray(rgb)).save(SORTIE / affiche, quality=72, method=6)
            trame = av.VideoFrame.from_image(rgb).reformat(format="yuv420p")
            trame.pts, trame.time_base = n, 1 / entree.average_rate
            s.mux(flux.encode(trame))
            n += 1
        s.mux(flux.encode(None))
        return {
            "fichier": nom, "affiche": affiche, "largeur": 640, "hauteur": 480,
            "duree": round(float(n / entree.average_rate), 1),
        }


def tableau(cle: str, media: dict) -> dict:
    image = Image.open(source(cle, media)).convert("RGB")
    image.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
    # Une image refaite à partir des seuls pixels : ni EXIF, ni IPTC, ni profil nommé.
    image = Image.fromarray(np.asarray(image))
    infos = {"largeur": image.width, "hauteur": image.height}
    if "signature" in media:
        # La signature nomme l'auteur : barre noire avant la note, toile intacte après.
        image.save(SORTIE / f"{id_revele(cle)}.webp", quality=74, method=6)
        infos["fichier_revele"] = f"{id_revele(cle)}.webp"
        g, h, d, b = media["signature"]
        ImageDraw.Draw(image).rectangle(
            (g * image.width, h * image.height, d * image.width, b * image.height), fill="black"
        )
    nom = f"{id_public(cle)}.webp"
    image.save(SORTIE / nom, quality=74, method=6)
    return {"fichier": nom, **infos}


def main(choisies: list[str]) -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    manifeste = json.loads(MANIFESTE.read_text(encoding="utf-8")) if MANIFESTE.exists() else {}
    oeuvres = json.loads((RACINE / "data" / "oeuvres.json").read_text(encoding="utf-8"))["oeuvres"]
    fabriques = {"audio": musique, "video": film, "image": tableau}
    for o in oeuvres:
        if "media" not in o or (choisies and o["id"] not in choisies):
            continue
        genre = o["media"]["genre"]
        manifeste[o["id"]] = {"genre": genre, **fabriques[genre](o["id"], o["media"])}
        poids = (SORTIE / manifeste[o["id"]]["fichier"]).stat().st_size // 1024
        print(o["id"], manifeste[o["id"]]["fichier"], f"{poids} Ko", flush=True)
    lignes = ",\n".join(
        f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in sorted(manifeste.items())
    )
    MANIFESTE.write_text("{\n" + lignes + "\n}\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
