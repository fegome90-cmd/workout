# PROJECT KNOWLEDGE BASE

**Generated:** 2026-03-09
**Project:** Workout (kettlebell fitness app)

## OVERVIEW

Two frontend apps (React + Vite) for a kettlebell training application. Main app in `kettlebell/`, preview variant in `kettlebell/preview/`. Python backend scaffolded in pyproject.toml but not yet implemented.

## STRUCTURE

```
./
├── kettlebell/          # Main frontend app
│   ├── src/
│   │   ├── app/         # App shell + routing
│   │   ├── features/    # Page modules (dashboard, workout, cycles, metrics, library, settings)
│   │   ├── shared/      # Reusable components
│   │   ├── infrastructure/  # Future: storage adapters, API clients
│   │   └── test/        # Test setup + style checks
│   ├── preview/         # Secondary frontend app (separate entry)
│   └── pyproject.toml   # Python tooling (future backend)
└── docs/                # Documentation + plans
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Add new feature | `kettlebell/src/features/` | Feature-based module pattern |
| UI components | `kettlebell/src/shared/components/` | Shared primitives |
| Routing | `kettlebell/src/app/App.tsx` | React Router setup |
| Test setup | `kettlebell/src/test/setup.ts` | Global mocks |
| Style checks | `kettlebell/src/test/style.test.ts` | Custom TS semantic lint |
| Build config | `kettlebell/vite.config.ts` | Vite + React |
| Linting | `kettlebell/biome.json` | Biome rules |

## CONVENTIONS

- **Linting:** Biome (main) + ESLint (TypeScript-specific)
- **Testing:** Vitest with custom semantic style checker
- **TypeScript:** Project references (tsconfig.app.json + tsconfig.node.json)
- **Python:** Ruff + MyPy (future backend, excluded from preview)
- **Design:** Controlled neobrutalism, 90s training-board palette, hard borders

## ANTI-PATTERNS

- Don't commit built artifacts to `dist/` (already exists - remove from git)
- Avoid generic SaaS aesthetics - follow neobrutalism design language
- Don't mix feature logic in app shell - keep in `features/`

## COMMANDS

```bash
cd kettlebell
npm run dev          # Start dev server
npm run build       # Production build
npm run test        # Run tests
npm run test:style  # Run style checks
npm run lint        # Biome lint
npm run check       # Full check (typecheck + lint + test:style)
```

## NOTES

- Two separate apps with independent package.json - consider monorepo if scaling
- Preview app uses JSX + JS, main app uses TSX + TS
- Data currently mocked in `kettlebell/src/features/workout/data/mockProgram.ts`
- Growth path: timers, cycle planning, session logging, metrics visualization, backend persistence
