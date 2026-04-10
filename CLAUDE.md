# Workout — Kettlebell Training CLI & Dashboard

## Purpose

Kettlebell training session generator with a Python CLI backend and React frontend dashboard. Generates workout sessions from a SQLite database of exercises, saves to Obsidian vault, and provides a web UI for tracking.

## Tech Stack

### Backend (Python)
- Python 3.11+ with `click` CLI framework
- SQLite (`training.db`) for exercise/session storage
- FastAPI layer connecting CLI generators to frontend
- Testing: `pytest` with markers (`@pytest.mark.unit`, `@pytest.mark.integration`)
- Linting: `ruff` (format + lint), `mypy` (type checking)

### Frontend (React + TypeScript)
- React 18 + TypeScript + Vite
- Testing: `vitest`, `@testing-library/react`
- Linting: `biome` (format + lint)
- Styling: CSS Modules / Tailwind

## Key Commands

```bash
# CLI - Generate sessions
python -m kettlebell.scripts.cli.main create-session --day-type A

# Frontend dev
npm run dev

# Tests
npm run test                    # Frontend (vitest)
pytest kettlebell/scripts/tests # Backend (pytest)

# Static checks
ruff check kettlebell/scripts   # Python lint
biome check frontend/src        # Frontend lint
```

## Architecture

- `kettlebell/scripts/cli/` — CLI commands, generators, templates
- `kettlebell/scripts/api/` — FastAPI routes for frontend
- `frontend/src/` — React components and pages
- Exercise data flows: SQLite → CLI generators → Obsidian vault / API → Frontend

## Development Notes

- All changes follow SDD (Spec-Driven Development) workflow
- Immutable data structures preferred (`frozen=True` dataclasses)
- Conventional commits: `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`
