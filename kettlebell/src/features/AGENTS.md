# Features Module

**Directory:** `kettlebell/src/features/`

## OVERVIEW

Feature-based page modules. Each subdirectory is a product capability.

## WHERE TO LOOK

| Feature | Path | Notes |
|---------|------|-------|
| Dashboard | `dashboard/DashboardPage.tsx` | Landing page |
| Workout | `workout/WorkoutPage.tsx` | Main workout interface |
| Cycles | `cycles/CyclesPage.tsx` | Training cycle planning |
| Metrics | `metrics/MetricsPage.tsx` | Progress tracking |
| Library | `library/LibraryPage.tsx` | Exercise library |
| Settings | `settings/SettingsPage.tsx` | App settings |

## DATA

Mock data lives in `workout/data/mockProgram.ts`. Replace with service adapters when backend arrives.

## CONVENTIONS

- One page component per feature: `{Feature}Page.tsx`
- Feature-specific data in `feature/data/`
- Feature-specific hooks in `feature/hooks/` (add when needed)

## STYLES

Follow neobrutalism design: hard borders, zero-radius, bold typography, 90s training-board palette.
