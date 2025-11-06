# Simple Dockerfile pour exécuter un script de scraping Python (scraper.py)
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copier et installer les dépendances (si pas de requirements.txt, supprimez ces lignes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code
COPY . .


# Commande par défaut — modifiez scraper.py si votre script a un autre nom
CMD ["python", "test.py"]
