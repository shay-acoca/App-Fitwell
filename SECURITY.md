# Security policy

## Supported version

Only the `main` branch and the live deployment at https://app-fitwell.onrender.com are maintained. Older branches and tags do not receive fixes.

## Reporting a vulnerability

Please do not open a public issue. Email **shayacoca20@gmail.com** with `Security: FitWell` in the subject, the affected page, route or file, the steps to reproduce and the impact you expect. I reply within 7 days, and a confirmed issue is fixed before anything is made public. This is a portfolio project: there is no bug bounty.

## Scope

The Django application, its templates and its REST API in this repository.

## Measures in place

- `SECRET_KEY` comes from the environment; production refuses to start without it, and `DEBUG` is off in production.
- `ALLOWED_HOSTS` and CORS come from the environment; CORS is closed by default in production.
- Django CSRF protection on forms, session authentication on the website, JWT (SimpleJWT) on the API.
- Demo accounts are temporary, isolated, and cannot change the default accounts (tested).
- CodeQL and the Django test suite run in CI.
