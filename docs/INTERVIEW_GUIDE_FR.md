# FitWell — Guide d'entretien (pour moi)

À relire avant un entretien. Je dois pouvoir expliquer chaque point avec mes mots. Les chemins indiqués sont relatifs au dossier `backend/`.

## Qui a fait quoi

| Période | Travail | Comment |
|---|---|---|
| 2025 – 2026 | Application Django : programmes, exercices, nutrition, boutique, agenda, tableau de bord, anglais et français | Écrite par moi après la formation HackerU |
| Déc. 2026 | Corrections de sécurité, démo privée en un clic, tests, passage de la base sur Neon (PostgreSQL gratuit) | Avec un assistant IA (Claude), relu par moi |

## Présentation en 30 secondes

« FitWell est une plateforme sport et bien-être en Django : programmes d'entraînement, bibliothèque d'exercices, recettes, boutique, agenda et tableau de bord personnel, en anglais et en français. Un recruteur peut cliquer sur « Try the demo » : il reçoit un compte privé déjà rempli avec trois semaines d'activité, supprimé après 24 heures. »

## Présentation en 2 minutes

Ajouter :
- **Rendu côté serveur** : des templates Django (`web/templates/`) avec Tailwind, plus une API REST (`api/`) pour les données.
- **La démo** : `api/services/demo.py` crée un utilisateur avec une adresse `@demo.fitwell.local`, et les comptes de plus de 24 h sont supprimés (`purge_expired_demo_users`). Chaque visiteur a son propre compte : personne ne peut casser la démo des autres.
- **La base de données** : PostgreSQL sur Neon, gratuit. J'ai déplacé les données avant l'expiration de la base gratuite de Render, avec `dumpdata` / `loaddata` dans `build.sh`.
- **Les tests** : 73 tests Django (vues, formulaires, parcours, agenda, démo, API).

## Présentation technique en 5 minutes

1. **Démo** : accueil → « Try the demo » → tableau de bord → programme → exercice → statistiques → planning.
2. **Structure** : deux applications Django. `api/` contient les modèles (`api/models/` : program, workout, nutrition, shop, user…), les services et l'API REST. `web/` contient les vues HTML (`web/views/` : dashboard, program, planner, shop…) et les templates.
3. **Base de données** : `config/settings.py` lit l'URL de la base avec `dj_database_url` ; en local, SQLite.
4. **Communication** : le navigateur reçoit des pages HTML rendues par Django ; les formulaires utilisent le jeton CSRF.
5. **Déploiement** : Render (service web gratuit, qui s'endort après 15 minutes) ; `build.sh` installe, compile les traductions, collecte les fichiers statiques et applique les migrations.

## Points clés

- **Authentification** : le système de comptes de Django (sessions, mots de passe hachés). Vue de démo : `web/views/auth.py` (`demo_login`).
- **Protection des données** : HTTPS forcé en production, HSTS, cookies sécurisés, origines CSRF de confiance (`config/settings.py`). Un utilisateur ne voit que ses propres données.
- **Erreurs** : pages d'erreur Django, validation par les formulaires (`web/tests/test_forms.py`).
- **Traductions** : fichiers `locale/en` et `locale/fr` ; URL préfixées par la langue (`/en/`, `/fr/`).

## Ce que j'ai appris

- Le modèle Django complet : modèles, migrations, vues, templates, formulaires, administration.
- Concevoir une démo sûre pour des visiteurs inconnus.
- Déplacer une base de production sans perdre de données.

## Difficultés

- La base PostgreSQL gratuite de Render expire après 30 jours : migration vers Neon avec une copie unique des données.
- Pendant l'import des données, les signaux sur l'utilisateur créaient des statistiques en double : ils ignorent maintenant les chargements bruts (`raw`), voir `api/models/gamification.py`.

## Ce que je pourrais améliorer

Des graphiques de progression plus riches, une meilleure expérience mobile pour le planning, des photos libres de droits plus cohérentes et des tests de bout en bout dans le navigateur.

## Questions probables

**Pourquoi Django ?** Pour apprendre un framework complet côté serveur, avec l'administration, les migrations et les formulaires inclus.

**Comment fonctionne la démo ?** Un clic crée un compte privé rempli de données fictives ; il est supprimé après 24 heures. Code : `api/services/demo.py`, tests : `web/tests/test_demo.py`.

**Où sont les données ?** Dans PostgreSQL sur Neon (plan gratuit). Le mot de passe de la base est dans les variables d'environnement de Render, jamais dans le code.

**Les données de la démo sont-elles réelles ?** Non, ce sont des données fictives générées pour le compte de démonstration.

**Qu'est-ce que tu as fait toi ?** L'application elle-même. Les corrections de sécurité, la démo et la migration de base ont été faites avec un assistant IA, et je les ai relues et testées.
