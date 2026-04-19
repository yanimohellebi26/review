# RAWVIEW — Avis Culturels Sans Influence Sociale

Plateforme d'avis culturels **sans biais social** : découvrir une œuvre à l'aveugle, noter en toute sincérité, puis comparer intelligemment avec les autres.

## Concept

- **BlindReview** : donner un avis sans savoir ce que c'est (film, musique, livre…)
- **Anti-hype** : détection des biais sociaux dans les critiques
- **Matching d'avis** : comparer son ressenti à des profils similaires
- **Recommandation humaine** : basée sur la diversité des points de vue


- **Défis ludiques** : "devine l'œuvre", "juge un classique à l'aveugle"

---

## 🛠️ Stack technique

### Frontend (React)
- React.js (Vite ou Create React App)
- TailwindCSS + Shadcn UI
- Axios

### Backend (FastAPI)
- FastAPI
- PostgreSQL
- Pydantic, SQLAlchemy / Tortoise ORM

### IA / NLP
- HuggingFace Transformers
- spaCy / TextBlob
- Sentence Transformers (Matching)

---

## 📂 Arborescence du projet

```
rawview/
├── frontend/           # React app
├── backend/            # FastAPI app
├── ai_engine/          # Moteur IA (analyse sentiment & biais)
├── data/               # Œuvres anonymisées
├── docs/               # Présentation, maquettes
├── .env                # Variables d’environnement
├── docker-compose.yml  # Déploiement fullstack
└── README.md
```

---

## 🛫 Lancement local

### Frontend
```bash
cd frontend
npm install
npm start
```

### Backend
```bash
cd backend
source venv/bin/activate  # ou .\venv\Scripts\activate sur Windows
uvicorn app.main:app --reload
```

---

## 📚 API disponible

| Méthode | URL                  | Description                        |
|--------:|----------------------|------------------------------------|
| POST    | `/avis/`             | Envoie un avis                     |
| GET     | `/oeuvre/aleatoire`  | Récupère une œuvre masquée         |
| GET     | `/avis/summary/{id}` | Résume les avis pour une œuvre     |

---

## 👤 Auteur
**Yani Mohellebi**  
Site : [www.yanimohellebi.tech](https://www.yanimohellebi.tech)  
Email : yanimohellebi@gmail.com

