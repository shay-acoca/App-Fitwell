#!/bin/sh
# Container start: apply migrations, then hand over to gunicorn (PID 1).
set -e

python manage.py migrate --noinput
python manage.py createcachetable

if [ "${SEED_DEMO_DATA:-false}" = "true" ]; then
  # Optional demo content for a fresh local database (same commands as build.sh on Render).
  for cmd in seed_db seed_exercises seed_blog seed_blog_extra seed_badges seed_recipes seed_programs seed_shop sync_content; do
    python manage.py "$cmd" || echo "warning: $cmd failed"
  done
fi
python manage.py secure_defaults

exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-3}" \
  --timeout "${GUNICORN_TIMEOUT:-60}" \
  --access-logfile - \
  --forwarded-allow-ips "*"
