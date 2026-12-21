---
description: Prime agent with codebase understanding
argument-hint: [github-issues]
---

# Prime: Load Project Context

**Input**: $ARGUMENTS

## Objective

Build an understanding of this Flask + Vue codebase (Cineplex ical converter: a cinema
programme as an iCalendar feed) by reading its few key files.

## Process

### Step 0: Load External Context (if provided)

The argument is an optional GitHub issue reference or comma-separated list (e.g. `11` or
`#11,#12`, or a full issue URL).

If issues are provided, for each one run:

```bash
gh issue view <number> --json number,title,body,labels,state,comments
```

Use the issue title, body, labels, and comments to understand what work is expected.

### Step 1: Analyze the Codebase

1. Read `CLAUDE.md` and `AGENTS.md` for conventions and pitfalls
2. Study the app wiring: `project/factory.py` (`create_app`), `bootstrap.py` (entrypoint)
3. Study the programme source: `project/services/program.py`
4. Study the delivery channels: `project/presentation/web/` (feed, shell, Vite tags) and
   `project/presentation/bff/` (`bff_route`, schemas, OpenAPI)
5. Study the frontend: `frontend/src/apps/public/`, `frontend/src/shared/`
6. Check recent commits with `git log --oneline -5`

## Output

Produce a scannable summary of what you learned:

- **Project Purpose**: One sentence
- **Tech Stack**
- **URLs**: what `/`, `/ical` and `/bff/program` answer, and to whom
- **Key Patterns**: service errors per channel, BFF contract generation, feed as a wire contract
- **Current State**: Recent commits, current branch, any issue context loaded

Use bullet points. Keep it concise.
