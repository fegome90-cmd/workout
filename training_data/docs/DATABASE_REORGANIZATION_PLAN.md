# Plan de Reorganización de Databases - Workout Tracker

**Fecha**: 2026-03-18
**Estado**: Planificado

---

## 1. Estado Actual

### Datos Existentes

| Origen | Contenido | Formato | Estado |
|--------|-----------|---------|--------|
| `rutinas.db` | 11 warmup exercises | SQLite | ✅ Con datos |
| `rutinas/sessions/*.md` | 2 sesiones workout | Markdown | ✅ Con datos |
| `training_data/infra/schema/core.sql` | Schema training | SQL | ✅ Disponible |
| `training.db` | - | SQLite | ❌ Vacía |
| `kettlebell/data/workouts.db` | - | SQLite | ❌ Vacía |

### Estructura Markdown de Sesiones

Cada sesión tiene:

- Frontmatter: date, type, status, week, day, goal
- Bloque A: ejercicios (Swing, Half Snatch, Strict Press, Clean)
- Accessory: ejercicios adicionales
- Block B: finishers (A, B, C subsections)
- Métricas: tiempo total, RPE, energía, sueño, peso

---

## 2. Arquitectura Objetivo

```
training_data/
├── infra/
│   ├── db/
│   │   ├── training.db    # workouts + sesiones + templates
│   │   └── rutinas.db    # warmup exercises (MOVER)
│   ├── schema/
│   │   ├── training.sql   # from core.sql + migrations
│   │   └── rutinas.sql   # from .schema
│   └── migrations/
│       └── *.sql
├── backups/
└── rutinas/
    └── sessions/          # mantener como backup/audit
```

---

## 3. Plan de Acciones (Priorizado)

### Fase 1: Extraer y Documentar (Alto Impacto)

1. **Extraer schema de rutinas.db**

   ```bash
   sqlite3 rutinas.db ".schema" > infra/schema/rutinas.sql
   ```

2. **Verificar schema training.db**
   - Revisar `infra/schema/core.sql` completo
   - Asegurar que cubre todas las necesidades

### Fase 2: Migrar Datos (Alto Impacto)

1. **Migrar sesiones Markdown → SQLite**
   - Parsear frontmatter + tablas
   - Insertar en `training_sessions`
   - Insertar sets en `session_sets`

2. **Poblar warmup_exercises**
   - Ya existen en `rutinas.db` - solo mover

3. **Poblar training.db con seeds**
   - Week A templates
   - Exercises base (swings, presses, etc.)
   - Block types

### Fase 3: Optimización (Medio Impacto)

1. **Cambiar a WAL mode**

   ```sql
   PRAGMA journal_mode = WAL;
   ```

2. **Agregar indexes si es necesario**
   - Basado en queries comunes

### Fase 4: Async Operations (Opcional)

1. **Agregar aiosqlite a dependencias**
   - Solo si hay problemas de performance
   - Para CLI interactiv

---

## 4. Schema Requerido

### Tablas para Training

Del `core.sql` existente:

- `exercises` - catálogo de ejercicios
- `training_types` - Practice, Strength, etc.
- `block_types` - A, Accessory, B
- `week_templates` - Week A, Week B
- `day_templates` - días de la semana
- `day_block_templates` - blocks por día
- `block_exercise_templates` - ejercicios por block
- `finisher_templates` - finishers Block B
- `training_sessions` - sesiones reales
- `session_sets` - sets realizados

### Tablas para Warmup

De `rutinas.db` existente:

- `warmup_exercises` - 11 ejercicios con:
  - category (mobility, activation, prep, movement_pattern)
  - movement_pattern (shoulder, hip, spine, etc.)
  - equipment_needed (JSON)
  - default_reps, default_sets, duration_seconds

---

## 5. Migración: Markdown → SQLite

### Estructura de Sesión Markdown

```
---
date: 2026-03-17
type: session
status: planned
week: 1
day: 1
goal: Practice
---

# Bloque A
| Ejercicio | Sets | Reps | Peso |
|-----------|------|------|------|
| Swing     | 5    | 5    | 2x16kg|

# Accessory
| Ejercicio | Sets | Reps |
|-----------|------|------|
| Ring Dip  | 5    | 8    |

# Block B (Finishers)
### A: Clean & Push Press
- Peso: 24kg
- Reps: 6/lado
```

### SQL Target

```sql
INSERT INTO training_sessions (date, week, day, goal, status)
VALUES ('2026-03-17', 1, 1, 'Practice', 'completed');

INSERT INTO session_sets (session_id, block_type, exercise, sets, reps, weight_kg)
VALUES (1, 'A', 'Swing', 5, 5, 32.0);
```

---

## 6. Best Practices SQLite Aplicadas

- ✅ Foreign keys enabled
- ✅ WAL mode para concurrency
- ✅ CHECK constraints en enums
- ✅ Indexes en columnas de filtro
- ✅ Triggers para updated_at
- ✅ JSON para arrays/opcionales
- ✅ Soft delete con is_active

---

## 7. Pendiente: Decision Needed

- [x] **Markdown/Obsidian es el sistema principal** - SQLite es el backend
- [ ] ¿Usar aiosqlite para CLI async?
- [ ] ¿Configurar Litestream para backups?
