# Kettlebell Frontend

**Directory:** `kettlebell/`

## OVERVIEW

Main React 19 + TypeScript + Vite frontend app. Contains both the primary app and a preview variant.

## STRUCTURE

```
kettlebell/
├── src/
│   ├── app/              # App.tsx (router), App.test.tsx, app.css
│   ├── features/        # Page modules
│   │   ├── dashboard/
│   │   ├── workout/     # Has mockProgram.ts
│   │   ├── cycles/
│   │   ├── metrics/
│   │   ├── library/
│   │   └── settings/
│   ├── shared/components/  # WorkspaceShell, MetricTile, SectionCard
│   ├── infrastructure/     # .gitkeep (future API/storage adapters)
│   └── test/            # setup.ts, style.test.ts
├── preview/             # Secondary app (JSX + JS, not TS)
├── biome.json          # Linting rules
├── eslint.config.mjs    # ESLint config
├── vitest.config.ts    # Main test config
└── vitest.style.config.ts  # Style test config
```

## CONVENTIONS

- **Components:** Feature pages in `features/`, shared in `shared/components/`
- **Routing:** React Router in `app/App.tsx`
- **Data:** Mock data in feature directories, replace with adapters later
- **Testing:** Vitest + @testing-library/react + custom style tests

## ANTI-PATTERNS

- Don't put feature logic in app shell
- Don't commit dist/ builds to git
- Don't use TSX in preview/, it's JS-only there

## REACT IMPORT BEST PRACTICES (React 17+)

### JSX Transform

Since React 17, the new JSX transform automatically imports necessary functions, eliminating the need for `import React from 'react'` in files using JSX.

```typescript
// ❌ DON'T - Legacy pattern (pre-React 17)
import React from 'react';
function App() {
  return <h1>Hello</h1>;
}

// ✅ DO - Modern pattern (React 17+)
function App() {
  return <h1>Hello</h1>;
}

// ✅ DO - If you need React types or hooks
import { useState } from 'react';
import type { PropsWithChildren } from 'react';
```

### Namespace Imports (when needed)

If you must reference React directly (rare cases), use namespace import:

```typescript
// ✅ ACCEPTABLE - Namespace import when needed
import * as React from 'react';
const element = React.createElement('div', null, 'Hello');
```

### createElement vs JSX

Prefer JSX syntax over `React.createElement`:

```typescript
// ❌ DON'T - Legacy createElement
import React from 'react';
render(React.createElement(MyComponent, props));

// ✅ DO - JSX syntax
render(<MyComponent {...props} />);
```

### Vitest Imports

With `globals: true` in vitest config, imports are optional but recommended for explicitness:

```typescript
// ✅ ACCEPTABLE - Explicit imports (preferred for explicitness)
import { describe, it, expect } from 'vitest';

// ✅ ACCEPTABLE - Without imports (globals enabled)
describe('suite', () => {
  it('test', () => {
    expect(true).toBe(true);
  });
});
```

### Lint Rules

The project uses Biome with strict rules:

- `noUnusedImports: error` - Removes unused imports
- `useImportType: error` - Use `import type` for type-only imports

## COMMANDS

```bash
cd kettlebell
npm run dev     # Main app
npm run test    # Run tests
npm run lint    # Biome + ESLint
npm run check   # Full validation
```

## PRE-COMMIT HOOKS

The project uses Husky for git pre-commit hooks (in `.husky/` directory). The pre-commit hook automatically runs:

1. **Biome Lint** - Checks for style and code quality issues
2. **TypeScript Type Check** - Validates TypeScript types
3. **React Import Tests** - Custom test detecting outdated React patterns
4. **Full Test Suite** - Runs all Vitest tests

If any check fails, the commit is rejected.

### Patterns detected by pre-commit hook

- `import React from 'react'` - Legacy default import (use modern JSX or `import * as React`)
- `React.createElement()` - Legacy API (use JSX syntax `<Component />`)
