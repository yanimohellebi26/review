# RAWVIEW — avis culturels sans influence sociale

[![CI](https://github.com/yanimohellebi26/review/actions/workflows/ci.yml/badge.svg)](https://github.com/yanimohellebi26/review/actions/workflows/ci.yml)

▶ **Démo en ligne : <https://rawview-kappa.vercel.app>** · [démo vidéo (70 s)](docs/rawview-demo.mp4) · en local : `docker compose up --build`

Noter une œuvre **sans savoir laquelle**, puis seulement comparer avec les autres.

RAWVIEW montre un extrait ou une description (un incipit, un tableau décrit, un film résumé)
sans titre, sans auteur et sans note publique. Tu donnes une note de 1 à 10 et quelques mots.
Ensuite l'œuvre est révélée, avec la moyenne des autres, leurs avis et une analyse du tien.

| 1. Noter sans savoir | 2. Révélation et comparaison |
|---|---|
| ![Une œuvre masquée : la description d'une pièce pour piano, sans titre ni auteur, une note de 1 à 10 et un champ de texte](docs/rawview-decouverte.png) | ![L'œuvre révélée : titre, ta note face à la moyenne des autres, ton du texte, signal « appel à la réputation » et profil de critique](docs/rawview-revelation.png) |

<sub>Captures de l'application lancée avec `docker compose up`, après trois avis.</sub>

**Démo vidéo (70 s, sans son)** : [`docs/rawview-demo.mp4`](docs/rawview-demo.mp4) — trois œuvres notées
à l'aveugle, la révélation, un signal « appel à la réputation » et le profil de critique.
Enregistrée dans Chrome headless sur l'application lancée avec `docker compose up` ; les
légendes sont ajoutées par le script d'enregistrement.

## Le parcours « avis à l'aveugle »

```mermaid
sequenceDiagram
    actor U as Navigateur
    participant W as nginx (SvelteKit statique)
    participant A as API FastAPI
    participant E as ai_engine
    participant D as PostgreSQL
    U->>W: GET /api/oeuvre/aleatoire?reviewer=id
    W->>A: GET /oeuvre/aleatoire
    A->>E: choisir_oeuvre(non notées, types déjà vus)
    A-->>U: {id opaque, type, indice} — ni titre, ni auteur, ni notes
    U->>W: POST /api/avis/ {note, texte}
    W->>A: POST /avis/
    A->>E: analyser_sentiment + detecter_signaux
    A->>D: enregistre l'avis (un seul par œuvre)
    A->>D: avis des autres sur l'œuvre
    A-->>U: œuvre révélée, moyenne des autres, écart, analyse
```


1. **Découvrir** : `GET /oeuvre/aleatoire` renvoie une œuvre que tu n'as pas encore notée,
   réduite à un identifiant opaque, un type et un indice. L'API n'envoie le titre, l'auteur et
   les notes qu'après ton avis. L'extrait, lui, peut en dire long : celui de *L'Albatros*
   contient le mot.
2. **Noter** : `POST /avis/` enregistre ta note et ton texte, puis les analyse.
3. **Comparer** : la même réponse révèle l'œuvre, la moyenne des autres avis, ton écart à
   cette moyenne et les signaux repérés dans ton texte.

La règle « noter d'abord » est appliquée par l'API, pas seulement par l'interface :
`GET /avis/summary/{id}` répond **403** tant que tu n'as pas noté l'œuvre, et un second avis
sur la même œuvre est refusé (**409**). Pas de compte : le navigateur génère un identifiant
anonyme, gardé dans `localStorage`.

## Le moteur d'analyse (`ai_engine/`)

Python standard uniquement : aucun modèle à télécharger, des résultats déterministes, et
chaque verdict renvoie les mots qui l'expliquent.

| Module | Ce qu'il fait |
|---|---|
| `sentiment.py` | Ton de l'avis par lexique français pondéré : négation (« pas », « jamais », « peu »…) sur 3 mots, intensifieurs et atténuateurs, poids accru après « mais ». Score dans [-1, 1] et libellé (positif, négatif, mitigé, neutre). |
| `bias_detection.py` | Signaux d'influence sociale dans le texte : appel à la réputation (« culte », « tout le monde »), argument d'autorité (« les critiques », « oscar »), posture anti-hype (« surcoté »), œuvre identifiée (« c'est sûrement »), et note en contradiction avec le ton du texte. |
| `profil.py` | Profil de critique à partir de l'écart entre tes notes et la moyenne des autres (au moins 3 avis comparables) : exigeant, enthousiaste, singulier, aligné ou nuancé. |
| `recommend.py` | Prochaine œuvre : jamais une œuvre déjà notée, en priorité un type que tu as peu noté. |

Ce sont des heuristiques lisibles, pas un modèle entraîné : elles ne prétendent pas
diagnostiquer un biais, seulement signaler des indices dans le texte.

## Catalogue de démonstration

`data/oeuvres.json` contient 13 œuvres (poèmes, livres, musique, films, tableaux). Les extraits
littéraires viennent d'œuvres du domaine public ; les autres indices sont des descriptions
rédigées pour le projet. Chaque œuvre est livrée avec trois **avis d'exemple fictifs**, pour
que la comparaison ait un sens dès le premier lancement ; l'interface les marque « exemple ».

## Pile technique

- **Frontend** : SvelteKit 2 (Svelte 5, TypeScript), application monopage construite avec
  `adapter-static` et servie par nginx, qui relaie `/api` vers le backend.
- **Backend** : FastAPI, Pydantic 2, SQLAlchemy 2 ; PostgreSQL 16 avec Docker, SQLite en local.
- **Analyse** : `ai_engine/`, Python 3.12 sans dépendance.
- **Conteneurs** : Docker Compose (base, API, web) avec contrôles de santé.
- **Démo en ligne** : Vercel, l'interface statique et l'API dans une fonction Python
  (`api/index.py`, `vercel.json`).

## Démo en ligne

<https://rawview-kappa.vercel.app> fait tourner le même code que `docker compose`, sans
clé ni service externe : l'interface est servie en statique et l'API FastAPI tourne dans une
fonction Python Vercel sous `/api`. La base est un fichier SQLite créé dans `/tmp` et
rempli avec le catalogue au démarrage de l'instance. Elle est donc **éphémère** : tes avis
disparaissent quand l'instance s'arrête, et le profil peut repartir de zéro d'une visite à
l'autre. Pour une base persistante, lance le projet avec Docker.

```bash
npx vercel deploy --prod   # build de l'interface + fonction api/index.py
```

## Lancer le projet

### Avec Docker (recommandé)

```bash
cp .env.example .env        # facultatif : mot de passe Postgres, ports
docker compose up --build
```

- Application : <http://localhost:3000>
- API et documentation OpenAPI : <http://localhost:8000/docs>

Au premier démarrage, l'API crée les tables et charge le catalogue. `docker compose down -v`
arrête tout et efface la base.

### Sans Docker

```bash
# API (SQLite par défaut, fichier backend/rawview.db)
python -m venv .venv && source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend && PYTHONPATH=.. uvicorn app.main:app --reload

# Interface, dans un autre terminal (Vite relaie /api vers localhost:8000)
cd frontend && npm ci && npm run dev
```

### Tests

```bash
pip install -r backend/requirements-dev.txt
cd backend && pytest
```

La CI GitHub Actions (`.github/workflows/ci.yml`) lance ruff et pytest, le lint, la
vérification de types et le build de l'interface, puis `docker compose up` et le parcours
complet à travers nginx.

## API

| Méthode | URL | Description |
|---|---|---|
| GET | `/oeuvre/aleatoire?reviewer=<id>` | Une œuvre masquée, pas encore notée par `<id>` (404 quand tout est noté) |
| POST | `/avis/` | Dépose un avis `{oeuvre_id, reviewer, note, texte}` et renvoie la révélation et l'analyse |
| GET | `/avis/summary/{oeuvre_id}?reviewer=<id>` | Avis des autres sur l'œuvre — 403 si `<id>` ne l'a pas notée |
| GET | `/profil/{reviewer}` | Profil de critique et historique |
| GET | `/health` | État de l'API |

## Arborescence

```
review/
├── ai_engine/          # sentiment, signaux de biais, profil, recommandation
├── api/index.py        # point d'entrée de la démo Vercel (API sous /api)
├── backend/            # API FastAPI (app/), Dockerfile, tests
├── data/oeuvres.json   # catalogue de démonstration
├── frontend/           # SvelteKit, Dockerfile, configuration nginx
├── docker-compose.yml
├── vercel.json         # build de l'interface et routage /api pour Vercel
└── .env.example
```

## Licence

Code sous licence [MIT](LICENSE). Les extraits littéraires du catalogue sont dans le domaine public.

## Auteur

**Yani Mohellebi** — [www.yanimohellebi.tech](https://www.yanimohellebi.tech) · yanimohellebi@gmail.com
