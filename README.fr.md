# FitWell

[English](README.md) · **Français** · [עברית](README.he.md)

[![Django CI](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/django.yml) [![CodeQL](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml/badge.svg)](https://github.com/shay-acoca/App-Fitwell/actions/workflows/codeql.yml)

Une application web de sport et de bien-être construite avec Django : entraînements, nutrition, plan personnel et suivi des progrès dans un seul compte.

**Démo en ligne :** https://app-fitwell.onrender.com (serveur gratuit : la première visite peut prendre jusqu'à une minute). Cliquez sur **Try the demo, no sign-up** : vous obtenez votre propre compte temporaire, déjà rempli de trois semaines d'activité.

## Pourquoi ce projet

Les entraînements, l'alimentation et la motivation vivent d'habitude dans trois applications différentes ; FitWell les réunit dans un seul compte. Côté technique, il rassemble des pages rendues côté serveur, une API REST et un modèle de données relationnel dans le même code Django.

## Fonctionnalités principales

- **Accueil en 4 étapes**, qui crée un premier plan selon l'objectif, le niveau d'activité et les données corporelles.
- **Planificateur à base de règles** : métabolisme de base (Mifflin-St Jeor), dépense totale et macros, transformés en plan hebdomadaire. Ce sont des formules, pas de l'apprentissage automatique.
- **Suivi des séances** : séries, répétitions et charge, avec calcul automatique du volume et de la durée.
- **Progression** : journal quotidien (eau, sommeil, humeur, poids), six graphiques, XP, niveaux, 20 badges, séries de jours et classement.
- **Contenus** : recettes avec macros, programmes d'entraînement, blog avec commentaires et likes, favoris avec notes.
- **Boutique avec paiement de démonstration** : aucun vrai paiement.
- Anglais et français.

## Technologies

Python 3.11, Django 5.2, Django REST Framework (SimpleJWT), PostgreSQL en production (Neon), SQLite en local, Gunicorn, WhiteNoise, templates Django, Chart.js, GitHub Actions, Render.

## Fonctionnement

- `backend/web` : le site rendu côté serveur (templates Django, connexion par session).
- `backend/api/views` : l'API REST (viewsets DRF, JWT).
- `backend/api/services` : la logique du planificateur, des scores et de la gamification, partagée par les deux.
- `backend/api/models` : utilisateurs, séances, programmes, plans, nutrition, boutique, badges et contenus.

## Lancer en local

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # SECRET_KEY ; DATABASE_URL est facultatif (SQLite par défaut)
python manage.py migrate
python manage.py runserver      # http://localhost:8000
```

## Tests

```bash
cd backend
python manage.py test api web
```

Les 73 tests couvrent l'API, les principaux parcours du site, les comptes de démo et la protection des comptes par défaut. Ils tournent à chaque push, avec CodeQL.

## Notes de sécurité

- En production, l'application refuse de démarrer sans `SECRET_KEY`.
- Il n'y a pas d'administrateur par défaut : le compte admin n'existe que si `ADMIN_PASSWORD` est défini, et les comptes qui utilisent encore un mot de passe publié dans ce dépôt sont désactivés à chaque déploiement.
- Chaque visiteur de la démo reçoit son propre compte temporaire. Les comptes de démo ne peuvent pas publier de commentaires publics.

## Limites connues

- Le planificateur utilise des formules et des règles, pas un modèle entraîné, et ce n'est pas un avis médical.
- Les paiements sont simulés.
- Tailwind CSS est chargé depuis un CDN au lieu d'une version compilée.
- Le serveur gratuit se met en veille quand personne ne l'utilise.

## Ma façon de travailler

FitWell a été l'un de mes premiers projets full stack. Ses versions récentes (corrections de sécurité, comptes de démo, tests, passage à Django 5.2) ont été faites avec des assistants de code IA (Claude). Je relis, je teste et je déploie chaque changement.

Licence MIT (voir `LICENSE`).
