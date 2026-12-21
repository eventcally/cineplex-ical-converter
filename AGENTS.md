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

## Frontend (Vue 3 + BFF)

See the "Patterns" section of `CLAUDE.md` for the rules. Workflow:

```bash
npm ci --prefix frontend
npm run dev --prefix frontend                              # Vite dev server on :5173
VITE_DEV_SERVER_URL=http://localhost:5173 uv run flask run  # Flask serving the shell on :5003
npm run typecheck --prefix frontend && npm test --prefix frontend && npm run build --prefix frontend
uv run python -m project.presentation.bff.openapi > frontend/openapi.json && npm run gen:api --prefix frontend
```

VS Code: the compound launch configuration "Flask/Vite" starts both.

## Checking the feed by hand

```bash
curl -s 'http://localhost:5003/ical?city=goslar' | head -40      # the feed
curl -s 'http://localhost:5003/'                  | head -5       # still the feed (legacy URL)
curl -s -H 'Accept: text/html' 'http://localhost:5003/'           # the Vue shell
curl -s 'http://localhost:5003/bff/program?city=goslar'           # the BFF JSON
```

## Common gotchas

- Regenerate `frontend/openapi.json` + `frontend/src/api/schema.d.ts` after changing BFF models; never hand-edit `schema.d.ts`.
- `/` must keep answering the feed to calendar clients; see "URLs" in `CLAUDE.md` before touching `index()`.
- Throwaway debug output goes to `tmp/` (git and Docker ignored) or the session scratchpad, never the repo root.
- flake8 ignores E501 (line length) — Black handles formatting.
