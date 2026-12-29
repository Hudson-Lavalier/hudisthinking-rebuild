#!/bin/sh
set -e

# Run migrations, seed baselines, and ensure superuser credentials exist on every container boot
python manage.py migrate --noinput
python seed_essays.py
python seed_projects.py
python seed_legal_pages.py
python seed_about.py
python seed_seo.py
python ensure_admin.py

exec gunicorn --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 0 config.wsgi:application
