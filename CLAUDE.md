# CLAUDE.md

Guidance for Claude when working in this repository.

> This is the primary agent instruction file. [`AGENTS.md`](AGENTS.md) supplements it with
> the day-to-day workflow (lint order, tests). Slash commands live in
> `.claude/commands/` (`/prime`, `/pr`, `/merge`, `/release`); skills in `.claude/skills/`
> (`dependabot-alerts`: fix the open Dependabot security alerts by hand).

## Project Overview

**Cineplex ical converter** turns the programme of a Cineplex cinema into an iCalendar
feed: one all-day event "Kinoprogramm" per day, listing every movie with its showtimes.
It has no UI. It is a sibling of [EventCally](https://github.com/eventcally/eventcally) and
follows its conventions (uv, tests, CI), without the database, DDD layers, Celery, i18n or
frontend: there is no state at all.

## Tech Stack

- **Runtime**: Python 3.12 (`.python-version`); deps in `pyproject.toml` + `uv.lock`, managed by uv; venv in `.venv/`
- **Web**: Flask 3, gunicorn
- **Data source**: kino.de page + Ströer JSON API via `requests` / BeautifulSoup (see Pitfalls)
- **Feed**: icalendar
- **Tests**: pytest, requests-mock, coverage (100% gate in CI)
- **Lint/format**: isort, black, flake8, pre-commit

## Commands

```bash
# Setup
uv sync                                        # creates .venv with runtime + dev deps

# Run locally (port 5003, see .flaskenv); no environment variables needed
uv run flask run

# Test
uv run pytest --cov=project                    # no services, the source is mocked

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
    web/                     views.py (the feed routes), ical.py
tests/unit/                  mirrors project/
```

## URLs

- `GET /ical?city=<slug>` — the feed (`text/calendar`). `city` defaults to `goslar`.
- `GET /` and `GET /?city=<slug>` — the same feed. These were the original feed URLs and
  calendar clients are subscribed to them: they must keep answering `text/calendar`.

## Patterns

- **Service errors**: `InvalidCityError`, `CinemaNotFoundError`, `UpstreamError`
  (`services/program.py`). The web channel maps them with `abort` (400, 404, 502). Never
  let a source failure surface as a 500.
- **City slugs** are validated against `CITY_PATTERN` before they are put into the source
  URL; keep every new input path going through `normalize_city`.
- **Tests mirror the source tree** (`project/services/program.py` →
  `tests/unit/services/test_program.py`); the `cinema` fixture in `tests/conftest.py` mocks
  the source for `goslar`.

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
- Never hand-edit `uv.lock`: use `uv add <pkg>` / `uv add --dev <pkg>` /
  `uv lock --upgrade-package <pkg>`. CI and Docker run `uv sync --locked`, so commit
  `uv.lock` together with `pyproject.toml`.
- Dependabot (`.github/dependabot.yml`) bumps image tags, actions and `uv.lock`, but not
  the setup-uv `version`, the uv `COPY --from` tag or `.pre-commit-config.yaml`.
  black/isort/flake8 are pinned in `pyproject.toml` in lockstep with
  `.pre-commit-config.yaml`; bump both together by hand.
- Releases go through `.scripts/release.sh` (`/release`): the `v*` tag triggers
  `docker-build-push.yml`, which pushes `eventcally/cineplex-ical-converter` to Docker Hub.

## Key Files

- Wiring: `project/factory.py`, `bootstrap.py` (`FLASK_APP` in `.flaskenv`), `main.py` (gunicorn)
- Programme source: `project/services/program.py`
- Feed: `project/presentation/web/ical.py`, `project/presentation/web/views.py`
- CI: `.github/workflows/{lint,test,docker-build,docker-build-push}.yml`
