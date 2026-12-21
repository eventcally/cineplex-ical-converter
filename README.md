# Cineplex ical converter

[![Tests](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/test.yml)
[![Lint](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/lint.yml)
[![Frontend](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/frontend.yml/badge.svg?branch=main)](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/frontend.yml)
[![License: MIT](https://img.shields.io/github/license/eventcally/cineplex-ical-converter)](LICENSE)
[![Docker Pulls](https://img.shields.io/docker/pulls/eventcally/cineplex-ical-converter)](https://hub.docker.com/r/eventcally/cineplex-ical-converter)

The programme of a Cineplex cinema as an iCalendar feed: one all-day event per day with
every movie and its showtimes. Built with Python, Flask and Vue.

## Usage

| URL | Answer |
| --- | --- |
| `/ical?city=goslar` | The feed (`text/calendar`). Subscribe to this in a calendar app. |
| `/` in a browser | A page to pick a city, preview the programme and copy the feed URL. |
| `/`, `/?city=goslar` from a calendar client | The feed (the URLs of earlier versions keep working). |
| `/bff/program?city=goslar` | The programme as JSON for the page. |

`city` is the slug from the cinema's cineplex.de URL (`https://www.cineplex.de/goslar/`)
and defaults to `goslar`.

## Development

Requires [uv](https://docs.astral.sh/uv/) and Node 22 (CI and Docker use 22; 20.19+ also works).

```sh
uv sync                           # Python dependencies into .venv
npm ci --prefix frontend          # frontend dependencies
npm run build --prefix frontend   # build the page into project/presentation/web/static/dist
uv run flask run                  # http://localhost:5003
```

Working on the frontend with hot reload:

```sh
npm run dev --prefix frontend
VITE_DEV_SERVER_URL=http://localhost:5173 uv run flask run
```

### Dependencies

Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`. Never edit `uv.lock` by hand.

```sh
uv add <package>                     # add a runtime dependency
uv add --dev <package>               # add a dev dependency (pytest, linters, ...)
uv lock --upgrade-package <package>  # upgrade one package
```

### Tests

```sh
uv run pytest --cov=project
npm test --prefix frontend
```

### Linting

```sh
uv run pre-commit run --all-files
```

### BFF contract

After changing the pydantic models in `project/presentation/bff`, regenerate and commit the
OpenAPI document and the TypeScript types:

```sh
uv run python -m project.presentation.bff.openapi > frontend/openapi.json
npm run gen:api --prefix frontend
```

## Docker

### Build image

```sh
docker build -t eventcally/cineplex-ical-converter:latest .
```

### Run container

```sh
docker run -p 5000:5000 eventcally/cineplex-ical-converter:latest
```

### Configuration

| Variable | Purpose |
| --- | --- |
| `PORT` | Port gunicorn binds to (default `5000`). |
| `PREFERRED_URL_SCHEME` | Set to `https` behind a TLS-terminating proxy that does not send `X-Forwarded-Proto`, so the feed URLs shown on the page use https. |
| `GUNICORN_ACCESS_LOG`, `GUNICORN_LOG_LEVEL`, ... | See `gunicorn.conf.py`. |
