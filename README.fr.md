# FitWell

[English](README.md) · **Français** · [עברית](README.he.md)

[![Django CI](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml) [![CodeQL](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml)

Une application web de sport et de nutrition construite avec Django. Entraînements, repas, programme personnel et progression dans un seul compte.

<a href="https://app-fitwell.onrender.com"><img src="docs/screenshot.jpg" alt="Page d'accueil de FitWell" width="100%"></a>

**[Démo en ligne → app-fitwell.onrender.com](https://app-fitwell.onrender.com)** · serveur gratuit : la première visite peut prendre une minute, puis « Essayer la démo »

## Présentation

On suit souvent le sport dans une application, l'alimentation dans une autre, et la motivation nulle part. FitWell réunit les trois. Un nouvel utilisateur répond à quatre questions, reçoit un premier programme, puis enregistre ses séances et ses habitudes. L'application en tire des graphiques, des niveaux et des badges.

C'est aussi mon principal projet Python : pages rendues par le serveur, API REST et modèle de données relationnel dans le même code Django.

## Fonctionnalités principales

- **Inscription en 4 étapes** qui crée un premier programme à partir de l'objectif, du niveau d'activité et des mesures.
- **Planificateur** : métabolisme de base (Mifflin-St Jeor), dépense journalière et macros, transformés en programme d'entraînement hebdomadaire. Ce sont des formules, pas de l'apprentissage automatique.
- **Journal d'entraînement** : séries, répétitions et charge. Le volume et la durée de chaque séance sont calculés.
- **Progression** : suivi quotidien (eau, sommeil, humeur, poids), graphiques, XP, niveaux, badges, séries de jours et classement.
- **Contenus** : recettes avec macros, programmes, blog avec commentaires et likes.
- **Démo en un clic** : chaque visiteur reçoit un compte temporaire privé avec trois semaines d'activité.
- Anglais et français.

## Technologies

<p><img src="https://skillicons.dev/icons?i=py,django,postgres,sqlite,html,tailwind,js,githubactions" alt="Python, Django, PostgreSQL, SQLite, HTML, Tailwind CSS, JavaScript, GitHub Actions" height="40"></p>

| Partie | Technologies |
| --- | --- |
| Back-end | Python 3.11, Django 5.2, Django REST Framework, SimpleJWT, Gunicorn |
| Pages | Templates Django, Tailwind CSS (CDN), Alpine.js, Chart.js |
| Base de données | PostgreSQL sur Neon en production, SQLite en local |
| Hébergement | Render (service web), WhiteNoise pour les fichiers statiques |

## Fonctionnement

1. **Inscription ou démo.** `api/services/demo.py` (`create_demo_user`) crée un compte temporaire et le remplit de séances et de suivis quotidiens. Les comptes de démo expirés sont supprimés automatiquement.
2. **Premier programme.** Le formulaire d'accueil envoie l'âge, la taille, le poids, l'objectif et le niveau d'activité. `generate_wellness_plan` (`api/services/wellness.py`) appelle les règles de nutrition (métabolisme, dépense, macros), puis les règles d'entraînement. Le résultat est enregistré dans un `WellnessPlan`.
3. **Usage quotidien.** Chaque série enregistrée devient une ligne `ExerciseSet`. Après chaque enregistrement, `api/services/gamification.py` vérifie les badges et les séries de jours.
4. **Tableaux de bord.** Les vues Django lisent les données avec l'ORM et les passent aux templates. Chart.js dessine les graphiques dans le navigateur.

Les mêmes données sont disponibles via une API JSON (`/api/…`) avec authentification JWT : séances, programmes, recettes, articles et commentaires.

## Architecture

```
backend/
├── config/            réglages, URLs, WSGI
├── web/               site rendu par le serveur (templates, connexion par session, fichiers statiques)
└── api/
    ├── models/        utilisateurs, séances, programmes, nutrition, boutique, badges, contenus
    ├── views/         viewsets DRF (auth, utilisateurs, séances, bien-être, contenus)
    └── services/      règles métier partagées par le site et l'API
```

Les règles métier sont dans `api/services` : le site et l'API donnent donc les mêmes résultats.

## Lancer le projet

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # SECRET_KEY ; DATABASE_URL est facultatif (SQLite par défaut)
python manage.py migrate
python manage.py runserver      # http://localhost:8000
```

### Avec Docker (Django + PostgreSQL 16)

```bash
cp .env.docker.example .env     # renseigner SECRET_KEY et POSTGRES_PASSWORD
docker compose up --build       # http://localhost:8000 · doc API : /swagger/ · santé : /healthz/
```

L'image lance gunicorn avec un utilisateur non-root, applique les migrations au démarrage et charge le contenu de démo. Cette pile sert du HTTP simple pour un usage local uniquement (`SECURE_SSL=False`) ; la production garde HTTPS, HSTS et les cookies sécurisés.

## Tests

```bash
cd backend
python manage.py test api web
```

90 tests couvrent l'API, les principales pages, les comptes de démo et la protection des comptes par défaut. GitHub Actions les lance à chaque push, et CodeQL analyse le code Python et JavaScript.

## État du projet

**Application fonctionnelle, en ligne.** C'est l'un de mes premiers projets full stack. Les versions de 2026 (corrections de sécurité, comptes de démo, tests, Django 5.2) ont été réalisées avec l'aide d'assistants de code IA ; je relis, je teste et je déploie chaque changement.

Limites connues : le planificateur n'est pas un avis médical, les paiements de la boutique sont simulés, Tailwind est chargé depuis un CDN, et le serveur gratuit se met en veille.

## Démo en ligne

**https://app-fitwell.onrender.com** — cliquez sur **Try the demo, no sign-up**. La première visite peut prendre jusqu'à une minute, le temps que le serveur gratuit se réveille.

Licence MIT (voir `LICENSE`).
