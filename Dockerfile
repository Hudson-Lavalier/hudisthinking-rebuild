FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

# Install system dependencies if required for Pillow / image processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libjpeg-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run collectstatic for whitenoise production asset serving, migrate, seed articles and admin
RUN python manage.py collectstatic --noinput && \
    python manage.py migrate --noinput && \
    python seed_verbatim_articles.py && \
    python seed_essays.py && \
    python seed_projects.py && \
    python seed_legal_pages.py && \
    python seed_about.py && \
    python seed_seo.py && \
    python ensure_admin.py

EXPOSE 8080

RUN chmod +x entrypoint.sh

CMD ["./entrypoint.sh"]
