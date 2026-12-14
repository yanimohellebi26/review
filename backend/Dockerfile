# Image de l'API. Contexte de build : la racine du dépôt (voir docker-compose.yml),
# pour embarquer aussi le moteur `ai_engine/` et le catalogue `data/`.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/srv/rawview

WORKDIR /srv/rawview/backend

COPY backend/requirements.txt ./requirements.txt
RUN pip install -r requirements.txt

# Même arborescence que le dépôt : backend/app, ai_engine, data.
COPY ai_engine /srv/rawview/ai_engine
COPY data /srv/rawview/data
COPY backend/app ./app

RUN useradd --create-home --uid 1000 rawview && chown -R rawview /srv/rawview
USER rawview

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
