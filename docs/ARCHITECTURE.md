# Kettlebell Workout Planner - Architecture Document

**Project**: KBOMG Vol.2 + McGill Big 3 Workout Planner  
**Pattern**: Scope Rule Architecture  
**Last Updated**: 2026-03-09

---

## 1. Project Overview

A kettlebell fitness training application that provides weekly workout schedules with:

- 6-day workout cycle (Workout A/B/C/D + REST)
- McGill Big 3 spine preparation exercises
- Kettlebell work blocks (HEAVY, MAIN, FINISHER tags)
- Day navigation and exercise tracking
- Weekly statistics display

---

## 2. Feature Breakdown

### 2.1 Identified Features

| Feature | Description | Usage Scope |
|---------|-------------|-------------|
| **Weekly Schedule** | Display and navigate through weekly workout days | Single (workout-planner) |
| **Day Detail** | Show exercises for selected day (McGill + Work) | Single (workout-planner) |
| **Exercise Tracker** | Mark exercises as completed | Single (workout-planner) |
| **Stats Display** | Show weekly statistics (blocks, resets, McGill) | Single (workout-planner) |
| **Protocol Info** | Display workout rules and McGill protocol | Single (workout-planner) |

### 2.2 Scope Rule Application

**Decision**: Since all features are used by a single business domain (workout planning), the entire application should be structured as a **single feature module** under the Scope Rule.

**Rationale**:

- No feature shares components with another external feature
- All UI elements are specific to the kettlebell workout domain
- The "workout-planner" is the only feature in this application

---

## 3. Proposed Directory Structure

```
kettlebell/
├── src/
│   ├── features/
│   │   └── workout-planner/
│   │       ├── workout-planner.tsx       # Main container (Screaming Architecture)
│   │       ├── components/
│   │       │   ├── day-tabs.tsx         # Day navigation tabs
│   │       │   ├── day-hero.tsx         # Active day sidebar
│   │       │   ├── exercise-list.tsx    # Generic exercise list
│   │       │   ├── exercise-row.tsx     # Single exercise row
│   │       │   ├── stats-grid.tsx      # Weekly stats display
│   │       │   ├── protocol-card.tsx    # Rules/protocol display
│   │       │   └── chip.tsx             # Tag chip component
│   │       ├── hooks/
│   │       │   ├── use-active-day.ts    # Manage active day state
│   │       │   └── use-exercise-tracker.ts  # Track completed exercises
│   │       ├── data/
│   │       │   ├── schedule.ts          # Weekly schedule data
│   │       │   └── types.ts             # Feature-specific types
│   │       └── utils/
│   │           └── day-mapper.ts         # Day mapping utilities
│   ├── shared/
│   │   └── components/
│   │       └── button.tsx               # (Future: if needed across features)
│   ├── infrastructure/
│   │   └── storage/
│   │       └── local-storage.ts         # Persist exercise completion
│   ├── app.tsx                          # Root component
│   ├── main.tsx                         # Entry point
│   └── index.css                        # Global styles
├── public/
│   └── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── ARCHITECTURE.md
```

---

## 4. Component Placement Decision

### 4.1 Local to Feature (`features/workout-planner/components/`)

The following components are **local** to the workout-planner feature:

| Component | Reason |
|-----------|--------|
| `day-tabs.tsx` | Only used for workout day navigation |
| `day-hero.tsx` | Displays active day info (specific to this app) |
| `exercise-list.tsx` | Renders workout exercises list |
| `exercise-row.tsx` | Individual exercise display |
| `stats-grid.tsx` | Shows weekly stats specific to kettlebell |
| `protocol-card.tsx` | Displays McGill/workout protocols |
| `chip.tsx` | Tag chip for exercise categories |

### 4.2 Shared Components (Future Extraction)

If the app grows, these could become shared:

| Potential Shared | Current Status |
|-----------------|----------------|
| `button.tsx` | Not needed - using native HTML elements |
| `card.tsx` | Keep local - specific styling |
| `grid.tsx` | Keep local - specific layout |

### 4.3 Infrastructure Layer

| Module | Purpose |
|--------|---------|
| `local-storage.ts` | Persist completed exercises across sessions |

---

## 5. Type Definitions

```typescript
// features/workout-planner/data/types.ts

export interface Exercise {
  name: string;
  sets: string;
  reps: string;
  note?: string;
  detail?: string;
  tag?: 'HEAVY' | 'MAIN' | 'FINISHER' | 'MOVILIDAD' | 'RECUPERACION';
}

export interface DaySchedule {
  day: string;
  label: string;
  tag: string;
  color: string;
  mood: string;
  mcgill: Exercise[];
  work: Exercise[];
}

export interface WeeklyStat {
  label: string;
  value: string;
  tone: string;
}

export interface WorkoutState {
  activeDayIndex: number;
  completedExercises: Set<string>;
}
```

---

## 6. Container/Presentational Pattern

### Container: [`workout-planner.tsx`](features/workout-planner/workout-planner.tsx)

- Manages active day state
- Handles exercise completion tracking
- Fetches schedule data
- Passes data to presentational components

### Presentational Components

All components in `components/` folder are pure UI:

- Receive data via props
- Emit events via callbacks
- No business logic

---

## 7. Data Flow

```
[schedule.ts (static data)]
        ↓
[workout-planner.tsx (container)]
        ↓
[use-active-day hook]
        ↓
[Presentational Components]
```

---

## 8. Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Container | Feature name | `workout-planner.tsx` |
| Component | kebab-case | `day-tabs.tsx` |
| Hook | camelCase with `use` prefix | `use-active-day.ts` |
| Types | PascalCase | `DaySchedule` |
| Constants | SCREAMING_SNAKE_CASE | `TAG_COLORS` |

---

## 9. Implementation Priority

1. **Phase 1**: Setup project with Vite + React + TypeScript
2. **Phase 2**: Create data layer (`schedule.ts`, `types.ts`)
3. **Phase 3**: Build container (`workout-planner.tsx`)
4. **Phase 4**: Create presentational components
5. **Phase 5**: Add hooks for state management
6. **Phase 6**: Implement local storage persistence
7. **Phase 7**: Add responsive styles

---

## 10. Design System (from Design Doc)

The current design implements a brutalist/neo-brutalist aesthetic:

- **Colors**: Yellow (#E8FF47), Orange (#FF6B35), Teal (#4ECDC4), Pink (#FF3366)
- **Typography**: Arial Black / Impact for headers, Helvetica Neue for body
- **Borders**: 2px solid black, no border-radius
- **Shadows**: Hard drop shadows (4px/8px offset)
- **Background**: Grid pattern with gradient overlay

This design system stays **local** to the workout-planner feature.

---

## 11. Screaming Architecture Validation

✅ **Structure screams "Workout Planner"**

- Directory name: `workout-planner`
- Container name matches feature: `workout-planner.tsx`
- All components serve the kettlebell workout domain

✅ **Scope Rule Compliance**

- All components used by single feature → local placement
- No cross-feature sharing needed currently

✅ **Future-Proofing**

- Can extract shared components when needed
- Infrastructure layer ready for persistence
- Types are centralized for easy refactoring

---

## 12. Next Steps

1. Initialize Vite + React + TypeScript project
2. Create `features/workout-planner/data/schedule.ts` with workout data
3. Build `workout-planner.tsx` container
4. Implement all presentational components
5. Add `use-active-day` hook
6. Wire up the UI

---

## 13. Testing Setup

### 13.1 Tech Stack

| Paquete | Version | Propsito |
|---------|---------|----------|
| [vitest](https://vitest.dev/) | ^4.0.0 | Test framework |
| [@testing-library/react](https://testing-library.com/docs/react-testing-library/intro/) | ^16.0.0 | React component testing |
| [@testing-library/jest-dom](https://github.com/testing-library/jest-dom) | ^6.0.0 | Custom Jest matchers |
| [jsdom](https://github.com/jsdom/jsdom) | ^24.0.0 | DOM environment for Node |

### 13.2 Configuration

**`vitest.config.ts`**

```typescript
/// <reference types="vitest" />
import { defineConfig } from 'vite'

export default defineConfig({
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/test/setup.ts'],
    include: ['src/**/*.{test,spec}.{js,mjs,cjs,ts,mts,cts,jsx,tsx}'],
    exclude: ['node_modules', 'dist', 'preview'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      include: ['src/features/**/*'],
    },
  },
})
```

**`src/test/setup.ts`** - Test setup with mocks:

- Cleanup after each test
- localStorage mock
- matchMedia mock
- window.scrollTo mock

### 13.3 npm Scripts

```json
{
  "test": "vitest",
  "test:run": "vitest run",
  "test:ui": "vitest --ui",
  "test:coverage": "vitest run --coverage"
}
```

### 13.4 Test Directory Structure

```
src/
├── test/
│   └── setup.ts              # Global test setup
├── features/
│   └── workout-planner/
│       └── __tests__/       # Feature tests
│           ├── sample.test.ts
│           └── hooks/
├── infrastructure/
│   └── storage/
│       └── __tests__/       # Infrastructure tests
```

### 13.5 Testing Patterns

**Component Tests:**

```typescript
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'

describe('ComponentName', () => {
  it('renders correctly', () => {
    render(<ComponentName />)
    expect(screen.getByText('Expected')).toBeInTheDocument()
  })
})
```

**Hook Tests:**

```typescript
import { renderHook, act } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { useHookName } from './useHookName'

describe('useHookName', () => {
  it('manages state correctly', () => {
    const { result } = renderHook(() => useHookName())
    expect(result.current.value).toBe(initialValue)
  })
})
```
