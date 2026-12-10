# FitWell

**English** · [Français](README.fr.md) · [עברית](README.he.md)

[![Django CI](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml) [![CodeQL](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml)

A fitness and nutrition web app built with Django. Workouts, meals, a personal plan and progress live in one account.

<a href="https://app-fitwell.onrender.com"><img src="docs/screenshot.jpg" alt="FitWell home page" width="100%"></a>

**[Live demo → app-fitwell.onrender.com](https://app-fitwell.onrender.com)** · free server: the first visit can take up to a minute, then press Try the demo

## Overview

Most people track training in one app, food in another and motivation nowhere. FitWell puts the three in the same place. A new user answers four questions, gets a first plan, then logs workouts and daily habits. The app turns those logs into charts, levels and badges.

It is also my main Python project: server-rendered pages, a REST API and a relational data model in one Django codebase.

## Main features

- **Onboarding in 4 steps** that builds a first plan from the goal, activity level and body data.
- **Planner**: BMR (Mifflin-St Jeor), TDEE and macros, turned into a weekly training split. These are formulas, not machine learning.
- **Workout log**: sets, reps and load. Volume and duration are calculated for each session.
- **Progress**: daily log (water, sleep, mood, weight), charts, XP, levels, badges, streaks and a leaderboard.
- **Content**: recipes with macros, training programmes, a blog with comments and likes.
- **One-click demo**: each visitor gets a private temporary account with three weeks of activity.
- English and French.

## Tech stack

<p><img src="https://skillicons.dev/icons?i=py,django,postgres,sqlite,html,tailwind,js,githubactions" alt="Python, Django, PostgreSQL, SQLite, HTML, Tailwind CSS, JavaScript, GitHub Actions" height="40"></p>

| Layer | What is used |
| --- | --- |
| Back end | Python 3.11, Django 5.2, Django REST Framework, SimpleJWT, Gunicorn |
| Pages | Django templates, Tailwind CSS (CDN), Alpine.js, Chart.js |
| Database | PostgreSQL on Neon in production, SQLite locally |
| Hosting | Render (web service), WhiteNoise for static files |

## How it works

1. **Sign-up or demo.** `api/services/demo.py` (`create_demo_user`) creates a temporary account and fills it with workouts and daily logs. Expired demo accounts are purged automatically.
2. **First plan.** The onboarding form sends age, height, weight, goal and activity level. `generate_wellness_plan` (`api/services/wellness.py`) calls the nutrition rules for BMR, TDEE and macros, then the workout rules for a training split. The result is saved as a `WellnessPlan`.
3. **Daily use.** Each set the user logs becomes an `ExerciseSet` row. After each save, `api/services/gamification.py` checks badges and streaks.
4. **Dashboards.** Django views read the data with the ORM and pass it to the templates. Chart.js draws the charts in the browser.

The same data is available through a JSON API (`/api/…`) with JWT authentication: workouts, plans, recipes, articles and comments.

## Architecture

```
backend/
├── config/            settings, URLs, WSGI
├── web/               server-rendered website (templates, session login, static files)
└── api/
    ├── models/        users, workouts, plans, nutrition, shop, badges, content
    ├── views/         DRF viewsets (auth, users, workouts, wellness, content)
    └── services/      business rules shared by the website and the API
```

The business rules live in `api/services`, so the website and the API give the same results.

## Getting started

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # SECRET_KEY; DATABASE_URL is optional (SQLite by default)
python manage.py migrate
python manage.py runserver      # http://localhost:8000
```

## Testing

```bash
cd backend
python manage.py test api web
```

73 tests cover the API, the main web pages, the demo accounts and the protection of default accounts. GitHub Actions runs them on every push, and CodeQL scans the Python and JavaScript code.

## Project status

**Working application, deployed.** It started as one of my first full-stack projects. The 2026 versions (security fixes, demo accounts, tests, Django 5.2) were made with the help of AI coding assistants; I review, test and deploy every change.

Known limits: the planner is not medical advice, payments in the shop are simulated, Tailwind is loaded from a CDN, and the free server sleeps when idle.

## Live demo

**https://app-fitwell.onrender.com** — click **Try the demo, no sign-up**. The first visit can take up to a minute while the free server wakes up.

MIT licence (see `LICENSE`).
