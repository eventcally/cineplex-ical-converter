# AGENTS.md

Primary agent instructions live in [`CLAUDE.md`](CLAUDE.md). Read that first. This file supplements it with operational details.

## Lint order matters

Run in this order — each step may change files the next expects:

```bash
uv run isort . && uv run black . && uv run flake8
```

Or just: `uv run pre-commit run --all-files` (runs all hooks in the correct order).

## Tests

- `uv run pytest --cov=project` runs everything in under a second; no services, no network.
  The programme source is mocked with `requests-mock` (fixture `cinema` in
  `tests/conftest.py`). A test that reaches the real kino.de is a bug.
- CI gates on 100% coverage (`coverage report --fail-under=100`).
- Tests mirror the source tree under `tests/unit/`.

## Checking the feed by hand

```bash
curl -s 'http://localhost:5003/ical?city=goslar' | head -40      # the feed
curl -s 'http://localhost:5003/'                  | head -5       # the feed too (legacy URL)
```

## Common gotchas

- `/` must keep answering the feed: calendar clients are subscribed to it.
- Throwaway debug output goes to `tmp/` (git and Docker ignored) or the session scratchpad, never the repo root.
- flake8 ignores E501 (line length) — Black handles formatting.
