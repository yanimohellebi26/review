# RAWVIEW — avis culturels sans influence sociale

[![CI](https://github.com/yanimohellebi26/review/actions/workflows/ci.yml/badge.svg)](https://github.com/yanimohellebi26/review/actions/workflows/ci.yml)

> **In English.** Rate a film, a book or a painting before you know its title or what others think. The label appears only once you have given your score. A tone model written in plain Python reads the reviews: 92.0% accuracy on 20,000 test reviews, against 65.8% for the earlier hand-written word list. Other rules flag social influence, such as appeals to reputation; depending on the category, 67% to 87% of the flags checked were right, according to an AI annotator. The interface and the catalogue are also in English, but the analysis reads French only and says so when a review is in English. [Rate a work blind](https://rawview-kappa.vercel.app/en/).

▶ **Démo en ligne : <https://rawview-kappa.vercel.app>** · [in English](https://rawview-kappa.vercel.app/en/) · [démo vidéo (36 s)](docs/rawview-demo.mp4) · en local : `docker compose up --build`

Noter une œuvre sans savoir laquelle, puis comparer avec les autres.

RAWVIEW accroche une œuvre au mur : un tableau, un extrait de film, trente secondes de musique
ou quelques lignes d'un texte. Le cartel est caviardé. Tu donnes une note de 1 à 10 et quelques
mots, puis les barres noires se retirent : titre, auteur, date, et les notes des autres sur la
même échelle que la tienne.

| Avant la note | Après la note |
|---|---|
| ![Un tableau au mur, sa signature cachée par une barre noire, et un cartel dont le titre, l'auteur et la date sont caviardés](docs/rawview-decouverte.png) | ![Le même tableau, signature visible : le cartel indique Impression, soleil levant, Claude Monet, 1872 ; la note 8 et celles des autres sont sur une même échelle](docs/rawview-revelation.png) |

<details>
<summary>Sur téléphone</summary>

<img src="docs/rawview-decouverte-mobile.png" width="300" alt="Avant la note : l'œuvre, le cartel caviardé, la note et le texte tiennent sur un écran de téléphone"> <img src="docs/rawview-revelation-mobile.png" width="300" alt="Après la note : le cartel découvert et les notes des autres">

</details>

La [vidéo](docs/rawview-demo.mp4) (36 s, sans son) montre un tableau, un film et une musique notés à
la suite. Elle est filmée dans Chrome sur l'application lancée en local, avec un tirage des œuvres
arrangé pour montrer trois genres.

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
    A-->>U: {id opaque, type, extrait, média} — ni titre, ni auteur, ni notes
    U->>W: POST /api/avis/ {note, texte}
    W->>A: POST /avis/
    A->>E: analyser_sentiment + detecter_signaux
    A->>D: enregistre l'avis (un seul par œuvre)
    A->>D: notes des autres sur l'œuvre
    A-->>U: œuvre révélée, moyenne des autres, écart, analyse
```


1. **Découvrir** : `GET /oeuvre/aleatoire` renvoie une œuvre que tu n'as pas encore notée,
   réduite à un identifiant opaque, un type, un extrait et un fichier à voir ou à écouter. L'API
   n'envoie le titre, l'auteur, les crédits et les notes qu'après ton avis. La première œuvre est
   toujours un tableau. Le navigateur retient les œuvres montrées, notées ou non : elles ne
   reviennent qu'une fois tout le catalogue parcouru.
2. **Noter** : `POST /avis/` enregistre ta note et ton texte, puis les analyse.
3. **Comparer** : la même réponse révèle l'œuvre, la moyenne des autres avis, ton écart à
   cette moyenne et les signaux repérés dans ton texte. Les autres visiteurs voient ta note, jamais
   ton texte : les seuls avis cités sont les exemples du catalogue.

Rien ne doit nommer l'œuvre avant la note. Les fichiers portent l'identifiant opaque, sont encodés
à neuf sans métadonnées, et la signature de Monet est couverte d'une barre noire jusqu'à la note.
`backend/tests/test_medias.py` cherche les mots du titre et de l'auteur dans l'extrait, dans l'URL
et dans les octets de chaque fichier. Deux limites : l'identifiant n'est pas un secret (le catalogue
est public, on peut le recalculer), et beaucoup de visiteurs reconnaîtront *La Nuit étoilée*.

La règle « noter d'abord » est appliquée par l'API, pas seulement par l'interface :
`GET /avis/summary/{id}` répond **403** tant que tu n'as pas noté l'œuvre, et un second avis
sur la même œuvre est refusé (**409**). Pas de compte : le navigateur génère un identifiant
anonyme, gardé dans `localStorage`.

### En anglais

`/en/` sert la même page en anglais ; un lien passe d'une langue à l'autre sans perdre l'œuvre, la note
ni le texte en cours. Les extraits de Proust, Verne et Flaubert viennent de traductions anciennes du domaine
public (C. K. Scott Moncrieff, 1922 ; [Project Gutenberg n° 164](https://www.gutenberg.org/ebooks/164) ;
Eleanor Marx-Aveling, 1886). Les vers de Baudelaire et d'Hugo et les avis d'exemple ont été traduits
pour RAWVIEW par un agent d'IA (Claude).

Le moteur ne lit que le français. `langue.py` compte les mots-outils de chaque langue ; devant un avis en
anglais, l'API renvoie `sentiment: null` et l'interface le dit, au lieu d'afficher un ton inventé. Sur les
20 000 avis du *test* Allociné, 7 sont classés en anglais, et tous les 7 sont écrits au moins en partie en anglais.

## Le moteur d'analyse (`ai_engine/`)

Python standard uniquement, à l'exécution comme sur Vercel : aucune dépendance, des résultats
déterministes, et chaque verdict renvoie les mots qui l'expliquent.

| Module | Ce qu'il fait |
|---|---|
| `sentiment.py` | Ton de l'avis par somme de poids, un par mot, appris hors ligne sur des avis Allociné et exportés dans `poids_sentiment.json` (environ 11 000 mots, 193 Ko). Négation (« pas », « sans », « peu »…) sur 2 mots pleins, intensifieurs et atténuateurs, poids accru après « mais ». Score dans [-1, 1] et libellé (positif, négatif, mitigé, neutre). |
| `bias_detection.py` | Signaux d'influence sociale dans le texte : appel à la réputation (« un film culte »), argument d'autorité (« les critiques », « primé à Cannes »), posture anti-hype (« surcoté »), œuvre identifiée (« c'est sûrement du Debussy »), et note en contradiction avec le ton du texte. |
| `langue.py` | Français ou anglais, d'après les mots-outils ; à égalité, la langue de l'interface l'emporte. |
| `profil.py` | Profil de critique à partir de l'écart entre tes notes et la moyenne des autres (au moins 3 avis comparables) : exigeant, enthousiaste, singulier, aligné ou nuancé. |
| `recommend.py` | Prochaine œuvre : jamais une œuvre déjà notée, en priorité un type que tu as peu noté. |

Hors du ton, ce sont des règles écrites à la main : elles ne prétendent pas diagnostiquer un
biais, seulement signaler des indices dans le texte.

### Mesure du ton

Sur la partie *test* du [jeu Allociné](https://huggingface.co/datasets/tblard/allocine)
(20 000 avis réels, dont 10 408 négatifs et 9 592 positifs) :

| Méthode | Exactitude | F1 macro | Avis sans verdict |
|---|---:|---:|---:|
| Classe majoritaire du *train* | 48,0 % | 0,324 | 0 |
| Ancien lexique écrit à la main | 65,8 % | 0,704 | 3 130 |
| **Moteur actuel (poids exportés)** | **92,0 %** | **0,920** | 13 |
| TF-IDF (mots et paires) + régression logistique | 93,4 % | 0,934 | 0 |

On compare le signe du score à l'étiquette ; un score nul compte comme une erreur. La classe
majoritaire du *train* (positif) est minoritaire dans le *test*, d'où moins de 50 %. Le TF-IDF
fait un peu mieux, mais il demande scikit-learn et ne sait pas dire « mitigé » : le moteur
actuel garde l'essentiel du gain sans dépendance.

Matrice de confusion, avec le libellé affiché dans l'application :

| Étiquette Allociné | négatif | mitigé | neutre | positif |
|---|---:|---:|---:|---:|
| Avis négatifs | 8 072 | 2 059 | 14 | 263 |
| Avis positifs | 158 | 1 894 | 9 | 7 531 |

Quand le moteur tranche (« positif » ou « négatif »), il se trompe donc dans 421 cas sur 16 024
(2,6 %) ; il dit « mitigé » pour 3 953 avis, soit un sur cinq.

Exemples d'erreurs, parmi les avis courts :

| Avis | Étiquette | Score | Pourquoi |
|---|---|---:|---|
| « Ce film ne mérite même pas d'être téléchargé illégalement ni même de figurer sur la liste des films à 1 euro de nos revendeurs préférés ... » | négatif | +0,98 | ironie : « préférés » et « mérite » sont lus au premier degré |
| « Loin d'être hilarant, ce petit film assez méconnu avec Louis de Funès vaut quand même le détour pour le voir danser et chanter. » | négatif | +0,98 | « loin de » n'est pas reconnu comme négation, et l'avis lui-même est partagé |
| « Malin mais court et final fade. » | positif | −0,99 | la suite de « mais » l'emporte |
| « Ce troisième volet de la saga n'est pas franchement une réussite !! » | positif | −0,97 | la note de l'auteur contredit son texte |

**Protocole.** Une régression logistique apprend un poids par mot sur 40 000 avis de la partie
*train* (sur 160 000). Les réglages sont choisis sur *validation* ; *test* ne sert qu'à la mesure
finale. Le TF-IDF est appris sur les mêmes 40 000 avis.

**Limites.**

- Ce sont des avis de films, plus longs que ceux de RAWVIEW (549 caractères en moyenne) : voir la
  mesure sur des avis courts ci-dessous. Des poids viennent du cinéma : « scénario » compte en négatif.
- Le jeu est binaire et écarte les avis moyens. « Mitigé » et « neutre » suivent donc une règle fixée
  à la main (les deux camps pèsent, ou aucun mot ne pèse), que ce jeu ne permet pas de vérifier.
- Pour la même raison, le poids de « pas mal » est fixé à la main : c'est le seul.

```bash
pip install -r evaluation/requirements.txt
python evaluation/ton.py mesurer     # refait ces tableaux (télécharge le jeu, 75 Mo)
python evaluation/ton.py entrainer   # réapprend et réexporte les poids
```

#### Avis courts

Les avis déposés ici tiennent souvent en une phrase et parlent aussi de tableaux, de musique et de
textes. `evaluation/avis_courts.json` contient 120 avis de ce genre, 35 caractères en moyenne :

| Œuvre | Avis | Bon signe | Exactitude | IC 95 % |
|---|---:|---:|---:|---:|
| Tableau | 30 | 22 | 73 % | 56–86 % |
| Musique | 30 | 26 | 87 % | 70–95 % |
| Texte | 30 | 25 | 83 % | 66–93 % |
| Film | 30 | 26 | 87 % | 70–95 % |
| **Ensemble** | 120 | 99 | **82 %** | 75–88 % |

Le moteur est donc moins sûr sur une phrase que sur un long avis. Quand il tranche avec un score d'au moins
0,8, il a raison 50 fois sur 51 ; en dessous, 36 fois sur 43. L'interface écrit alors « Ton sans doute
positif » ou « sans doute négatif ». Les avis de moins de 100 caractères du *test* Allociné donnent le même
écart : 957 justes sur 978 à partir de 0,8, 156 sur 193 en dessous.

Ces 120 avis ont été écrits et étiquetés par un agent d'IA (Claude), avant la mesure, sans servir à régler
le moteur. Ils sont tous nettement positifs ou négatifs : de vrais visiteurs seront plus nuancés.

```bash
python evaluation/ton_court.py   # refait ce tableau et liste les erreurs, sans dépendance
```

### Précision des signaux d'influence sociale

Un mot isolé trompe : « en prime » n'est pas une récompense, « du déjà vu » veut dire cliché,
« la critique sociale » n'est pas la presse. Les règles de `bias_detection.py` exigent donc un
contexte. Leur précision a été mesurée sur de vrais avis, ceux du
[jeu Allociné](https://huggingface.co/datasets/tblard/allocine) (licence MIT) :

| Catégorie | Déclenchements (40 000 avis) | Annotés | Justes | Précision | IC 95 % |
|---|---:|---:|---:|---:|---:|
| Appel à la réputation | 798 | 60 | 46 | 77 % | 65–86 % |
| Argument d'autorité | 827 | 60 | 52 | 87 % | 76–93 % |
| Posture anti-hype | 81 | 60 | 45 | 75 % | 63–84 % |
| Œuvre identifiée | 124 | 60 | 40 | 67 % | 54–77 % |

**Protocole.** 60 déclenchements par catégorie, tirés au hasard parmi ceux des 40 000 premiers
avis de la partie *train*. Les règles avaient été réglées sur d'autres avis (*validation* et *test*).
Les extraits, les verdicts et la consigne sont versionnés : `evaluation/annotations_signaux.json`
et `evaluation/signaux.py`.

**Limites.**

- L'annotation a été faite par un agent d'IA (Claude), le même qui a écrit les règles, et non par
  une personne ; il n'y a pas eu de second annotateur. En cas de doute, le signal est compté faux.
- Seule la précision est mesurée. Les signaux manqués (le rappel) ne sont pas connus.
- Les avis Allociné portent sur des films connus et choisis par leur auteur, alors que RAWVIEW
  fait noter à l'aveugle : ces chiffres ne se transposent pas tels quels.
- L'erreur la plus fréquente est un extrait qui parle d'une autre œuvre que celle notée (« adapté
  d'un roman célèbre ») ; pour « œuvre identifiée », c'est une simple comparaison (« on dirait du Godard »).

```bash
pip install -r evaluation/requirements.txt
python evaluation/signaux.py precision   # refait ce tableau depuis les annotations
```

## Catalogue de démonstration

`data/oeuvres.json` contient 13 œuvres du domaine public : 5 textes (deux strophes, trois incipits),
3 musiques, 3 films et 2 tableaux. Chacune a trois avis d'exemple fictifs, pour que la comparaison
ait un sens dès le premier lancement ; l'interface les marque « exemple ».

| Œuvre | Extrait montré | Source | Droits de l'enregistrement ou de la copie |
|---|---|---|---|
| *Gymnopédie n° 1*, Satie | 30 s | [Robin Alciatore, piano, Musopen](https://commons.wikimedia.org/wiki/File:Erik_Satie_-_gymnopedies_-_la_1_ere._lent_et_douloureux.ogg) | domaine public |
| *Clair de lune*, Debussy | 30 s | [Laurens Goedhart, piano, 2011](https://commons.wikimedia.org/wiki/File:Clair_de_lune_(Claude_Debussy)_Suite_bergamasque.ogg) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/deed.fr) ; extrait coupé, fondu et mis à niveau |
| *Symphonie n° 5*, Beethoven | 30 s | [Orchestre du Skidmore College, Musopen](https://commons.wikimedia.org/wiki/File:Ludwig_van_Beethoven_-_symphony_no._5_in_c_minor,_op._67_-_i._allegro_con_brio.ogg) | domaine public |
| *Fantasmagorie*, Émile Cohl, 1908 | 30 s, muet | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Fantasmagorie_(1908).webm) | domaine public (Cohl est mort en 1938) |
| *Le Voyage dans la Lune*, Georges Méliès, 1902 | 24 s, muet | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Le_Voyage_dans_la_Lune_(1902).webm) | domaine public (Méliès est mort en 1938) |
| *Le Vol du grand rapide*, Edwin S. Porter, 1903 | 28 s, muet | [Library of Congress](https://commons.wikimedia.org/wiki/File:The_Great_Train_Robbery_(1903).webm) | domaine public (Porter est mort en 1941) |
| *Impression, soleil levant*, Monet | entier, signature masquée avant la note | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Monet_-_Impression,_Sunrise.jpg) | domaine public |
| *La Nuit étoilée*, Van Gogh | entier | [Google Art Project](https://commons.wikimedia.org/wiki/File:Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg) | domaine public |

Chaque média a une description écrite, pour qui ne peut ni le voir ni l'entendre. Les fichiers servis
sont dans `frontend/static/oeuvres/` (moins de 1,8 Mo chacun). Pour les refaire :

```bash
pip install -r medias/requirements.txt
python medias/preparer.py   # télécharge les sources, coupe, encode, met à jour data/medias.json
```

## Pile technique

- **Frontend** : SvelteKit 2 (Svelte 5, TypeScript), une page par langue, construite avec
  `adapter-static` et servie par nginx, qui relaie `/api` vers le backend.
- **Backend** : FastAPI, Pydantic 2, SQLAlchemy 2 ; PostgreSQL 16 avec Docker, SQLite en local.
- **Analyse** : `ai_engine/`, Python 3.12 sans dépendance ; évaluation et apprentissage des poids
  avec scikit-learn, hors application (`evaluation/`).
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
| POST | `/avis/` | Dépose un avis `{oeuvre_id, reviewer, note, texte, langue}` (`langue` : celle de l'interface, `fr` par défaut) et renvoie la révélation et l'analyse |
| GET | `/avis/summary/{oeuvre_id}?reviewer=<id>` | Notes des autres et avis d'exemple ; 403 si `<id>` n'a pas noté l'œuvre |
| GET | `/profil/{reviewer}` | Profil de critique et historique |
| GET | `/health` | État de l'API et de la base ; 503 si la base ne répond pas |

## Arborescence

```
review/
├── ai_engine/          # langue, sentiment, signaux de biais, profil, recommandation
├── api/index.py        # point d'entrée de la démo Vercel (API sous /api)
├── backend/            # API FastAPI (app/), Dockerfile, tests
├── data/               # catalogue (oeuvres.json) et médias (medias.json, généré)
├── evaluation/         # mesures du ton et des signaux (hors application)
├── frontend/           # SvelteKit, Dockerfile, configuration nginx, médias servis
├── medias/             # préparation des extraits anonymes (hors application)
├── docker-compose.yml
├── vercel.json         # build de l'interface et routage /api pour Vercel
└── .env.example
```

## Licence

Code sous licence [MIT](LICENSE). Les œuvres du catalogue sont dans le
domaine public ; les droits de chaque enregistrement ou copie sont dans le tableau du catalogue. Police
[Hanken Grotesk](https://github.com/marcologous/hanken-grotesk), licence OFL.

## Auteur

**Yani Mohellebi** — [www.yanimohellebi.tech](https://www.yanimohellebi.tech) · yanimohellebi@gmail.com
