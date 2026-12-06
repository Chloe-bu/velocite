FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 1. Dépendances (couche mise en cache tant que requirements.txt ne change pas)
COPY requirements.txt .
RUN pip install -r requirements.txt

# 2. Code, données, paramètres
COPY params.yaml VERSION run.sh ./
COPY data/raw data/raw
COPY src src
COPY app app

# 3. Entraînement reproductible dans l'image (graines fixées) + porte de qualité :
#    si le modèle est sous les seuils, la construction de l'image échoue.
RUN bash run.sh

# 4. Le service ne tourne pas en root (bonus « image non-root »)
RUN useradd --create-home --uid 1000 velocite && chown -R velocite:velocite /app
USER velocite

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
