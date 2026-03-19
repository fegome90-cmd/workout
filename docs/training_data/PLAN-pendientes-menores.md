# Plan: Pendientes menores

**Fecha:** 2026-03-19
**Estado:** Propuesto

---

## Pendiente 1: Consolidar migrations 008-012

### Estado actual
```
infra/migrations/
├── 001_extraction_schema.sql       (pre-existente)
├── 002_exercise_dictionary.sql     (pre-existente)
├── 003_sample_extraction.sql       (pre-existente)
├── 004_fixes_post_review.sql       (pre-existente)
├── 005_timezone_docs.sql           (pre-existente)
├── 006_fk_constraints.sql          (pre-existente)
├── 007_data_quality.sql            (pre-existente)
├── 008_add_exercise_codes.sql      ← nuestro trabajo
├── 009_seed_strength_evolution.sql ← nuestro trabajo (parcial)
├── 009a_fix_squat_exercises.sql    ← fix rápido
├── 009b_seed_evolution_program.sql ← programa Strength Evolution
├── 009c_seed_kbomg_v1.sql          ← KBOMG Vol 1
├── 009d_seed_2d1r.sql              ← Rutina 2D-1R
├── 009e_seed_88kg_kbomg2.sql       ← 88kg + KBOMG Vol 2
├── 010_generator_tables.sql        ← muscle_groups, exercise_muscles, presets
├── 011_data_quality_cleanup.sql    ← orphaned entries + NULL weights
└── 012_warmup_block.sql            ← day_warmup_templates + warm-ups
```

11 archivos de migraciones nuevas (008-012 + 009a-e). Mucho ruido.

### Estrategia

**NO tocar 001-007** (son pre-existentes, ya aplicadas, no las creamos nosotros).

**Squash 008-012 en un solo archivo:**
```
008_training_data_seed.sql
```

Contenido (todo en un BEGIN/COMMIT):
1. ALTER TABLE exercises ADD COLUMN code TEXT
2. UPDATE codes para 23 ejercicios originales
3. CREATE UNIQUE INDEX idx_exercises_code
4. INSERT ~68 ejercicios nuevos (con codes)
5. UPDATE exercise_dictionary (aliases)
6. INSERT exercise_dictionary entries nuevos
7. INSERT muscle_groups (15 grupos)
8. CREATE exercise_muscles + INSERT mappings (~226 rows)
9. CREATE day_warmup_templates + INSERT (~24 rows)
10. INSERT week_templates (5 nuevos: id 2-6)
11. INSERT day_templates (~19 nuevos)
12. INSERT day_block_templates (~51 nuevos)
13. INSERT block_exercise_templates (~87 nuevos)
14. INSERT finisher_templates (~38 nuevos)
15. INSERT weight_recommendations (~16 nuevos)
16. INSERT training_cycles + cycle_weeks
17. INSERT workout_presets (4)
18. INSERT day_warmup_templates (24)

**Archivos a eliminar después de consolidar:**
- 009, 009a, 009b, 009c, 009d, 009e, 010, 011, 012

**Archivos que quedan:**
```
infra/migrations/
├── 001_extraction_schema.sql
├── 002_exercise_dictionary.sql
├── 003_sample_extraction.sql
├── 004_fixes_post_review.sql
├── 005_timezone_docs.sql
├── 006_fk_constraints.sql
├── 007_data_quality.sql
└── 008_training_data_seed.sql    ← TODO nuestro trabajo consolidado
```

### Riesgo
- Si alguien tiene la BD con 008-012 aplicadas y aplica 008_training_data_seed, fallarán los INSERTs por UNIQUE constraints.
- **Mitigación:** Usar INSERT OR IGNORE + CREATE TABLE IF NOT EXISTS + CREATE INDEX IF NOT EXISTS en la migration consolidada.
- **Mitigación adicional:** Guardar los archivos originales en `infra/migrations/_archive/` por si acaso.

### Pasos
1. Crear `infra/migrations/_archive/` y mover 008-012 ahí
2. Dump del schema + datos actuales como referencia
3. Generar `008_training_data_seed.sql` con todo el contenido de 008-012
4. Testear con BD limpia (desde 001-007 + 008)
5. Verificar integridad + CLI + Generator

---

## Pendiente 2: Rutina Volumen IEE

### Contenido (de `personal_routines/02-volumen-iee-control.md`)
Dos sesiones de ejemplo con formatos EMOM, escaleras y gym-style.

**Sesión 1 (Fuerza):**
| Ejercicio | Formato | Reps |
|-----------|---------|------|
| Front Squat | 5×5 | 25 |
| KB Deadlift | 4×4 | 16 |
| KB Snatch | EMOM 15' | 45 |
| KB Windmill + Plank | Desc 5-2 | ~14+14 |
| Hanging Leg Raise | 3×8 | 24 |
| Ab Wheel Roll-Out | 2×8 | 16 |

**Sesión 2 (Empuje/Tracción):**
| Ejercicio | Formato | Reps |
|-----------|---------|------|
| Strict Press | 5×5 | 25 |
| Strict Pull-Up | 4×5 | 20 |
| KB Clean | EMOM 15' | 45 |
| KB Thruster + Ring Row | Asc 2-4-6-8 | 20+20 |
| Side Plank | 2×40s/side | timed |
| Farmer's Carry | 3×30s | timed |

### Ejercicios necesarios
Todos ya existen en la BD:
- Front Squat (KB2001) ✅
- KB Deadlift (KB1012) ✅
- KB Snatch (KB1004) ✅
- KB Windmill (KB6003) ✅
- Plank Hold (BW7006) ✅
- Hanging Leg Raise (BR6001) ✅
- Ab Rollout (BW6003) ✅
- Strict Press (KB3001) ✅
- Pull-up (BR4001) ✅
- KB Clean (KB1003) ✅
- KB Thruster (KB3013) ✅
- Ring Row (RG4001) ✅
- Side Plank (en exercises, no existe aún) → **nuevo: BW7008**
- Farmer's Carry (KB5001) ✅

**1 ejercicio nuevo:** Side Plank

### Esquema
```
week_template: "Volumen IEE" (id=7)
  Day 1: Fuerza (work, training_type=Strength)
  Day 2: Rest
  Day 3: Empuje/Tracción (work, training_type=Daily Work)
  Day 4: Rest
```

### Migration
```
013_seed_volumen_iee.sql
  1. INSERT Side Plank exercise (BW7008)
  2. INSERT exercise_muscles for Side Plank
  3. INSERT week_template (id=7)
  4. INSERT day_templates (2 work + 2 rest)
  5. INSERT day_block_templates + block_exercise_templates + finisher_templates
  6. INSERT day_warmup_templates (optional)
```

### Pasos
1. Ejecutar migration 013
2. Verificar `cli.py week -w 7` y `cli.py day 1 -w 7`
3. Verificar `cli.py day 3 -w 7`

---

## Orden de ejecución

```
1. Pendiente 2 (Volumen IEE) - rápido, 1 migration
2. Pendiente 1 (Consolidar) - más trabajo, requiere backup + testing
```

Razón: Hacer Volumen IEE primero, DESPUÉS consolidar todo junto (008-013 en un solo archivo).
