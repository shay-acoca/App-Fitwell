#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python manage.py compilemessages
python manage.py collectstatic --noinput --clear --verbosity 2

# One-off move from the expiring free Render Postgres to Neon (free, no expiry).
# Runs only while NEON_DATABASE_URL is set and DATABASE_URL still points
# elsewhere. If the copy fails, the Neon database is seeded from scratch below.
if [ -n "${NEON_DATABASE_URL:-}" ] && [ "${DATABASE_URL:-}" != "$NEON_DATABASE_URL" ]; then
  python manage.py migrate --noinput
  python manage.py dumpdata --natural-foreign --natural-primary \
    --exclude contenttypes --exclude auth.permission --exclude admin.logentry \
    --exclude sessions --output /tmp/fitwell-data.json
  export DATABASE_URL="$NEON_DATABASE_URL"
  python manage.py migrate --noinput
  python manage.py loaddata /tmp/fitwell-data.json \
    || echo "Data copy to Neon failed: the new database will be seeded instead."
fi

python manage.py migrate
python manage.py createcachetable

python manage.py seed_db || true
python manage.py seed_exercises || true
python manage.py seed_blog || true
python manage.py seed_blog_extra || true
python manage.py seed_badges || true
python manage.py seed_recipes || true
python manage.py seed_programs || true
python manage.py seed_shop || true
python manage.py sync_content || true

# Lock any account still using a password published in the repository,
# then delete demo accounts older than 24 hours.
python manage.py secure_defaults
python manage.py purge_demo_users || true
