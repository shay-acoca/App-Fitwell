# FitWell — production image (Django + gunicorn + WhiteNoise)
# Build:  docker build -t fitwell ./backend
# Run:    see docker-compose.yml at the repository root

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# gettext: compilemessages (FR/EN translations); libpq5: PostgreSQL client library
RUN apt-get update \
 && apt-get install -y --no-install-recommends gettext libpq5 \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependencies first, so code changes don't reinstall them
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Build-time only values: collectstatic needs settings to load. They are not
# kept in the image's runtime environment.
RUN SECRET_KEY=build-only-not-a-secret DEBUG=False SECURE_SSL=False \
    python manage.py compilemessages \
 && SECRET_KEY=build-only-not-a-secret DEBUG=False SECURE_SSL=False \
    python manage.py collectstatic --noinput

# Run as an unprivileged user
RUN useradd --create-home --uid 1000 fitwell \
 && mkdir -p /app/media \
 && chown -R fitwell:fitwell /app
USER fitwell

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz/', timeout=4).status == 200 else 1)"

ENTRYPOINT ["./docker-entrypoint.sh"]
