# Workout — Kettlebell Training CLI & Dashboard

Kettlebell training session generator with a Python CLI backend and React frontend dashboard.

## Overview

Generates workout sessions from a SQLite database of exercises, saves them to an Obsidian vault, and provides a web UI for tracking progress.

## Tech Stack

- **Backend**: Python 3.11+, Click CLI, SQLite, FastAPI
- **Frontend**: React 18, TypeScript, Vite
- **Testing**: pytest, vitest, @testing-library/react
- **Linting**: ruff (Python), biome (TS/JS)

## Installation

```bash
# Backend dependencies
pip install -r requirements.txt

# Frontend dependencies
npm install
```

## Usage

```bash
# Generate a training session
python -m kettlebell.scripts.cli.main create-session --day-type A

# Start frontend dev server
npm run dev
```

## Development

```bash
# Run tests
npm run test                    # Frontend
pytest kettlebell/scripts/tests # Backend

# Lint
ruff check kettlebell/scripts
biome check frontend/src
```

## License

MIT
