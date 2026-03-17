# Kettlebell Frontend Architecture

## Goal

Build the frontend as a real product shell, not a disposable preview. The app needs to support multiple tabs now and absorb backend persistence later without rewriting navigation, page composition, or shared UI.

## Stack

- React 19
- TypeScript
- Vite
- React Router
- Vitest + Testing Library
- Biome for formatting and linting
- Python tooling scaffolded in `pyproject.toml` with `ruff`, `mypy`, and `pyrefly` for the future backend

## Layout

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

## Growth Path

Planned next layers:

1. workout timers and interval orchestration
2. cycle planning and duplication
3. session logging with weight and effort tracking
4. metrics and trend visualizations
5. persistence via backend + database

This architecture is intentionally shaped so those additions land inside feature modules rather than forcing another app rewrite.
