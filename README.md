# Cineplex ical converter

[![Tests](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/test.yml)
[![Lint](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/eventcally/cineplex-ical-converter/actions/workflows/lint.yml)
[![License: MIT](https://img.shields.io/github/license/eventcally/cineplex-ical-converter)](LICENSE)
[![Docker Pulls](https://img.shields.io/docker/pulls/eventcally/cineplex-ical-converter)](https://hub.docker.com/r/eventcally/cineplex-ical-converter)

The programme of a Cineplex cinema as an iCalendar feed: one all-day event per day with
every movie and its showtimes. Built with Python and Flask.

## Usage

| URL | Answer |
| --- | --- |
| `/`, `/?city=goslar`, `/ical?city=goslar` | The feed (`text/calendar`). Subscribe to this in a calendar app. |

`city` is the slug from the cinema's cineplex.de URL (`https://www.cineplex.de/goslar/`)
and defaults to `goslar`.

## Development

Requires [uv](https://docs.astral.sh/uv/).

```sh
uv sync            # Python dependencies into .venv
uv run flask run   # http://localhost:5003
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
```

### Linting

```sh
uv run pre-commit run --all-files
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
| `PREFERRED_URL_SCHEME` | Set to `https` behind a TLS-terminating proxy that does not send `X-Forwarded-Proto`. |
| `GUNICORN_ACCESS_LOG`, `GUNICORN_LOG_LEVEL`, ... | See `gunicorn.conf.py`. |
