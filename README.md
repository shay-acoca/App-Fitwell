# FitWell

**English** · [Français](README.fr.md) · [עברית](README.he.md)

[![Django CI](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml) [![CodeQL](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml)

A fitness and wellness web app built with Django: workouts, nutrition, a personal plan and progress tracking in one account.

**Live demo:** https://app-fitwell.onrender.com (free server: the first visit can take up to a minute). Click **Try the demo, no sign-up**: you get your own temporary account, already filled with three weeks of activity.

## Why I built it

Workouts, food and motivation usually live in three different apps; FitWell puts them in one account. On the technical side, it puts server-rendered pages, a REST API and a relational data model in the same Django codebase.

## Main features

- **Onboarding in 4 steps** that creates a first plan from the user's goal, activity level and body data.
- **Rule-based planner**: BMR (Mifflin-St Jeor), TDEE and macros, turned into a weekly plan. These are formulas, not machine learning.
- **Workout tracking**: sets, reps and load, with session volume and duration calculated automatically.
- **Progress**: daily log (water, sleep, mood, weight), six charts, XP, levels, 20 badges, streaks and a leaderboard.
- **Content**: recipes with macros, training programmes, a blog with comments and likes, favourites with notes.
- **Shop with a demo checkout**: no real payment.
- English and French.

## Stack

Python 3.11, Django 5.2, Django REST Framework (SimpleJWT), PostgreSQL in production (Neon), SQLite locally, Gunicorn, WhiteNoise, Django templates, Chart.js, GitHub Actions, Render.

## How it works

- `backend/web`: the server-rendered website (Django templates, session login).
- `backend/api/views`: the REST API (DRF viewsets, JWT).
- `backend/api/services`: the planner, scoring and gamification logic, shared by both.
- `backend/api/models`: users, workouts, programmes, plans, nutrition, shop, badges and content.

## Run it locally

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # SECRET_KEY; DATABASE_URL is optional (SQLite by default)
python manage.py migrate
python manage.py runserver      # http://localhost:8000
```

## Tests

```bash
cd backend
python manage.py test api web
```

The 73 tests cover the API, the main web flows, demo accounts and the protection of default accounts. They run on every push, along with CodeQL.

## Security notes

- In production, the app refuses to start without `SECRET_KEY`.
- There is no default administrator: the admin account exists only if `ADMIN_PASSWORD` is set, and accounts still using a password published in this repository are disabled at every deploy.
- Each demo visitor gets their own temporary account. Demo accounts cannot post public comments.

## Known limitations

- The planner uses formulas and rules, not a trained model, and it is not medical advice.
- Payments are simulated.
- Tailwind CSS is loaded from a CDN instead of a compiled build.
- The free server sleeps when idle.

## How I worked

FitWell started as one of my first full-stack projects. Its recent versions (security fixes, the demo accounts, tests, the Django 5.2 upgrade) were made with AI coding assistants (Claude). I review, test and deploy every change.

MIT licence (see `LICENSE`).
