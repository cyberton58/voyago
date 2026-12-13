# Voyago

**Explore more. Spend smarter.** A Django REST API and responsive HTML/CSS/JavaScript travel planner for destination discovery, trip budgets, saved trips, favorites, and locally managed sample fares.

## Get started

Requires Python 3.10+. Local development uses SQLite by default. Set `DATABASE_URL` only when you have configured a PostgreSQL database.

```powershell
Set-Location "$HOME\Documents\Codex\2026-12-12\hello"
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe manage.py migrate --run-syncdb
.\.venv\Scripts\python.exe manage.py seed_destinations
.\.venv\Scripts\python.exe manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). API documentation is at `/api/docs/`; the schema is at `/api/schema/`. Create an admin with `.\.venv\Scripts\python.exe manage.py createsuperuser` for `/admin/`.

## What works

- Separate public landing and authenticated dashboard experiences, registration/login, post-registration preference onboarding, personalized recommendations, profile editing, trip planning, budget estimates, destination catalog, sample flight finder, saved trips, and favorites.
- World destination catalog with 242 capital-based country/territory entries, including the commonly counted 195 states and additional ISO 3166-1 territories. Reference names/capitals come from [staticdata.dev's country dataset](https://staticdata.dev/v1/countries.json). `seed_destinations` loads this offline fixture safely more than once; each country is searchable and available in the trip, flight, and preference selectors.
- API endpoints include `POST /api/auth/register/`, `POST /api/auth/token/`, `POST /api/auth/token/refresh/`, `POST /api/auth/logout/`, `POST /api/auth/session/`, `GET/PATCH /api/profile/`, `GET/POST/PATCH /api/preferences/`, `GET /api/recommendations/`, `GET /api/dashboard/`, `GET /api/destinations/`, CRUD `/api/trips/`, `GET /api/budgets/`, `POST /api/budgets/estimate/`, `GET /api/flights/`, and CRUD `/api/favorites/`.
- Private APIs require JWTs and scope trips, preferences, budgets, favorites, and recommendations to the authenticated account. A Django session established at JWT login protects dashboard/onboarding HTML routes and redirects authenticated users away from `/`. JWT access/refresh state is retained across reloads; logout clears the session and browser tokens.
- Destination imagery is provided by Unsplash image URLs. Flight results are local database records; no live airfare provider is configured.

## Budget assumptions

Flight prices are per traveler. Destination daily costs represent the combined per-person daily baseline and are divided into accommodation (48%), food (25%), local transport (12%), and activities (15%). Style multipliers widen or reduce the range. The current model treats the daily lodging share per traveler for easier estimation and is a planning estimate, not a quote. Currency is USD. Add destinations with `py manage.py seed_destinations` or through Django admin.

## PostgreSQL and deployment

This repository includes a Render Blueprint (`render.yaml`) for a Django web service and PostgreSQL database. In Render, create a Blueprint Instance from this repository and apply the `voyago` service/database. The build script installs dependencies, collects static files, applies migrations, and seeds destinations. Render generates `SECRET_KEY` and supplies `DATABASE_URL`; the app trusts its assigned Render hostname for hosts and CSRF. WhiteNoise serves collected static assets. Never commit `.env` or production secrets.

## Project layout

`accounts/`, `destinations/`, `trips/`, `budgets/`, `flights/`, and `favorites/` are separated Django apps. Calculation rules live in `budgets/service.py`; guest, dashboard, and onboarding templates use separate vanilla-JS entry points and styles in `templates/` and `static/`.

## Known scope

The initial version uses JWT in browser local storage and a local flight catalog. For a production public deployment, review the token storage and refresh strategy for the target threat model, configure CORS/CSRF and secure cookie policies as appropriate, and integrate a contracted flight supplier. The supplied destination photos require network access to Unsplash.
