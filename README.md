# Mwongozo Smart

Mwongozo Smart is a Tanzanian admission guidance platform built to help students move from exam results to real programme choices with less confusion and more confidence.

It combines four things in one place:

- a TCU-style admission recommendation engine
- NECTA result lookup and normalization for CSEE and ACSEE
- HESLB loan guidance and demo tracking
- a bilingual assistant called SAM for quick support

The result is a single web app that tells the whole education journey story: from school results, to programme fit, to loan preparation, to saved recommendations and admin oversight.

## What This Project Does

The app is designed around the real decisions Tanzanian students make:

- "Which programmes can I apply for?"
- "How do my A-Level or O-Level results translate into eligibility?"
- "What should I prepare for HESLB and OLAS?"
- "Which universities and colleges currently offer these programmes?"
- "How do I keep track of saved recommendations and user activity?"

Mwongozo Smart answers those questions through a fast API, a polished frontend, and a large local catalog of institutions and programmes.

## Core Features

- Admission recommendations for A-Level, O-Level, and equivalent routes
- Eligibility checks based on TCU-style rules and point calculations
- Ranked programme suggestions with confidence bands and review candidates
- A-Level combination hints such as PCB, PCM, CBG, CBN, and more
- NECTA lookup flows for CSEE and ACSEE
- Automatic routing between NECTA and archived sources for older exam years
- Live institution and programme directory
- HESLB loan guidance with preparation steps, official links, and demo tracking
- SAM assistant chat with optional OpenRouter integration
- Authentication, saved programmes, and saved recommendation history
- Admin dashboard with user CRUD and catalogue analytics

## Story Of The App

This project is not just a calculator. It is an end-to-end student guidance workspace.

The homepage introduces Mwongozo Smart as a navigation layer for higher education in Tanzania. A student can enter results manually, pull results from NECTA-based lookup flows, browse institutions, inspect programme eligibility, save useful recommendations, and switch into loan guidance when the next step becomes financing.

Behind the scenes, the app:

- loads a structured programme catalogue
- evaluates student results against admission rules
- ranks eligible programmes using rule-based logic plus heuristic scoring
- stores user sessions, saved programmes, and saved recommendation bundles
- exposes an admin panel for oversight and CRUD operations

The tone of the product is deliberately supportive and practical. The goal is to make the journey feel guided instead of technical.

## Tech Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- Uvicorn
- SQLite for local auth/storage fallback
- MySQL support for catalogue/auth persistence when configured
- BeautifulSoup4 and httpx for external result and programme lookups
- Vanilla frontend JavaScript, HTML, and CSS

## Repository Layout

- `backend/` - FastAPI app, routes, templates, and static assets
- `mwongozo_smart/` - core recommendation engine, data, services, and exam lookup logic
- `data/` - guidebook and local data assets
- `migrations/` - SQL migrations for MySQL-backed storage
- `scripts/` - helper scripts for content generation, imports, and maintenance
- `tests/` - automated tests for recommendations, auth, admin, exam lookup, and loan flows
- `docs/` - supporting documentation and figures

## Main User Flows

### 1. Student admission guidance

Students can enter:

- pathway: `a_level`, `o_level`, or `equivalent`
- A-Level subject grades
- O-Level subject grades
- preferred regions
- preferred institutions
- combination code
- optional notes and exam metadata

The engine then:

- checks entry eligibility
- scores eligible programmes
- returns ranked recommendations
- exposes review candidates when the match is borderline
- suggests A-Level combinations when relevant

### 2. Result lookup

The app supports result lookup endpoints that convert NECTA result records into the same recommendation format used by manual entry.

It supports:

- CSEE lookup
- ACSEE lookup
- automatic source selection for historical records
- recommendation bundles after lookup

### 3. Loan guidance

Mwongozo Smart includes a practical HESLB support area that explains:

- what to prepare
- which official sites matter
- what OLAS is used for
- what common mistakes to avoid
- how demo loan tracking works in the UI

Important: this module is guidance and simulation, not an official HESLB submission system.

### 4. Admin oversight

The admin panel provides:

- dashboard metrics
- user management CRUD
- recent activity and trend views
- catalogue summaries

## Key API Endpoints

- `GET /` - main frontend
- `GET /health` - health check
- `GET /meta` - catalogue and system stats
- `GET /programmes` - public programme list
- `POST /recommend` - main recommendation API
- `POST /recommend/grouped` - grouped recommendations
- `POST /student/lookup` - NECTA CSEE lookup
- `POST /student/results/lookup` - unified CSEE/ACSEE lookup
- `POST /student/results/recommend` - unified lookup plus recommendations
- `GET /loan/guidance` - loan guidance payload
- `POST /loan/track` - loan tracking dashboard payload
- `GET /institutions` - institution directory
- `GET /institutions/live-summaries` - cached live programme summaries
- `GET /admin` - admin dashboard
- `GET /auth/login` - student login page
- `GET /auth/admin/login` - admin login page

## Getting Started

### 1. Create and activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

For development and tests:

```powershell
pip install -r requirements-dev.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and set your values.

```env
OPENROUTER_API_KEY=
OPENROUTER_MODEL=google/gemini-2.0-flash-001
OPENROUTER_HTTP_REFERER=https://mwongozo-smart.local
OPENROUTER_APP_TITLE=MWONGOZO SMART
```

Optional environment and database settings may also be defined in the project services layer, depending on your deployment.

### 4. Run the app

```powershell
uvicorn main:app --reload
```

Then open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/auth/login`
- `http://127.0.0.1:8000/auth/admin/login`
- `http://127.0.0.1:8000/admin`

## Admin Panel Credentials

In this workspace, the local auth store already contains the seeded demo admin account:

- Email: `admin@mwongozo.test`
- Password: `AdminMwongozo2026!`

Admin login route:

- `GET /auth/admin/login`

Admin dashboard route:

- `GET /admin`

Note: these demo credentials are seeded by the auth service when the local auth store is initialized. If you reset or replace the database, the app may reseed them again only when that demo user does not already exist.

## Student Demo Credentials

The local database also includes a student demo account:

- Email: `student@mwongozo.test`
- Password: `Mwongozo2026!`

## Testing

Run the full test suite with:

```powershell
pytest
```

Some tests cover:

- recommendation engine behavior
- O-Level and A-Level rule gates
- auth and saved recommendation flows
- admin API access control
- HESLB guidance and tracker payloads
- NECTA and exam lookup parsing

## Data And Content

The project ships with a large local catalogue and supporting datasets:

- 762 programmes
- 108 institutions

The catalogue is organized by award level and category, and the recommendation engine uses it to produce ranked student matches.

## SAM Assistant

SAM is the in-app support assistant.

It can work in two modes:

- knowledge-backed fallback replies built from Mwongozo Smart content
- OpenRouter-powered replies when `OPENROUTER_API_KEY` is configured

If OpenRouter is not configured, the API returns a clear status and the rest of the app continues to work normally.

## Design Notes

- The frontend is bilingual and can switch between Swahili and English.
- The app is intentionally transparent about what is official, what is guidance, and what is demo/simulation.
- HESLB-related pages always remind the user to confirm requirements and deadlines on the official sites.
- The admin dashboard blends real catalogue/auth data with synthetic analytics so the UI stays informative even on a fresh install.

## Development Notes

- `main.py` exposes the ASGI app from `backend.app`
- `backend/app.py` wires together public pages, API routes, the admin routes, and the SAM assistant
- `mwongozo_smart/core/` contains the admission logic and ranking engine
- `mwongozo_smart/services/` contains auth, profile capture, admin analytics, and assistant support services
- `mwongozo_smart/exam_lookup/` contains NECTA and discovery workflows
- `mwongozo_smart/loan_guidance.py` and `mwongozo_smart/loan_tracking.py` power the HESLB helper area

## Suggested Next Steps

If you want, I can also:

1. turn this README into a more marketing-style version for non-technical users
2. add a compact API reference section with request/response examples
3. generate a project architecture diagram for the `docs/` folder
