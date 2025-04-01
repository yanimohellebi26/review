# RAWVIEW – Redonne du sens à ton regard

RAWVIEW est une plateforme d'avis culturels **sans influence sociale**. Elle te permet de **découvrir une œuvre à l'aveugle**, de **donner ton avis personnel**, puis de **comparer ton ressenti à celui des autres** de façon intelligente et éthique.

---

## 🚀 Objectifs
- Reconnecter chacun à son **ressenti subjectif**
- Détecter les **biais sociaux** dans les critiques (effet de mode, hype)
- Proposer une **recommandation culturelle plus humaine**
- Encourager l’**originalité et la diversité des points de vue**

---

## 💡 Fonctionnalités principales
- **BlindReview** : test d'œuvre sans savoir ce que c'est (film, musique, livre...)
- **Soumission d'avis anonyme**
- **Affichage d'avis classés** par tonalité (positif, négatif, nuancé, minoritaire)
- **Analyse IA** de sincérité / subjectivité / influence sociale
- **Matching d'avis** et comparaison entre utilisateurs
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

