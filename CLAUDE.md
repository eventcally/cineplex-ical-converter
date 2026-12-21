# CLAUDE.md

Guidance for Claude when working in this repository.

> This is the primary agent instruction file. [`AGENTS.md`](AGENTS.md) supplements it with
> the day-to-day workflow (lint order, tests, frontend). Slash commands live in
> `.claude/commands/` (`/prime`, `/pr`, `/merge`, `/release`); skills in `.claude/skills/`
> (`dependabot-alerts`: fix the open Dependabot security alerts by hand).

## Project Overview

**Cineplex ical converter** turns the programme of a Cineplex cinema into an iCalendar
feed: one all-day event "Kinoprogramm" per day, listing every movie with its showtimes.
A small Vue page lets a visitor pick a city, preview the programme and copy the feed URL.
It is a sibling of [EventCally](https://github.com/eventcally/eventcally) and follows its
conventions (uv, BFF channel, Vue 3 frontend, CI), without the database, DDD layers,
Celery or i18n: there is no state at all.

## Tech Stack

- **Runtime**: Python 3.12 (`.python-version`); deps in `pyproject.toml` + `uv.lock`, managed by uv; venv in `.venv/`
- **Web**: Flask 3, gunicorn
- **Data source**: kino.de page + Ströer JSON API via `requests` / BeautifulSoup (see Pitfalls)
- **Feed**: icalendar
- **BFF**: pydantic models, OpenAPI 3.1 generated from them
- **Frontend**: Vue 3 + TypeScript + Vite, Bootstrap 5 CSS, openapi-fetch; Vitest
- **Tests**: pytest, requests-mock, coverage (100% gate in CI)
- **Lint/format**: isort, black, flake8, pre-commit

## Commands

```bash
# Setup
uv sync                                        # creates .venv with runtime + dev deps
npm ci --prefix frontend

# Run locally (port 5003, see .flaskenv); no environment variables needed
npm run build --prefix frontend                # once, or use the Vite dev server (AGENTS.md)
uv run flask run

# Test
uv run pytest --cov=project                    # no services, the source is mocked
npm test --prefix frontend

# Lint / format — order matters, run before commit
uv run isort . && uv run black . && uv run flake8
# equivalently:
uv run pre-commit run --all-files
```

## Structure

```
project/
  factory.py                 create_app(): config, proxy handling, logging, channels
  services/program.py        fetches and shapes the programme (the only business logic)
  presentation/
    web/                     views.py (feed + shell), ical.py, vite.py, boot.py, templates/
    bff/                     routing.py (bff_route), openapi.py, schemas.py, program.py
frontend/                    Vite project; entry src/apps/public/main.ts
tests/unit/                  mirrors project/
```

`web` and `bff` must not import each other; both use `project/services`.

## URLs

- `GET /ical?city=<slug>` — the feed (`text/calendar`). `city` defaults to `goslar`.
- `GET /` — the Vue page for browsers, **the feed for everything else**: `/` and
  `/?city=<slug>` were the feed URLs before the frontend existed and calendar clients are
  subscribed to them. `index()` answers the feed when `city` is in the query or the request
  does not explicitly accept `text/html` (`*/*` alone does not count).
- `GET /bff/program?city=<slug>` — view-shaped JSON for the page, including `ical_url`.

## Patterns

- **BFF routes** are declared with `bff_route(...)` (`project/presentation/bff/routing.py`)
  with pydantic query/body/response models; the route module is imported at the bottom of
  `bff/__init__.py`. Errors are JSON (`ErrorResponse`): 422 validation, 404 unknown cinema,
  502 source failure.
- **Service errors**: `InvalidCityError`, `CinemaNotFoundError`, `UpstreamError`
  (`services/program.py`). Each channel maps them to its own answer (web: `abort`, bff:
  error handlers). Never let a source failure surface as a 500.
- **City slugs** are validated against `CITY_PATTERN` before they are put into the source
  URL; keep every new input path going through `normalize_city` or `ProgramParams`.
- **Frontend**: one Vite entry per area in `src/apps/<area>/main.ts`, registered in
  `vite.config.ts` and `project/presentation/web/vite.py:ENTRIES`. The build lands in
  `project/presentation/web/static/dist/` (gitignored); the Jinja global `vite_entry(name)`
  renders its tags (or the dev server's when `VITE_DEV_SERVER_URL` is set). The shell
  (`templates/shell.html`) hands the app its boot JSON (`#boot`). The UI is German.
- **Tests mirror the source tree** (`project/services/program.py` →
  `tests/unit/services/test_program.py`); the `cinema` fixture in `tests/conftest.py` mocks
  the source for `goslar`. Vue specs sit next to their component (`*.spec.ts`).

## Pitfalls

- **cineplex.de cannot be scraped**: it answers headless requests with a Cloudflare
  challenge on every path. The data comes from kino.de, which mirrors Cineplex showtimes:
  the cinema page (`/kinoprogramm/stadt/<city>/kino/cineplex-<city>/`) carries Ströer's
  cinema id in `data-cinema-id`, and `kntkapi.apps.stroeermb.de/api/cinema/<id>/` returns
  movies and showtimes (UTC). The `cineplex-<city>` slug pattern is only verified for Goslar.
- **The feed is a wire contract.** Calendar clients match events by UID
  (`<programme url>#<date>`) and need `DTSTART;VALUE=DATE` for all-day events. icalendar
  drops `VALUE=DATE` when given a `vDate` instead of a `date`; `test_ical.py` guards it.
  After touching `ical.py` or upgrading icalendar, compare the output with the previous one.
- After changing BFF pydantic models regenerate `frontend/openapi.json` and
  `frontend/src/api/schema.d.ts`
  (`uv run python -m project.presentation.bff.openapi > frontend/openapi.json && npm run gen:api --prefix frontend`)
  and commit both; never hand-edit `schema.d.ts`. pytest and CI check the drift.
- The page keeps its city in the URL hash (`/#goslar`), not in `?city=`: that query makes
  `/` answer the feed.
- Never hand-edit `uv.lock`: use `uv add <pkg>` / `uv add --dev <pkg>` /
  `uv lock --upgrade-package <pkg>`. CI and Docker run `uv sync --locked`, so commit
  `uv.lock` together with `pyproject.toml`.
- `frontend/.npmrc` sets `legacy-peer-deps=true`; without it `npm install` crashes in npm's
  peer resolution.
- Dependabot (`.github/dependabot.yml`) bumps image tags, actions, `uv.lock` and the npm
  lock, but not the setup-node `node-version`, the setup-uv `version`, the uv `COPY --from`
  tag or `.pre-commit-config.yaml`. black/isort/flake8 are pinned in `pyproject.toml` in
  lockstep with `.pre-commit-config.yaml`; bump both together by hand.
- Releases go through `.scripts/release.sh` (`/release`): the `v*` tag triggers
  `docker-build-push.yml`, which pushes `eventcally/cineplex-ical-converter` to Docker Hub.

## Key Files

- Wiring: `project/factory.py`, `bootstrap.py` (`FLASK_APP` in `.flaskenv`), `main.py` (gunicorn)
- Programme source: `project/services/program.py`
- Feed: `project/presentation/web/ical.py`, `project/presentation/web/views.py`
- BFF: `project/presentation/bff/{__init__,routing,schemas,program,openapi}.py`
- Frontend: `frontend/src/apps/public/App.vue`, `frontend/src/shared/api.ts`
- CI: `.github/workflows/{lint,test,frontend,docker-build,docker-build-push}.yml`
