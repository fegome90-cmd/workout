# PLAN: Indexar Training Data a BD sin romper el CLI

**Fecha:** 2026-03-19
**Estado:** ✅ **COMPLETADO**
**Skills aplicados:** database-migrations, sqlite-ops, python-cli-patterns, skills-hub

---

## Problema

Tenemos ~110 ejercicios extraídos de PDFs y 5 programas/rutinas en markdown (`docs/training_data/`). Pero el sistema actual tiene limitaciones:

1. **Solo 23 ejercicios** en la tabla `exercises`, **34** en `exercise_dictionary`
2. **Solo 1 week template** (Week A) con 4 días de trabajo
3. **El generator.py NO funciona** - referencia 4 tablas que no existen:
   - `muscle_groups`, `exercise_muscles`, `training_cycles`, `workout_presets`
4. **Sin soporte para formatos** de entrenamiento (EMOM, AMRAP, Ladders, Complejos)
5. **Sin bloque de warm-up** en el schema - el CLI solo tiene Block A + Accessory + Block B

## Constraints (NO negociables)

| Regla | Razón |
|-------|-------|
| NO modificar `cli.py` comandos existentes | `week`, `day`, `exercises`, `log`, `history` deben seguir funcionando |
| NO cambiar las 4 categorías de exercises | CHECK constraint: `ballistic`, `grind`, `accessory`, `conditioning` |
| NO cambiar los 3 block types existentes | id=1 (A), id=2 (accessory), id=3 (B) |
| NO cambiar `finisher_templates` subsecciones | A, B, C, D con emphasis predefinidos |
| SIEMPR PRAGMA foreign_keys=ON | Integridad referencial |
| SIEMPRE backup antes de writes masivos | Patrón de database-migrations skill |
| Migraciones numeradas secuencialmente | 008, 009, 010... continuando desde migraciones existentes |

---

## FASE 1: Datos que SÍ caben sin tocar schema

**Objetivo:** Poblar exercises, exercise_dictionary, week_templates, day_templates, block_exercise_templates, finisher_templates, weight_recommendations

**Migration:** `008_seed_training_data.sql`

### 1.1 exercises (~87 INSERTs nuevos)

Mapeo de categorías EXERCISE_INDEX → BD:

| Categoría KB | Categoría BD | Ejemplos |
|--------------|-------------|----------|
| Ballistic | `ballistic` | Swing, Snatch, Clean, Thruster, Dead Stop Swing |
| Grind | `grind` | Deadlift, Strict Press, Windmill, TGU, Halo, Floor Press |
| Squat | `grind` | Goblet, Front Rack, Cossack, Bulgarian, Kang |
| Hinge (non-ballistic) | `grind` | RDL, Sumo DL, Suitcase DL, Kickstand DL |
| Pull | `accessory` | Row, Renegade Row, Ring Row, Face Pull |
| Core/Stability | `accessory` | Plank, Side Plank, Ab Rollout, Hanging Leg Raise |
| Accessory/Isolation | `accessory` | Bicep Curl, Lateral Raise, Tate Press, Hammer Curl |
| Carry | `conditioning` | Farmer's Carry, Rack Carry, Overhead Carry |
| Warm-up/Mobility | `conditioning` | Shoulder CARs, Hip Mobility, Band Pull Aparts |
| Complexes | `ballistic` | Lightning Complex, Somersault Squat |

**equipment + weight_type mapping:**
- KB sin especificar → `kettlebell`, `single`
- Double KB / DBL KB → `kettlebell`, `double`
- Rings → `rings`, `bodyweight`
- Bar → `bar`, `bodyweight`
- Bodyweight → `bodyweight`, `bodyweight`
- Mixed → `mixed`, `single`

### 1.2 exercise_dictionary (~87 INSERTs)

Cada ejercicio nuevo necesita:
- `canonical_name` (debe coincidir con `exercises.name`)
- `aliases` (JSON array con variantes encontradas en PDFs)
- `movement_pattern` (de EXERCISES_BY_MOVEMENT_PATTERN.md)
- `primary_muscles` (JSON array, del conocimiento de Hartle)
- `equipment_type`
- `description`
- `is_verified = 1`

### 1.3 week_templates (~5 INSERTs)

| ID | Name | Description |
|----|------|-------------|
| 2 | Strength Evolution | 10 weeks, 5 days/week, I.A.H. Training 2023 |
| 3 | KBOMG Vol 1 | 8 weeks, 4 days/week, Joe Daniels |
| 4 | KBOMG Vol 2 | Progressive, 4 days/week, Joe Daniels |
| 5 | 2D-1R Rotativo | 2 days on / 1 rest, scoring system |
| 6 | 88kg Optimized | 2-day split for 88kg/178cm male |

### 1.4 day_templates + day_block_templates + block_exercise_templates

Para cada programa, se crean los días y se mapean al formato Block A / Accessory / Block B.

**Mapping strategy por programa:**

**Strength Evolution (week_id=2):**
```
Día 1 (Piernas):  Block A = Deadlift, RDL, Split Stance DL, Hike to Swing
                   Accessory = Adductor Windmill
                   Block B = A: Practice (Snatch), B: Shoulders (Press), C: Legs (Squat)

Día 2 (Upper):    Block A = Swings, Half Kneeling Press, Halo Squat, Bridge Press
                   Accessory = Dual Row
                   Block B = A: Practice (Clean), B: Shoulders (Pushup), C: Conditioning (March)

Día 3 (Snatch):   Block A = Front Rack Squat, Goblet B Stance, Cossack, Rear Foot Split
                   Accessory = Reverse Grip Row
                   Block B = A: Strength (Press), B: Practice (Floor Press), C: Legs (Lunge)

Día 4 (Deadlift): Block A = Dual Split Step DL, Crossbody Racked SS, Dual Rev Lunge, Kang
                   Accessory = Split Stance Row
                   Block B = A: Strength (Press), B: Practice (Z Press), C: Legs (Lateral Raise)

Día 5 (Push):     Block A = American Swings, RDL Squat, Get Up Press, Walking Lunges
                   Accessory = Chest Press
                   Block B = A: Practice (Fly), B: Shoulders (Pullover), C: Conditioning (March)
```

**KBOMG Vol 1 (week_id=3):**
```
Día A (TORSO):    Block A = Snatch+TGU complex → Half Snatch, Swing
                   Accessory = Ring Row
                   Block B = A: Practice (Somersault Squat), B: Shoulders (OH Hold), C: Legs (Swing)

Día B (HIP/LC):   Block A = Double KB Swing, Clean
                   Accessory = Ring Row
                   Block B = A: Practice (Long Cycle), B: Shoulders (Press), C: Legs (Goblet)

Día C (LEGS):     Block A = Rack Squat, Swing
                   Accessory = Pull-up
                   Block B = A: Strength (Push Press), B: Practice (Clean & Press), C: Legs (Goblet)

Día D (BACK):     Block A = Row, Bent Over Row
                   Accessory = Pull-up
                   Block B = A: Practice (Half Snatch), B: Shoulders (Pullover), C: Conditioning (OH Hold)
```

**2D-1R (week_id=5):**
```
Día A:            Block A = Deadlift, Swing, Staggered DL, Goblet Squat
                   Accessory = Ring Row
                   Block B = A: Practice (Thruster), B: Shoulders (Windmill), C: Conditioning (Plank)

Día B:            Block A = RDL, Bulgarian SS, Reverse Lunge, Hip Thruster
                   Accessory = Ring Row
                   Block B = A: Practice (Snatch), B: Shoulders (Goblet), C: Legs (Plank)
```

**88kg Optimized (week_id=6):**
```
Sesión 1:         Block A = Front Squat, KB Deadlift, Snatch, Windmill
                   Accessory = Pull-up
                   Block B = A: Practice (Clean), B: Shoulders (Plank), C: Legs (Hanging Leg Raise)

Sesión 2:         Block A = Strict Press, Pull-up, Clean, Windmill
                   Accessory = Ring Row
                   Block B = A: Practice (Clean), B: Shoulders (Side Plank), C: Conditioning (Farmer's Carry)
```

### 1.5 finisher_templates

Subsecciones A/B/C/D con emphasis:
- **A: Practice** - Ejercicio técnico con peso medio
- **B: Shoulders** - Press/hold work
- **C: Legs** - Squat/lunge/march
- **D: Conditioning** - Swings, carries, timed work (solo donde aplique)

### 1.6 weight_recommendations

Pesos por programa y tipo de sesión:
- Strength Evolution: 16-24kg (según ejercicio y fase)
- KBOMG: 16-24kg medium, 24-32kg heavy
- 2D-1R: 16-20kg medium, 24-32kg heavy
- 88kg: según %1RM del programa

---

## FASE 2: Tablas faltantes del Generator

**Objetivo:** Habilitar `generator.py` (muscles, pattern, presets, build, cycle)

**Migration:** `009_add_generator_tables.sql`

### 2.1 muscle_groups

```sql
CREATE TABLE IF NOT EXISTS muscle_groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT CHECK(category IN ('upper', 'lower', 'core', 'full_body')),
    description TEXT
);
```

**Seed data (15 grupos):**
```
abs, calves, glutes, hamstrings, posterior_chain, quads,
back, biceps, chest, grip, shoulders, triceps, core, full_body, obliques
```

### 2.2 exercise_muscles

```sql
CREATE TABLE IF NOT EXISTS exercise_muscles (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL,
    muscle_group_id INTEGER NOT NULL,
    emphasis TEXT CHECK(emphasis IN ('primary', 'secondary', 'tertiary')),
    FOREIGN KEY (exercise_id) REFERENCES exercises(id) ON DELETE CASCADE,
    FOREIGN KEY (muscle_group_id) REFERENCES muscle_groups(id),
    UNIQUE(exercise_id, muscle_group_id)
);
```

**Mapping desde Hartle Ch2-Ch10 + EXERCISE_INDEX:**
- Cada ejercicio mapeado a 1-3 muscle groups con emphasis
- Ejemplo: `Swing → (glutes, primary), (hamstrings, primary), (core, secondary)`

### 2.3 training_cycles + cycle_weeks

```sql
CREATE TABLE IF NOT EXISTS training_cycles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    duration_weeks INTEGER NOT NULL,
    goal TEXT,
    cycle_type TEXT DEFAULT 'mesocycle',
    status TEXT CHECK(status IN ('planned', 'active', 'completed', 'cancelled')) DEFAULT 'planned',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS cycle_weeks (
    id INTEGER PRIMARY KEY,
    cycle_id INTEGER NOT NULL,
    week_number INTEGER NOT NULL,
    focus TEXT,
    week_template_id INTEGER,
    FOREIGN KEY (cycle_id) REFERENCES training_cycles(id) ON DELETE CASCADE,
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id)
);
```

### 2.4 workout_presets

```sql
CREATE TABLE IF NOT EXISTS workout_presets (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    goal TEXT CHECK(goal IN ('strength', 'hypertrophy', 'endurance', 'technique', 'fat_loss')),
    duration_minutes INTEGER,
    intensity_level TEXT CHECK(intensity_level IN ('low', 'medium', 'high')),
    target_muscles TEXT,    -- JSON array
    avoid_muscles TEXT,     -- JSON array
    block_a_rounds INTEGER DEFAULT 5,
    block_a_rest_seconds INTEGER DEFAULT 120,
    accessory_sets INTEGER DEFAULT 5,
    accessory_reps INTEGER DEFAULT 8,
    block_b_finishers INTEGER DEFAULT 3,
    created_at TEXT DEFAULT (datetime('now'))
);
```

**Presets iniciales (4):**
| Name | Goal | Target | Avoid |
|------|------|--------|-------|
| Push Day | strength | shoulders, triceps, chest | legs |
| Pull Day | strength | back, biceps, grip | legs |
| Leg Day | strength | quads, glutes, hamstrings | shoulders |
| Full Body | endurance | full_body, core | (none) |

---

## FASE 3: Warm-up block (OPCIONAL - evaluar)

**Objetivo:** Los programas de Strength Evolution tienen Mobility + Movement Prep que no caben en Block A

**Opciones:**

**Opción A (Mínima):** No agregar tabla. Los warm-ups van en `day_templates.notes` como texto.
- Ventaja: No toca schema, no rompe nada
- Desventaja: No son consultables/indexables

**Opción B (Tabla separada):** Crear `warmup_exercises` + `day_warmup_templates`
- Ventaja: Consultable, reusable, el schema de `rutinas.sql` ya lo define
- Desventaja: El CLI no lo muestra (requiere modificación de `cli.py`)

**Opción C (Reusar block_types):** Agregar block_type `warmup` (id=4, seq=0)
- Ventaja: Se puede mostrar en `cli.py day` sin cambios mayores
- Desventaja: Rompe la numeración hardcodeada `BLOCK_TYPE_MAIN = 1` etc. en `cli.py`

**Recomendación:** Opción A por ahora. Opción B en una fase posterior si se modifica el CLI.

---

## Orden de ejecución

```
0.  Backup: cp data/training.db backups/training.db.pre_index_$(date +%Y%m%d_%H%M%S)

1.  Migration 008: Add exercise_code column + assign codes to existing 23 exercises
    → ALTER TABLE exercises ADD COLUMN code TEXT
    → UPDATE exercises SET code = 'KB1001' WHERE id = 1 (etc.)
    → CREATE UNIQUE INDEX idx_exercises_code
    → Ver PLAN_ID_SCHEMA.md para mapeo completo

2.  Migration 009 (FASE 1 - por prioridad):
    Priority 1: Strength Evolution (week_id=2, ~5 días)
    Priority 2: KBOMG Vol 1 (week_id=3, ~4 días)
    Priority 3: Rutina 2D-1R (week_id=5, ~2 días)
    Priority 4: 88kg Optimized (week_id=6, ~2 días)
    Priority 5: KBOMG Vol 2 (week_id=4, ~4 días)

    Para CADA prioridad:
    a. INSERT exercises nuevos (con code XX Y ZZZ)
    b. INSERT exercise_dictionary (canonical_name, aliases, movement_pattern)
    c. INSERT week_template
    d. INSERT day_templates
    e. INSERT day_block_templates
    f. INSERT block_exercise_templates
    g. INSERT finisher_templates
    h. INSERT weight_recommendations
    i. VERIFICAR: cli.py week -w <id> && cli.py day 1 -w <id>
    j. COMMIT atómico

3.  Migration 010 (FASE 2 - generator tables):
    a. CREATE muscle_groups + seed 15 grupos
    b. CREATE exercise_muscles + mapeo de ejercicios
    c. CREATE training_cycles + cycle_weeks
    d. CREATE workout_presets + seed 4 presets

4.  Verification final:
    - PRAGMA integrity_check → ok
    - PRAGMA foreign_key_check → (empty)
    - cli.py exercises -c ballistic → muestra códigos KBxxxx
    - cli.py week -w 2 → Strength Evolution schedule
    - cli.py day 1 -w 2 → Block A + Accessory + Block B
    - generator.py muscles → lista grupos
    - generator.py pattern hinge → ejercicios de hinge
    - generator.py presets → 4 presets
    - generator.py build --target shoulders,back → genera workout

5.  Commits atómicos por migration (008, 009, 010)
```

---

## Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| IDs chocan con existentes | INSERTs fallan | Usar `INSERT OR IGNORE` + IDs altos (>100) |
| exercise.name UNIQUE violation | Datos duplicados | Verificar contra existentes antes de insertar |
| FK constraint violation | Migration falla | Insertar en orden correcto (padres antes que hijos) |
| CLI muestra datos incorrectos | Usuario confuso | Testear `cli.py day` con cada week_id nuevo |
| generator.py sigue roto | Fase 2 incompleta | Crear tablas FASE 2 antes de testear generator |
| Bloque de warm-up confunde | Futuras expansiones | Documentar en notes de day_template |

---

## Decisiones

| # | Pregunta | Estado | Decisión |
|---|----------|--------|----------|
| 1 | ¿Fase 1 sola o Fase 1+2? | ✅ Resuelto | Fase 1 + 2 juntas |
| 2 | ¿Todos los programas de una? | ✅ Resuelto | Por prioridad: Strength Evolution → KBOMG → 2D-1R → 88kg → KBOMG2 |
| 3 | ¿Warm-up block? | ⏸️ Postpuesto | Requiere análisis más profundo. Por ahora en `day_templates.notes` |
| 4 | ¿Exercise IDs? | ✅ Resuelto | Esquema `XX Y ZZZ`, ver [PLAN_ID_SCHEMA.md](./PLAN_ID_SCHEMA.md) |

## Referencias

| Documento | Propósito |
|-----------|-----------|
| [PLAN_ID_SCHEMA.md](./PLAN_ID_SCHEMA.md) | Diseño del esquema de códigos de ejercicios |
| [AGENTS.md](./AGENTS.md) | Knowledge base con mapeo fuente → BD |
| [EXERCISE_INDEX.md](exercises/EXERCISE_INDEX.md) | ~110 ejercicios únicos para indexar |
| `training_data/infra/schema/core.sql` | Schema actual de la BD |
| `training_data/src/cli.py` | CLI que NO debe romperse |

---

## ✅ Estado Final (2026-03-19)

### Métricas Alcanzadas

| Componente | Antes | Después | Delta |
|------------|-------|---------|-------|
| **Exercises** | 23 | 92 | +69 |
| **Exercise Dictionary** | 34 | 97 | +63 |
| **Week Templates** | 1 | 7 | +6 |
| **Day Templates** | 7 | 29 | +22 |
| **Muscle Groups** | 0 | 15 | +15 |
| **Exercise Muscles** | 0 | 262 | +262 |
| **Workout Presets** | 0 | 4 | +4 |
| **Training Cycles** | 0 | 1 | +1 |

### Migraciones Aplicadas

| Migration | Descripción |
|-----------|-------------|
| 008 | Exercise codes + 69 new exercises + 6 week templates |
| 009 | Generator tables (muscle_groups, workout_presets, exercise_muscles) |
| 010 | Disciplined canonicalization (3-bucket movement pattern) |
| 011 | Complete remaining 13 exercise_muscles mappings |
| 012 | Sync exercise_dictionary with exercises (100% coverage) |

### Verificación Final

```
PRAGMA integrity_check → ok
PRAGMA foreign_key_check → (empty, no violations)
CLI commands: week, day, exercises → ✅ Functional
```

### Skills Utilizados

| Skill | Uso |
|-------|-----|
| `database-migrations` | Safety checklist, rollback patterns |
| `sqlite-ops` | WAL mode, FK enforcement, integrity checks |
| `skills-hub` | Discovery de skills relevantes por fase |
| `article-writing` | Documentación final, changelog |
