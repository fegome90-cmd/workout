# Kettlebell Architecture

## Goal

Build the frontend as a real product shell, not a disposable preview. The app needs to support multiple tabs now and absorb backend persistence later without rewriting navigation, page composition, or shared UI.

Additionally, provide a CLI for generating workout sessions following the ImportantDig1191 methodology, with proper testing and validation.

## Stack

### Frontend
- React 19
- TypeScript
- Vite
- React Router
- Vitest + Testing Library
- Biome for formatting and linting

### CLI (Python)
- Typer for CLI framework
- Rich for terminal output
- Pydantic for data validation
- Pytest for testing (89% coverage)
- Ruff / Mypy for linting and type checking
- Python tooling scaffolded in `pyproject.toml`

## Layout

### Frontend (`kettlebell/src/`)

The frontend lives directly in `kettlebell/`.

- `src/app`
  App bootstrap, top-level shell, and app-wide styles.
- `src/features`
  Page modules grouped by product capability.
- `src/shared/components`
  Reusable UI primitives that are not tied to a single feature.
- `src/infrastructure`
  Reserved for storage adapters, API clients, and persistence-related code once backend integration starts.
- `src/test`
  Test setup and shared testing infrastructure.

### CLI (`scripts/cli/`)

The CLI module provides workout session generation following the ImportantDig1191 methodology.

- `main.py`
  Entry point with command groups (`session`, `plan`).
- `console.py`
  Rich-based terminal output utilities.
- `exceptions.py`
  Custom exceptions with user-friendly messages.
- `commands/`
  Command implementations (create_session).
- `generators/`
  Session building logic (Block A, Accessory, Block B).
- `models/`
  Data classes and enums (DayType, Emphasis, Session).
- `templates/`
  Output formatters (markdown, obsidian_vault).
- `tests/`
  Comprehensive test suite (27 tests, 89% coverage).

**Key Features:**
- Session generation with 4-movement Block A circuit
- Multiple day types (practice, strength, strength-endurance, work-capacity)
- Emphasis-based finishers (legs, pullups, dips, core)
- Obsidian vault format with YAML frontmatter
- Validation of weights (pair ≤ single ≤ heavy)
- Path traversal protection

## Routing Model

The app is a SPA with a persistent workspace shell and route-based tabs:

- `/`
- `/workout`
- `/cycles`
- `/metrics`
- `/library`
- `/settings`

This gives us stable navigation for future modules like timers, progress charts, and routine templates without turning the UI into a single oversized page state machine.

## Data Strategy

Current data is mocked and kept close to the workout feature in:

- `src/features/workout/data/mockProgram.ts`

The intent is to replace these mocks with adapters, not to rewrite consuming components. When the backend arrives, feature pages should depend on typed selectors or service functions rather than inline fetch logic.

## Design System Direction

The visual language is intentionally anti-generic:

- controlled neobrutalism
- 90s training-board color palette
- off-white surfaces instead of sterile white
- hard borders, zero-radius surfaces, solid shadows
- bold typographic hierarchy

The goal is to avoid anonymous SaaS aesthetics and also avoid decorative chaos. The interface should feel physical, loud, and usable.

## Testing Strategy

### Frontend Tests
- Vitest for unit testing
- Testing Library for component tests
- Style tests with custom semantic checker

### CLI Tests
- **27 tests** with **89% coverage**
- Pytest with fixtures and parametrization
- Integration tests using Typer's CliRunner
- Tests organized by concern:
  - `test_create_session.py`: Input validation and error handling
  - `test_console.py`: Rich output formatting
  - `test_exceptions.py`: Custom exception behavior
  - `test_integration.py`: End-to-end command flows

### Running Tests
```bash
# Frontend
cd kettlebell && npm run test

# CLI
python -m pytest scripts/tests/cli/ -v

# With coverage
python -m pytest scripts/tests/cli/ --cov=scripts.cli
```

## Growth Path

Planned next layers:

1. workout timers and interval orchestration
2. cycle planning and duplication
3. session logging with weight and effort tracking
4. metrics and trend visualizations
5. persistence via backend + database

This architecture is intentionally shaped so those additions land inside feature modules rather than forcing another app rewrite.
