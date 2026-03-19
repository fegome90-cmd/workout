# ADR-001: Warm-up Block Architecture

**Status:** Aprobado
**Fecha:** 2026-03-19
**Decidido por:** Análisis secuencial + verificación

## Contexto

Los programas de entrenamiento tienen fases de warm-up (mobility + movement prep) ANTES del Block A. En el schema actual no hay representación de warm-ups. Los datos de Strength Evolution, KBOMG y 88kg perdieron su warm-up al indexar.

Programas afectados:
- Strength Evolution: 2-3 mobility drills + 2-3 movement prep por día
- KBOMG: Shoulder CARs o Hip Mobility 5 min por día
- 88kg: Hip/ankle/shoulder mobility por sesión

## Opciones evaluadas

| Opción | Schema | CLI | Queryable | Risk |
|--------|--------|-----|-----------|------|
| A: Notes only | Sin cambios | Sin cambios | No | Ninguno |
| B: Nuevo block_type | Nuevo block_type seq=0 | Toca cli.py (hardcoded) | Sí | Alto |
| C: Tabla separada (rutinas.sql) | warmup_exercises TEXT PK | Nuevo comando | Sí | Medio |
| D: En Block A | Sin cambios | Se muestra | Sí (contaminado) | Medio |
| **E: Link table + exercises existentes** | **day_warmup_templates** | **--warmup flag opcional** | **Sí** | **Bajo** |

## Decisión: Opción E

**day_warmup_templates** como tabla link entre day_templates y exercises.

```sql
CREATE TABLE day_warmup_templates (
    id INTEGER PRIMARY KEY,
    day_template_id INTEGER NOT NULL,    -- FK day_templates
    exercise_id INTEGER NOT NULL,        -- FK exercises (category='conditioning')
    sets INTEGER DEFAULT 1,
    reps_per_set INTEGER,                -- NULL si es duration-based
    duration_seconds INTEGER,            -- NULL si es rep-based
    sequence_order INTEGER NOT NULL,
    notes TEXT,
    FOREIGN KEY (day_template_id) REFERENCES day_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id)
);
```

Warm-up exercises se agregan a la tabla `exercises` con `category='conditioning'`.

## Consecuencias

| Positivo | Negativo |
|----------|----------|
| Warm-ups queryables e indexables | Una tabla nueva para mantener |
| Backward compatible (sin flag = igual que antes) | Hay que seedear warm-ups por programa |
| No toca block_types ni block_exercise_templates | CLI necesita --warmup flag |
| Separación limpia via link table | |
| Usa exercises existentes (sin TEXT PK mismatch) | |

## Implementación

```
Migration 012:
  1. CREATE day_warmup_templates
  2. Add 8 warm-up exercises (category='conditioning')
  3. Seed Strength Evolution warm-ups (5 days × 3 drills)
  4. Seed KBOMG warm-ups (4 days × 1-2 drills)
  5. Seed 88kg warm-ups (2 sessions × 2 drills)

cli.py:
  6. Add --warmup flag to day command
  7. Query + render day_warmup_templates before Block A when flag is set
```
