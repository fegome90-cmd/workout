# Plan: Continuación Training Data - 3 Tareas

**Fecha:** 2026-03-19
**Estado:** ✅ COMPLETADO (Migraciones 008-014)
**Skills aplicados:** skills-hub, frontend-patterns, python-cli-patterns, database-migrations

---

## Estado Actual

```
| Componente | Count |
|------------|-------|
| Exercises | 92 |
| Exercise Dictionary | 97 |
| Week Templates | 7 |
| Training Cycles | 8 |
| Cycle Weeks | 46 |
| Muscle Groups | 15 |
| Exercise Muscles | 262 |
```

---

## TAREA 1: Frontend Integration (React/Vite)

### Objetivo
Conectar BD SQLite con app React en `kettlebell/src/` para mostrar datos desde la BD en lugar de datos mock.

### Skills Relevantes
- `frontend-patterns`: React components, hooks, data fetching
- `database-migrations`: Schema safety, verification
- `sqlite-ops`: Local DB patterns, WAL mode

### Fases

#### Fase 1.1: API Layer (Python → REST)
```
Archivo: training_data/src/api.py
Funcionalidad:
- GET /api/exercises → Lista ejercicios
- GET /api/exercises/{code} → Detalle ejercicio
- GET /api/week/{id} → Week template + días
- GET /api/day/{id} → Day detail con bloques
- GET /api/cycles → Training cycles
```

**Stack:**
- FastAPI (ya en pyproject.toml)
- SQLite backend (training.db)
- CORS middleware para React

#### Fase 1.2: React Components
```
Archivos: kettlebell/src/features/
- dashboard/ → Overview con stats
- workout/ → Day view con bloques
- exercises/ → Catálogo de ejercicios
- cycles/ → Training cycles list
```

**Patterns (frontend-patterns):**
- Compound components para bloques
- React Query para data fetching
- Error boundaries para errores de API
- Loading states consistentes

#### Fase 1.3: Data Flow
```
```

**Mock data:** `kettlebell/src/features/workout/data/mockProgram.ts`
**Con API:** `api.ts` → `useQuery` → `React Component`

### Verification
```bash
# API
curl http://localhost:8000/api/exercises | jq '.data | length'
# React
npm run dev → http://localhost:5173
```

---

## TAREA 2: Reddit Data Integration

### Objetivo
Continuar extrayendo sesiones de Reddit (Reddit scraper v2) y integrarlas en la BD.

### Skills Relevantes
- `reddit-workflow`: Reddit scraping + integration
- `database-migrations`: Safe INSERT operations
- `python-cli-patterns`: CLI para procesar datos

### Estado Actual
```
Reddit sources: K001 (sesión 17.03.26)
Extracted sessions: 3 (K002, K003, K004)
Extracted exercises: 40
```

### Fases

#### Fase 2.1: Reddit Scraper v2
```
Archivo: scripts/parser/reddit_parser_v2.py
Status: ✅ Implementado
Input: Reddit post/comment markdown
Output: Structured session data
```

**Data Quality:**
- High confidence: 31 ejercicios (78%)
- Medium confidence: 9 ejercicios (22%)
- Rejected noise: 0 falsos positivos

#### Fase 2.2: Integration Pipeline
```
Archivo: training_data/src/integrate_reddit_data.py
Status: ✅ Implementado
Proceso: JSON → SQLite (extracted_sessions, extracted_exercises)
```

#### Fase 2.3: Expand Dataset
```
Targets:
- Reddit posts restantes de ImportantDig1191
- Otros usuarios de kettlebell training
- Programas oficiales (Strength Evolution, KBOMG)
```

### Verification
```bash
cd training_data
python3 src/cli.py history --source reddit
# Expected: List of Reddit-sourced sessions
```

---

## TAREA 3: Generator Testing

### Objetivo
Verificar que generator.py funciona correctamente con los nuevos training cycles.

### Skills Relevantes
- `python-testing`: pytest fixtures, mocking
- `examen-cli-integration-testing`: CLI testing
- `database-migrations`: Schema safety

### Estado Actual
```
generator.py: ✅ Implementado
- muscles: Lista muscle groups
- pattern: Ejercicios por movement pattern
- presets: Workout presets
- build: Generar workout
- cycles: Training cycles
```

### Fases

#### Fase 3.1: Unit Tests
```
Archivo: training_data/tests/test_generator.py
Tests:
- test_muscle_groups → 15 groups
- test_exercise_patterns → hinge, squat, press
- test_workout_presets → 4 presets
- test_training_cycles → 8 cycles
```

#### Fase 3.2: Integration Tests
```
Archivo: training_data/tests/test_cli_integration.py
Tests:
- test_cli_day → Day detail with cycles
- test_cli_exercises → List with codes
- test_cli_week → Week with templates
```

#### Fase 3.3: Verification Loop
```
Comando: python3 -m pytest training_data/tests/ -v
Expected: All tests pass
```

---

## Orden de Ejecución (Sugerido)

```
Prioridad 1: TAREA 3 (Generator Testing)
  → Validation rápida, asegura que BD está correcta
  → Genera confianza para siguientes tareas

Prioridad 2: TAREA 2 (Reddit Integration)
  → Expand dataset, enrich content
  → Pre-requisito para UI visualmente rica

Prioridad 3: TAREA 1 (Frontend Integration)
  → Más complejo, requiere API layer
  → Beneficio final: UI visual para BD
```

---

## Skills Requeridas

| Tarea | Skills | Status |
|-------|--------|--------|
| T3: Generator | python-testing, database-migrations | ✅ Loaded |
| T2: Reddit | reddit-workflow, python-cli-patterns | ✅ Available |
| T1: Frontend | frontend-patterns, database-migrations | ✅ Available |

---

## Commits Planificados

```
T3: feat(tests): generator tests with fixtures
T2: feat(data): expand Reddit dataset to 6 sessions
T1: feat(api): FastAPI backend + React frontend
```

---

## Referencias

| Documento | Purpose |
|-----------|---------|
| [PLAN.md](./PLAN.md) | Original completion plan |
| [AGENTS.md](./AGENTS.md) | Knowledge base |
| [MIGRATIONS.md](./MIGRATIONS.md) | Migration history |
| `kettlebell/src/` | Frontend app |
| `training_data/src/` | Backend API |
