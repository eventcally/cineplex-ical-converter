---
name: dependabot-alerts
description: Fix the open Dependabot security alerts of the cineplex-ical-converter repo by hand: read and group the alerts, bump each affected package (uv.lock, frontend/ npm lock, Docker images, Actions) to its patched version while keeping the repo's lockstep pins in step, verify locally, then open a PR and watch it with /pr. Use it whenever the user mentions Dependabot alerts or findings, security alerts, vulnerable dependencies, CVEs/GHSAs in dependencies, "update dependabot findings", "fix the security alerts", or asks to bump a package because of a vulnerability, even if they do not name Dependabot. Not for routine minor/patch version updates without an alert.
---

# Fix Dependabot security alerts

Dependabot in this repo opens monthly **version** PRs (`.github/dependabot.yml`), but
**automated security fixes are off** in the repo settings, so alerts get no PR of their own.
They are fixed by hand, and this skill is that hand. The goal: every open alert that has a
patched version is fixed in one PR, only alerted packages move (each to the newest version
within its current major, as Dependabot itself would do), and every lockstep pin that
Dependabot would have missed moves with it.

The scope is **security alerts only**. Do not slip in unrelated version updates: a security
PR should be small so it is easy to review and safe to merge fast.

## 1. Read the alerts

```bash
python3 .claude/skills/dependabot-alerts/scripts/list_alerts.py          # grouped, readable
python3 .claude/skills/dependabot-alerts/scripts/list_alerts.py --json   # for details
```

The script folds the many alerts (one per advisory and manifest) into one row per
package and lockfile directory, with the **highest first-patched version** across its
advisories. That version fixes all of them at once. For details on one advisory:
`gh api repos/{owner}/{repo}/dependabot/alerts/<n>`.

If there are no open alerts, say so and stop.

**Stale manifests.** An alert names the manifest Dependabot saw on `main`. If that manifest
is gone (e.g. the old `requirements.txt`, replaced by `pyproject.toml` + `uv.lock`) or the
alerted workflow step no longer exists, check whether the current lock already holds
`>= min_patched` (`grep -A1 '^name = "<pkg>"' uv.lock`, `npm ls <pkg> --prefix frontend`).
If it does, there is nothing to bump: the alert closes once `main` carries the new files
and Dependabot rescans. Report it as such instead of bumping.

## 2. Plan each bump

For each row, decide how to reach `>= min_patched`, and sort it into one of three
buckets:

- **Do it.** A patch or minor bump, or a transitive package that its parent's range
  already allows.
- **Ask first.** It needs a **major** bump (of the package or of a direct parent), or a
  Python minor (the repo is on 3.12: `requires-python`, `.python-version`, the
  `python:3.12-slim` image and setup-uv `python-version` in every workflow move together).
  Show the user what breaks and let them decide. Fix the rest in the meantime.
- **Cannot fix.** There is no patched version, or the vulnerable code is not reachable
  and the user would rather dismiss it. Never dismiss an alert on your own (dismissing is
  visible on GitHub and hides future reports). List it in the report with a
  recommendation.

Find out how a package gets in before you pick the command:

- Python: `uv tree --invert --package <pkg>`
- npm: `npm ls <pkg> --prefix frontend`

A transitive package that only a dev tool pulls in (e.g. `filelock` via
`pre-commit → virtualenv`) still gets fixed. It is cheap, and it clears the alert.

## 3. Branch

Start from an up-to-date `main` with a clean tree:

```bash
git switch main && git pull && git switch -c issue/security-alerts-$(date +%Y-%m-%d)
```

## 4. Bump, one ecosystem at a time

### Python (`uv.lock`)

Never hand-edit `uv.lock`; CI and Docker run `uv sync --locked`.

- Transitive, or direct with a range that already allows the fix (the runtime
  dependencies use `>=` floors): `uv lock --upgrade-package <pkg>` (several
  `--upgrade-package` flags in one call). It takes the newest version the ranges allow,
  which is usually past `min_patched`; that is intended. Check the `Updated … -> …` lines:
  if one crosses a major, treat it as "ask first".
- Direct with a range that blocks it: the dev group is pinned **exactly** (`==`), so
  set the new exact version with `uv add --dev '<pkg>==<version>'`. For a runtime
  dependency raise the floor with `uv add '<pkg>>=<version>'`.
- Then `uv sync` so `.venv` matches.

**Lockstep pins:** black, isort and flake8 are pinned in `pyproject.toml` **and** as hook
`rev:` in `.pre-commit-config.yaml`. Dependabot ignores them by name, so their security
fixes only come this way. Bump both files together (`lint.yml` runs the `uv.lock`
versions, pre-commit the hook revs; they must agree). A pre-commit hook's own dependency is
not in `uv.lock` and has no alert here; leave it alone.

### npm (`frontend/`)

Direct dependencies in `frontend/package.json` are pinned to **exact** versions (no `^`).
Keep that style. `frontend/.npmrc` sets `legacy-peer-deps=true`; keep it, npm's peer
resolution crashes without it.

- Direct: set the new exact version in `package.json`, then `npm install --prefix frontend`.
- Transitive: first try `npm update <pkg> --prefix frontend`. If a parent's range holds it
  back, bump the parent (still within its major) instead. Use `overrides` in
  `package.json` only as a last resort, and say so in the PR, because overrides are easy
  to forget and outlive their reason.
- When the patched version is a new major of a transitive package and even the newest
  parent still asks for the old major, the only fix is an `overrides` entry that forces a
  major onto a package that did not ask for it. That is "ask first": tell the user who
  pulls it in, whether it is dev-only (everything except `vue`, `bootstrap` and
  `openapi-fetch` is a build/test tool; only the built bundle ships), and the options
  (override and let the tests prove it, or wait for the parent and leave the alert open).
- Check the vulnerable range, not just the name: another copy of the package outside the
  range is not affected and needs nothing.
- `npm install` on a stale `node_modules` reports a misleading tree. Run
  `npm ci --prefix frontend` before reading `npm ls`.
- `openapi-typescript` generates `frontend/src/api/schema.d.ts`. If it moves, rerun
  `npm run gen:api --prefix frontend` and commit any diff (CI checks the drift).

Check that each patched version really landed in the lock:
`npm ls <pkg> --prefix frontend --all` and make sure no copy below `min_patched` is left.
A second, nested copy is a common reason why an alert stays open.

### Docker images, GitHub Actions

Bump the tag (or the action ref) to the patched one. Lockstep pins Dependabot does not
update:

- The `node` image in `Dockerfile` (`node:<x.y.z>-slim`) also bumps `node-version` in
  `.github/workflows/frontend.yml`.
- uv: the `COPY --from=ghcr.io/astral-sh/uv:<v>` tag in `Dockerfile`, setup-uv
  `version:` in `frontend.yml`, `lint.yml` and `test.yml`, and the `uv-pre-commit` `rev:`
  in `.pre-commit-config.yaml` all move together.
- The Python image stays on 3.12 (see "Ask first").

## 5. Verify locally

Run only what the bump can break, but run it for real:

| Changed                      | Run                                                                                                |
|------------------------------|----------------------------------------------------------------------------------------------------|
| `uv.lock` / `pyproject.toml` | `uv lock --check`, `uv run pre-commit run --all-files`, `uv run pytest --cov=project` (the openapi drift test is part of it) |
| a runtime Python package (`icalendar` above all) | also compare the feed before and after: `uv run flask run`, then `curl -s localhost:5003/ical > after.ics` against the output from `main`. The feed is a wire contract (UIDs, `DTSTART;VALUE=DATE`), see CLAUDE.md |
| `frontend/` npm              | `npm ci --prefix frontend && npm run typecheck --prefix frontend && npm test --prefix frontend && npm run build --prefix frontend` |
| pre-commit lockstep          | `uv run pre-commit run --all-files` (isort/black can reformat: commit that in the same PR)        |
| `Dockerfile`                 | `docker build .` if Docker is available, else leave it to `docker-build.yml`                      |

Coverage must stay at 100% (CI gate). If something fails, read the package's changelog
between the old and new version and fix the cause. Do not pin back below the patched
version to get green. If the fix would grow past a few lines, stop and ask.

## 6. Commit

One commit, message in the repo's style (short, imperative, no prefix), listing what moved:

```
Bump vite, requests and filelock for security alerts

- vite 8.3.6 -> 8.3.7 (GHSA-…, critical)
- requests 2.33.0 -> 2.34.2 (GHSA-…, GHSA-…)
- filelock 4.2.4 -> 4.3.0 (via pre-commit)
```

End the message with the attribution lines from the session's system reminder.

## 7. PR and checks

Hand over to the `pr` command (`/pr`). It pushes, opens the PR, watches the checks, and
fixes or asks. Pass a note with the alert numbers so the PR body lists them. Alerts close
on their own when Dependabot rescans `main` after the merge; the PR does not close them.
Do not merge: merging is the user's call (`/merge`). A release (`/release`) is needed
before the fix reaches the Docker Hub image; mention that, but do not cut one unasked.

## 8. Report

Finish with a short table: package, old → new version, alerts fixed. Then list each alert
left open and why (needs a major / stale manifest, closes after merge / no patched
version / waiting for the user), each with your recommendation. Also mention any lockstep
drift you noticed on the way (e.g. `node` image tag ≠ `node-version` in `frontend.yml`,
uv versions out of step), even if you did not fix it in this PR.
