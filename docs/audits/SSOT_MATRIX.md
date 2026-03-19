# Matriz SSOT Operativa — Workout Repository

**Fecha:** 2026-03-19
**Alcance:** parser, schema, templates, logging, analytics, frontend
**Objetivo:** Cerrar ambigüedad entre capas definiendo fuente de verdad única para cada entidad

---

# 1. Veredicto

El repo tiene **dos bases de datos no sincronizadas** (`kettlebell/data/workouts.db` y `training_data/training.db`), **dos parsers con lógica divergente** (`post_parser.py` v1 y `reddit_parser_v2.py` v2), y **un frontend que consume datos mock** sin conexión a ninguna DB.

**No existe SSOT.** Cada entidad tiene entre 2 y 4 definiciones competidoras:
- `Exercise` existe en 3 schemas con campos diferentes
- `movement_pattern` tiene 3 conjuntos de valores incompatibles
- `role_in_session` se hardcodea a `"main_circuit"` en los 3 puntos donde se escribe
- `volume_load` se calcula pero nunca se agrega ni se reporta
- `Week/Microcycle` solo existe en `training_data` como template estático, sin lógica de progresión

**Las métricas que NO pueden calcularse con la data actual:**
- Volumen por sesión (existe por ejercicio, no se agrega)
- Volumen por semana (no hay agregación)
- Densidad (work_time nunca se llena)
- Intensidad (% 1RM, no hay referencia)
- Fatiga / monotonía / strain (no hay campos)
- Balance por patrón (movement_pattern es inconsistente)

**Las métricas que SÍ pueden calcularse:**
- Reps totales por ejercicio
- Load por ejercicio (si load_raw fue parseado correctamente)
- Conteo de ejercicios por sesión/bloque

---

# 2. Matriz SSOT

## 2.1 Entidades principales

| Entidad | Owner actual | Fuente de verdad | Archivos que llenan | Archivos que consumen | Estado real | Evidencia | Riesgo planificación |
|---------|-------------|-----------------|--------------------|-----------------------|-------------|-----------|---------------------|
| **Exercise** | Duplicado | Ninguna clara | `training_data/infra/seeds/week_a.sql` (28 ejercicios), `exercise_dictionary` (aliases), `exercise_normalizer.py` (30 ejercicios) | `generator.py` (lee exercises), `cli.py` (lee exercises), `block_a.py` (hardcode nombres) | **Duplicado** | Tres catálogos independientes: seed SQL (28), dictionary SQL (30+), normalizer Python (30). No comparten IDs. | Alto — sin catálogo único, la selección dinámica es imposible |
| **Block** | Duplicado | Ninguna clara | `kettlebell/scripts/db/schema.py` → block_summary (siempre "main"), `training_data/infra/schema/core.sql` → block_types (A, accessory, B), `001_extraction_schema.sql` → extracted_blocks (7 tipos) | `pipeline.py` (escribe block_summary), `cli.py day` (lee block_types), `integrate_reddit_data.py` (escribe extracted_blocks) | **Duplicado** | Tres definiciones de block con valores incompatibles. kettlebell: siempre "main". training_data core: A/accessory/B. training_data extraction: main/accessory/finisher/mixed/conditioning/stability. | Alto — sin bloque unificado, no hay secciones |
| **Session** | Duplicado | Ninguna clara | `kettlebell/scripts/db/schema.py` → session_summary, `training_data/infra/schema/core.sql` → training_sessions, `001_extraction_schema.sql` → extracted_sessions | `pipeline.py` (escribe session_summary), `cli.py log` (escribe training_sessions), `integrate_reddit_data.py` (escribe extracted_sessions) | **Duplicado** | Tres tablas de sesión en dos DBs. session_summary tiene reddit_url como PK. training_sessions tiene date como campo principal. extracted_sessions tiene session_id (K001) como PK. | Alto — no hay forma de saber cuál es la sesión "real" |
| **Week/Microcycle** | Latente | training_data | `training_data/008_workout_generator.sql` → training_cycles + cycle_weeks | `generator.py cycle` (crea ciclos, no los usa) | **Latente/no poblado** | Schema existe con cycle_weeks (week_number, focus, intensity_target, volume_target). Pero: (1) volume_target nunca se calcula, (2) no hay sesiones asociadas a cycle_weeks, (3) no hay progresión. | Medio — sin ciclos, no hay periodización |

## 2.2 Capacidades derivadas

| Capacidad | Owner actual | Fuente de verdad | Archivos que llenan | Archivos que consumen | Estado real | Evidencia | Riesgo planificación |
|-----------|-------------|-----------------|--------------------|-----------------------|-------------|-----------|---------------------|
| **movement_pattern** | Duplicado | Ninguna clara | `exercise_normalizer.py` (9 valores), `integrate_reddit_data.py` (6 valores divergentes), `001_extraction_schema.sql` (12 valores en CHECK constraint) | `post_parser.py:149` (usa normalizer), `integrate_reddit_data.py:159` (usa su propia función), `generator.py pattern` (lee exercise_dictionary) | **Contradictorio** | "press" vs "press_vertical" vs "press_horizontal". "core" vs "core_stability". "cardio" vs "conditioning". Ningún código reconcilia. | Crítico — sin patrones consistentes, el filtrado es inútil |
| **role_in_session** | Duplicado | Ninguna clara | `post_parser.py:150` (hardcode "main_circuit"), `integrate_reddit_data.py:179` (hardcode "main_circuit"), `kettlebell/scripts/db/schema.py` (CHECK: 5 valores), `001_extraction_schema.sql` (CHECK: 7 valores) | `crud.py:92` (inserta), `integrate_reddit_data.py:166` (inserta) | **Latente/no poblado** | Schema soporta 5-7 valores. Parser SIEMPRE escribe "main_circuit". Los otros valores (accessory, finisher, prep, mobility) existen en CHECK constraint pero nunca se usan. | Crítico — sin rol, no hay distinción entre bloques |
| **volume_load** | Desconectado | kettlebell | `volume_calculator.py` (calcula), `post_parser.py:142` (llama), `schema.py` (campo), `crud.py:95` (inserta) | NINGUNO lee volume_load para reportar | **Desconectado** | Se calcula y se guarda en exercise_detail.volume_load_external_kg. Pero: (1) pipeline.py no lo agrega por sesión, (2) CLI no lo muestra, (3) no hay query de volumen por semana. El campo existe pero es un callejón sin salida. | Alto — métrica clave que se calcula pero no se usa |
| **duration** | Latente | Ninguna | `kettlebell/scripts/db/schema.py` → work_time_raw, duration_total_raw. `training_data/infra/schema/core.sql` → duration_seconds en session_sets y finisher_templates | NINGUNO llena work_time_raw. pipeline.py llena duration_total_raw como None. training_data seed tiene duration_seconds en finishers. | **Latente/no poblado** | work_time_raw nunca se llena → density nunca se calcula. duration_total_raw siempre None. duration_seconds solo en finisher_templates (seed), no en sesiones reales. | Medio — sin duración, no hay densidad |
| **rpe** | Latente | training_data | `training_data/infra/schema/core.sql` → rpe en session_sets (CHECK 1-10) | `cli.py log` (no llena rpe por set). Solo energy_level por sesión. | **Latente/no poblado** | Schema tiene rpe a nivel set. Pero: (1) el CLI solo pide energy_level por sesión, (2) no hay flujo que llene rpe por ejercicio, (3) el parser de Reddit no extrae RPE. | Medio — sin RPE, no hay carga interna |
| **block_summary** | SSOT parcial | kettlebell | `kettlebell/scripts/db/schema.py` → block_summary. `crud.py:68` (inserta). `post_parser.py` (genera bloques) | `pipeline.py:145` (lee), `export_to_json` (exporta) | **SSOT parcial** | Se llena y se lee, pero block_type siempre "main". No se distinguen bloques. | Alto — datos existen pero son planos |
| **session_summary** | SSOT parcial | kettlebell | `kettlebell/scripts/db/schema.py` → session_summary. `crud.py:36` (inserta) | `pipeline.py:101,138` (lee), `export_to_json` (exporta) | **SSOT parcial** | Se llena y se lee. Pero: (1) duration_total_raw siempre None, (2) avg_hr_raw nunca se llena, (3) no hay métricas derivadas. | Medio — existe pero sin datos de calidad |

## 2.3 Parsers

| Parser | Owner | Qué produce | Qué consume | Estado real | Evidencia |
|--------|-------|-------------|-------------|-------------|-----------|
| **post_parser.py (v1)** | kettlebell | exercise_detail + block_summary + session_summary en workouts.db | `pipeline.py` (pipeline A) | **Activo pero limitado** | Se usa en pipeline.py. Llena exercise_detail con movement_pattern, volume_load. Pero role_in_session hardcodeado, block_type siempre "main". |
| **reddit_parser_v2.py (v2)** | kettlebell | ParseResult con exercises, blocks, rejected | NINGUNO en pipeline activo | **Implementado pero desconectado** | Tiene block_hint detection, confidence scoring, 5-stage parsing. Pero: (1) pipeline.py NO lo usa, (2) output hardcodea type="main" igual que v1, (3) integrate_reddit_data.py lo llama pero tiene su propio mapeo. |
| **integrate_reddit_data.py** | training_data | extracted_sessions + extracted_blocks + extracted_exercises en training.db | Solo se ejecuta manualmente | **Activo pero divergente** | Llama reddit_parser_v2 pero ignora su output de bloques. Tiene su propio map_movement_pattern() que diverge de exercise_normalizer.py. Mapea role_in_session="main_circuit" hardcodeado. |

## 2.4 Frontend

| Contrato | Owner | Qué espera | Qué recibe | Estado real | Evidencia |
|----------|-------|-----------|------------|-------------|-----------|
| **WorkoutDay** | Frontend mock | prep: PrepExercise[], work: WorkoutBlock[] | NINGUNO — datos hardcoded en mockProgram.ts | **Desconectado** | TypeScript types definidos pero sin adapter de datos. No hay endpoint, no hay import de DB. |
| **WorkoutBlock** | Frontend mock | name, detail, tag (FINISHER/HEAVY/MAIN/MOBILITY/RECOVERY) | NINGUNO | **Desconectado** | Tags no corresponden a ningún schema. "HEAVY" no existe en block_types. "MOBILITY" no existe en role_in_session. |
| **PrepExercise** | Frontend mock | name, note, reps, sets | NINGUNO | **Desconectado** | McGill Big 3 hardcodeado. No hay tabla de warmup en kettlebell DB. training_data tiene warmup_exercises pero no se conecta. |

---

# 3. Rupturas end-to-end críticas

## Ruptura 1: Parser → Block type

```
post_parser.py detect_block_label() → NUNCA SE LLAMA
reddit_parser_v2.py block_hint → SE CALCULA, SE DESCARTA
integrate_reddit_data.py block_hint → SE IGNORA, type="main" hardcodeado

Resultado: TODOS los ejercicios van a un solo bloque "main"
```

**Evidencia:** `post_parser.py:77-93` (definida, testeada, nunca llamada). `reddit_parser_v2.py:403` (type="main" hardcodeado). `integrate_reddit_data.py:179` (role_in_session="main_circuit" hardcodeado).

## Ruptura 2: Parser → Volume aggregation

```
volume_calculator.py → exercise_detail.volume_load_external_kg (se llena)
                    → NINGÚN CÓDIGO agrega por sesión
                    → NINGÚN CÓDIGO agrega por semana
                    → NINGÚN CÓDIGO lo muestra en CLI/UI

Resultado: Volumen se calcula pero es un callejón sin salida
```

**Evidencia:** `crud.py:95` (inserta volume_load_external_kg). `pipeline.py` (no hay query de agregación). `cli.py` (no muestra volumen).

## Ruptura 3: Schema → Parser (dos DBs)

```
kettlebell/scripts/db/schema.py → workouts.db (exercise_detail, block_summary, session_summary)
training_data/infra/schema/core.sql → training.db (exercises, extracted_*, training_sessions)

Resultado: Dos DBs con datos parcialmente solapados, sin sincronización
```

**Evidencia:** `pipeline.py:173` (DB_PATH="data/workouts.db"). `training_data/src/cli.py:37` (DB_PATH="data/training.db").

## Ruptura 4: movement_pattern inconsistencia

```
exercise_normalizer.py → 9 valores: hinge, press, squat, pull, push, core, cardio, mixed, carry
integrate_reddit_data.py → 6 valores: hinge, press_vertical, pull, squat, core_stability, unknown
001_extraction_schema.sql → 12 valores: hinge, press_vertical, press_horizontal, squat, pull, carry, rotation, core_stability, conditioning, odd_object, complex_mixed, unknown

Resultado: Tres conjuntos incompatibles. Filtrar por "press" no devuelve "press_vertical"
```

**Evidencia:** `exercise_normalizer.py:52-96` (MOVEMENT_PATTERN_MAP). `integrate_reddit_data.py:121-134` (map_movement_pattern). `001_extraction_schema.sql:128-132` (CHECK constraint).

## Ruptura 5: Frontend → Backend

```
mockProgram.ts → WorkoutBlock con tags (HEAVY, MAIN, FINISHER, MOBILITY, RECOVERY)
kettlebell DB → block_summary con block_type (siempre "main")
training_data DB → block_types (A, accessory, B)

Resultado: Ningún schema produce los tags que el frontend espera
```

**Evidencia:** `mockProgram.ts:1` (WorkoutBlockTag). `schema.py:44-57` (block_summary). `core.sql:33-39` (block_types).

---

# 4. Duplicidades/competencias entre capas

| Capa A | Capa B | Entidad | Conflicto |
|--------|--------|---------|-----------|
| `kettlebell/scripts/db/schema.py` | `training_data/infra/schema/core.sql` | Exercise | Diferentes campos, diferentes PKs, diferentes DBs |
| `kettlebell/scripts/db/schema.py` | `training_data/001_extraction_schema.sql` | Exercise | exercise_detail vs extracted_exercises — mismos datos, tablas diferentes |
| `exercise_normalizer.py` | `integrate_reddit_data.py` | movement_pattern | 9 valores vs 6 valores, incompatibles |
| `post_parser.py` | `reddit_parser_v2.py` | Parser | Dos parsers que hacen lo mismo con lógica diferente |
| `pipeline.py` | `integrate_reddit_data.py` | Pipeline | Dos pipelines que escriben a DBs diferentes |
| `training_data/infra/schema/core.sql` | `training_data/001_extraction_schema.sql` | Session/Bloque | core.sql (template-based) vs 001 (extraction-based) — dos modelos de sesión en la misma DB |
| `mockProgram.ts` | Todos los schemas | Tags/types | Frontend espera tags que ningún backend produce |

---

# 5. Ruta mínima única de datos recomendada

Para tener una ruta única, se necesita tomar estas decisiones:

## Paso 1: Elegir DB autoritativa

**Recomendación:** `training_data/training.db`
- Tiene schema más completo (exercises, block_types, day_templates, training_cycles, workout_presets)
- Tiene seed data real (28 ejercicios, Week A completa)
- Tiene generator.py con selección dinámica
- kettlebell/data/workouts.db es solo un pipeline de extracción de Reddit

## Paso 2: Elegir parser autoritativo

**Recomendación:** `reddit_parser_v2.py` (v2) + eliminar `integrate_reddit_data.py` como mapper
- v2 tiene confidence scoring, block_hint detection, 5-stage parsing
- Eliminar `map_movement_pattern()` de integrate_reddit_data.py
- Usar un solo `movement_pattern_map` compartido

## Paso 3: Unificar movement_pattern

**Recomendación:** Adoptar los 12 valores del CHECK constraint de `001_extraction_schema.sql`
- Es el set más completo
- Agregar "carry" y "rotation" que faltan en exercise_normalizer.py
- Eliminar "press" (usar "press_vertical" o "press_horizontal")
- Eliminar "core" (usar "core_stability")
- Eliminar "cardio" (usar "conditioning")

## Paso 4: Activar detección de bloques

**Recomendación:** Usar block_hint de v2 para asignar role_in_session real
- Si block_hint="accessory" → role_in_session="accessory_strength"
- Si block_hint="finisher" → role_in_session="finisher"
- Si block_hint="prep" → role_in_session="warmup"
- Si block_hint="main" → role_in_session="main_circuit"

## Paso 5: Conectar volumen a reportes

**Recomendación:** Agregar query de agregación
- SUM(volume_load_external_kg) GROUP BY session_id → volumen por sesión
- SUM(volume_load_external_kg) GROUP BY week → volumen por semana (requiere asociar sesiones a weeks)

## Paso 6: Contrato frontend

**Recomendación:** Definir adapter que mapee training_data → WorkoutDay
- block_types "A" → tag "MAIN"
- block_types "accessory" → tag "MAIN" (o crear tag nuevo)
- block_types "B" → tag "FINISHER"
- warmup → prep
- O cambiar el frontend para que consuma el schema real

---

# 6. Top 5 decisiones que hay que tomar antes de implementar nada

## Decisión 1: ¿Una DB o dos?

**Opción A:** Unificar en `training_data/training.db`. Migrar datos de `workouts.db`. Eliminar kettlebell/scripts/db/.
**Opción B:** Mantener dos DBs con roles separados (workouts.db = extracción cruda, training.db = datos procesados).
**Opción C:** Mover todo a un tercer schema diseñado desde cero.

**Impacto:** Define dónde vive todo. Sin esta decisión, cualquier implementación es sobre arena.

## Decisión 2: ¿Qué parser vive?

**Opción A:** Solo `reddit_parser_v2.py`. Eliminar `post_parser.py` v1.
**Opción B:** Solo `post_parser.py` v1. Eliminar v2.
**Opción C:** Fusión: v2 para parsing, v1 para volume_calculator + normalizer como módulos compartidos.

**Impacto:** Define cómo se llena la DB. Los dos parsers producen resultados diferentes para el mismo input.

## Decisión 3: ¿Qué valores de movement_pattern?

**Opción A:** Los 12 del CHECK constraint de `001_extraction_schema.sql`.
**Opción B:** Los 9 de `exercise_normalizer.py`.
**Opción C:** Nuevo set diseñado desde el sistema de diseño de sesiones (plano/cadena/patrón).

**Impacto:** Define cómo se filtran ejercicios. Sin esto, el filtrado es inútil.

## Decisión 4: ¿Cómo se conecta el frontend?

**Opción A:** Frontend lee directamente de training.db vía API/bff.
**Opción B:** Pipeline exporta JSON desde training.db → frontend lo importa.
**Opción C:** Frontend mantiene mock data hasta que el backend esté listo.

**Impacto:** Define qué datos llegan al usuario. Sin esto, el frontend es una isla.

## Decisión 5: ¿Cuándo se llena role_in_session?

**Opción A:** El parser lo asigna automáticamente según block_hint.
**Opción B:** El usuario lo indica manualmente (logging).
**Opción C:** Un post-procesador lo clasifica después del parsing (LLM o reglas).

**Impacto:** Define si los bloques se distinguen automáticamente o manualmente. Sin esto, todo es "main_circuit".

---

# Métricas que SÍ pueden calcularse HOY (con datos existentes)

| Métrica | Cómo | Dónde |
|---------|------|-------|
| Reps totales por ejercicio | `total_reps_num` en exercise_detail | kettlebell DB |
| Load por ejercicio | `external_load_per_rep_kg` en exercise_detail | kettlebell DB |
| Volumen por ejercicio | `volume_load_external_kg` en exercise_detail | kettlebell DB |
| Conteo de ejercicios por sesión | COUNT(*) GROUP BY session_id | Ambas DBs |
| Ejercicios por muscle group | JOIN exercise_muscles + muscle_groups | training_data DB |
| Ejercicios por movement_pattern | WHERE movement_pattern = ? | training_data DB (si se unifica) |

# Métricas que NO pueden calcularse HOY

| Métrica | Razón |
|---------|-------|
| Volumen por sesión | volume_load se calcula pero no se agrega (no hay SUM por session_id) |
| Volumen por semana | No hay asociación session → week |
| Densidad | work_time_raw nunca se llena |
| Intensidad (% 1RM) | No hay referencia de 1RM |
| Fatiga / monotony / strain | No hay campos ni cálculos |
| Balance por patrón | movement_pattern inconsistente entre sistemas |
| RPE promedio | rpe no se llena en ningún pipeline |
| Progresión semana a semana | No hay métricas semanales para comparar |
