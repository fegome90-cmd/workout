# Kettlebell Frontend Foundation Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a real frontend foundation for the kettlebell training tool with a multi-tab workspace, TypeScript, tests, and linting/tooling ready for future data persistence.

**Architecture:** Use a Vite + React + TypeScript SPA rooted in `kettlebell/`, with a persistent workspace shell and tabbed navigation via `react-router-dom`. Keep domain code feature-oriented, with shared UI components and mocked training data isolated from presentation so backend persistence can be connected later without rewriting the app shell.

**Tech Stack:** React 19, TypeScript, Vite, React Router, Vitest, Testing Library, Biome, Python `ruff`/`mypy`/`pyrefly` config scaffolding.

---

### Task 1: Tooling Foundation

**Files:**
- Create: `kettlebell/package.json`
- Create: `kettlebell/tsconfig.json`
- Create: `kettlebell/tsconfig.app.json`
- Create: `kettlebell/tsconfig.node.json`
- Create: `kettlebell/vite.config.ts`
- Create: `kettlebell/biome.json`
- Create: `kettlebell/vitest.setup.ts`
- Create: `kettlebell/index.html`
- Create: `kettlebell/pyproject.toml`

**Step 1: Write the failing test**

Create the app test file first so the new app shell is defined by behavior, not by implementation.

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test`
Expected: FAIL because `src/app/App.tsx` and route content do not exist yet.

**Step 3: Write minimal implementation**

Create the Vite + TypeScript config, package scripts, Biome config, and future Python lint/typecheck config.

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test`
Expected: test runner starts and app shell tests pass after app implementation is added.

**Step 5: Commit**

```bash
git add docs/plans/2026-03-09-kettlebell-frontend-foundation.md kettlebell
git commit -m "feat: scaffold kettlebell frontend foundation"
```

### Task 2: App Shell And Navigation

**Files:**
- Create: `kettlebell/src/main.tsx`
- Create: `kettlebell/src/app/App.tsx`
- Create: `kettlebell/src/app/App.test.tsx`
- Create: `kettlebell/src/app/app.css`
- Create: `kettlebell/src/shared/components/WorkspaceShell.tsx`

**Step 1: Write the failing test**

Assert that the app renders the six primary tabs and defaults to the dashboard.

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test`
Expected: FAIL because the shell and routed pages are not present.

**Step 3: Write minimal implementation**

Build the workspace shell with persistent navigation, active state, and routed content areas.

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test`
Expected: PASS for app shell navigation behavior.

**Step 5: Commit**

```bash
git add kettlebell/src
git commit -m "feat: add kettlebell workspace shell"
```

### Task 3: Feature Pages And Design System

**Files:**
- Create: `kettlebell/src/features/dashboard/DashboardPage.tsx`
- Create: `kettlebell/src/features/workout/WorkoutPage.tsx`
- Create: `kettlebell/src/features/cycles/CyclesPage.tsx`
- Create: `kettlebell/src/features/metrics/MetricsPage.tsx`
- Create: `kettlebell/src/features/library/LibraryPage.tsx`
- Create: `kettlebell/src/features/settings/SettingsPage.tsx`
- Create: `kettlebell/src/features/workout/data/mockProgram.ts`
- Create: `kettlebell/src/shared/components/SectionCard.tsx`
- Create: `kettlebell/src/shared/components/MetricTile.tsx`

**Step 1: Write the failing test**

Extend tests to verify the workout page reveals the daily workout content and the shell keeps navigation visible.

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test`
Expected: FAIL because the workout content and page modules are incomplete.

**Step 3: Write minimal implementation**

Implement a 90s neobrutalist design system, reusable cards/tiles, and page stubs with enough real content to prove the information architecture.

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test`
Expected: PASS for shell and workout rendering.

**Step 5: Commit**

```bash
git add kettlebell/src
git commit -m "feat: add kettlebell feature pages"
```

### Task 4: Verification And Developer Workflow

**Files:**
- Modify: `kettlebell/Makefile`
- Modify: `kettlebell/ARCHITECTURE.md`

**Step 1: Write the failing test**

No new UI behavior test required; use verification commands as the failing gate.

**Step 2: Run verification to expose gaps**

Run:
- `cd kettlebell && npm run lint`
- `cd kettlebell && npm run typecheck`
- `cd kettlebell && npm run build`

Expected: any config or type errors appear here before completion.

**Step 3: Write minimal implementation**

Update the Makefile to operate the real app and document the chosen architecture.

**Step 4: Run verification to confirm green**

Run:
- `cd kettlebell && npm test`
- `cd kettlebell && npm run lint`
- `cd kettlebell && npm run typecheck`
- `cd kettlebell && npm run build`

Expected: all commands pass.

**Step 5: Commit**

```bash
git add kettlebell/Makefile kettlebell/ARCHITECTURE.md
git commit -m "chore: document kettlebell frontend workflow"
```
