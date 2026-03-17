# Kettlebell Next Steps Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Evolve the current frontend shell into a production-shaped training tool by prioritizing visual system design, layout clarity, and the first real workout/cycle workflows.

**Architecture:** Keep the existing React + TypeScript + Vite SPA and treat the current shell as a stable frame. Next work should strengthen the Memphis-neobrutalist design system, then fill each named layout region with intentional feature content, and only then introduce stateful workflow features like timers, editable cycles, and persisted session modeling.

**Tech Stack:** React 19, TypeScript, Vite, React Router, Vitest, Testing Library, Biome.

---

### Task 1: Consolidate The Design System

**Files:**
- Modify: `kettlebell/src/app/app.css`
- Modify: `kettlebell/src/shared/components/WorkspaceShell.tsx`
- Modify: `kettlebell/src/shared/components/MetricTile.tsx`
- Modify: `kettlebell/src/shared/components/SectionCard.tsx`
- Test: `kettlebell/src/app/App.test.tsx`

**Step 1: Write the failing test**

Add assertions for the topbar-first layout and the presence of named layout regions plus debug mode behavior.

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test -- src/app/App.test.tsx`
Expected: FAIL if the shell loses a named region, debug toggle, or layout contract.

**Step 3: Write minimal implementation**

Refine the shell into a stronger Memphis-neobrutalist system:
- consistent tokens for shadows, borders, and pattern layers
- topbar that feels like a control surface, not a placeholder
- debug mode that remains usable for layout QA

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test -- src/app/App.test.tsx`
Expected: PASS.

**Step 5: Commit**

```bash
git add kettlebell/src/app kettlebell/src/shared/components
git commit -m "feat: refine kettlebell design system shell"
```

### Task 2: Turn Workout Into The First Real Workflow

**Files:**
- Modify: `kettlebell/src/features/workout/WorkoutPage.tsx`
- Modify: `kettlebell/src/features/workout/data/mockProgram.ts`
- Create: `kettlebell/src/features/workout/components/DaySelector.tsx`
- Create: `kettlebell/src/features/workout/components/WorkoutTimeline.tsx`
- Create: `kettlebell/src/features/workout/components/PrepPanel.tsx`
- Test: `kettlebell/src/app/App.test.tsx`

**Step 1: Write the failing test**

Add a navigation test that switches workout day and confirms the selected session content changes.

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test -- src/app/App.test.tsx`
Expected: FAIL because the current workout page is still mostly static.

**Step 3: Write minimal implementation**

Break `WorkoutPage` into real subcomponents and assign the named layout regions:
- `hero`: workout identity and selected day summary
- `controls`: day/cycle/session switches
- `main`: ordered workout execution list
- `aside`: prep, notes, timers placeholder
- `support`: history/recovery/supporting modules

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test -- src/app/App.test.tsx`
Expected: PASS.

**Step 5: Commit**

```bash
git add kettlebell/src/features/workout kettlebell/src/app/App.test.tsx
git commit -m "feat: add interactive workout workflow"
```

### Task 3: Make Cycles The Second Real Feature

**Files:**
- Modify: `kettlebell/src/features/cycles/CyclesPage.tsx`
- Create: `kettlebell/src/features/cycles/components/CycleBoard.tsx`
- Create: `kettlebell/src/features/cycles/components/WeekCard.tsx`
- Create: `kettlebell/src/features/cycles/data/mockCycles.ts`
- Test: `kettlebell/src/test/style.test.ts`

**Step 1: Write the failing test**

Add a test or style contract that expects cycle modules to live in structured components instead of a single placeholder page.

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test -- src/test/style.test.ts`
Expected: FAIL if the cycle feature structure is missing or inconsistent with style rules.

**Step 3: Write minimal implementation**

Replace the placeholder with a real planning surface:
- cycle cards
- week states
- focus labels
- progression notes
- future hooks for persistence

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test`
Expected: PASS.

**Step 5: Commit**

```bash
git add kettlebell/src/features/cycles kettlebell/src/test/style.test.ts
git commit -m "feat: add cycle planning surface"
```

### Task 4: Add Timer And Session-State Contracts

**Files:**
- Create: `kettlebell/src/features/workout/hooks/useWorkoutSession.ts`
- Create: `kettlebell/src/features/workout/components/TimerPanel.tsx`
- Create: `kettlebell/src/features/workout/types.ts`
- Test: `kettlebell/src/features/workout/__tests__/useWorkoutSession.test.ts`

**Step 1: Write the failing test**

Test timer/session state transitions:
- idle -> running
- running -> paused
- paused -> resumed
- running -> completed

**Step 2: Run test to verify it fails**

Run: `cd kettlebell && npm test -- src/features/workout/__tests__/useWorkoutSession.test.ts`
Expected: FAIL because the session state model does not exist yet.

**Step 3: Write minimal implementation**

Model the workout session with discriminated unions and no boolean flag drift. Keep state local and mock-driven.

**Step 4: Run test to verify it passes**

Run: `cd kettlebell && npm test -- src/features/workout/__tests__/useWorkoutSession.test.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add kettlebell/src/features/workout
git commit -m "feat: add workout timer session model"
```

### Task 5: Remove Transitional Clutter

**Files:**
- Modify: `kettlebell/AGENTS.md`
- Modify: `kettlebell/ARCHITECTURE.md`
- Modify: `kettlebell/Makefile`
- Delete or archive: `kettlebell/preview/*`
- Delete or archive: `kettlebell/desing.md`

**Step 1: Write the failing test**

No feature test required. Use verification commands as the gate.

**Step 2: Run verification to expose remaining clutter**

Run:
- `cd kettlebell && npm test`
- `cd kettlebell && npm run lint`
- `cd kettlebell && npm run build`

Expected: identify any dependency on the old preview or old design file.

**Step 3: Write minimal implementation**

Document the real app path, remove duplicate preview guidance, and keep only one active frontend path.

**Step 4: Run verification to confirm green**

Run:
- `cd kettlebell && npm test`
- `cd kettlebell && npm run lint`
- `cd kettlebell && npm run build`

Expected: PASS with no references to obsolete scaffolding.

**Step 5: Commit**

```bash
git add kettlebell
git commit -m "chore: remove preview-era frontend clutter"
```
