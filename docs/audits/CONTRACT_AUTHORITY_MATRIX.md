# Matriz de Autoridad Contractual — Workout Repository

**Fecha:** 2026-03-19
**Estado:** Refinamiento de tabla de verdad operativa
**Objetivo:** Fijar qué superficie manda realmente en cada entidad

---

# 1. Veredicto contractual

**Ninguna entidad tiene autoridad contractual clara.** De las 10 entidades analizadas:
- 0 tienen `authority_clear`
- 5 tienen `multi_writer_conflict` (Exercise, Block, Session, movement_pattern, role_in_session)
- 3 tienen `latent_field` (Week/Microcycle, duration, rpe)
- 1 tiene `writer_reader_disconnected` (volume_load)
- 1 tiene `mock_only` (Frontend tags)

**No hay capa de traducción explícita entre ningún par de sistemas.** exercise_normalizer.py canonicaliza nombres de ejercicios, pero no traduce entre los 3 schemas de Exercise. integrate_reddit_data.py tiene map_movement_pattern() pero no reconcilia con exercise_normalizer.py. No hay código que traduzca block_types de core.sql a block_type de schema.py.

**No hay test que certifique ninguna ruta end-to-end.** Los tests existentes verifican: parser de ejercicios individuales (test_parser.py), generators hardcodeados (test_block_a.py), CLI argumentos (test_create_session.py). Ningún test verifica: parser → DB → query → output.

---

# 2. Matriz de autoridad

| Entidad/capacidad | Contract authority | Runtime writer | Runtime transformer | Runtime reader | Conflict arbiter actual | ¿Traducción explícita entre capas? | ¿Hay test que certifique la ruta? | Estado | Evidencia |
|-------------------|-------------------|---------------|-------------------|---------------|------------------------|-------------------------------------|-----------------------------------|--------|-----------|
| **Exercise** | Ninguno — 3 schemas compiten: `exercise_normalizer.py:14-45` (30 ejercicios en dict Python), `training_data/infra/seeds/week_a.sql:28-57` (28 ejercicios INSERT), `training_data/infra/migrations/002_exercise_dictionary.sql` (exercise_dictionary table) | `week_a.sql` (seed INSERT), `exercise_normalizer.py` (in-memory dict), `exercise_dictionary` (migration INSERT) | `exercise_normalizer.py:7-9` (normalize_exercise_name: raw→canonical) | `block_a.py:7-38` (lee dict hardcodeado, NO exercises table), `generator.py:158-180` (SELECT FROM exercises), `cli.py:317-361` (SELECT FROM exercises) | Ninguno — no hay código que decida entre las 3 definiciones | No — normalize_exercise_name() canonicaliza nombres pero no traduce entre schemas | Parcial — `test_parser.py` teste normalizer pero no verifica flujo completo a DB | **multi_writer_conflict** | `exercise_normalizer.py:14` (EXERCISE_CANONICAL_MAP), `week_a.sql:28` (INSERT exercises), `generator.py:158` (SELECT exercises) |
| **Block** | Ninguno — 3 schemas compiten: `schema.py:44-57` (block_summary: main/accessory/finisher/mixed), `core.sql:33-39` (block_types: A/accessory/B), `001_extraction_schema.sql:68-104` (extracted_blocks: main/accessory/finisher/mixed/conditioning/stability) | `crud.py:56-75` (insert_block → block_summary, siempre block_type="main" por defecto), `integrate_reddit_data.py:97-109` (INSERT extracted_blocks), `cli.py` seeds (INSERT day_block_templates) | Ninguno — no hay código que transforme entre block concepts | `pipeline.py:145` (SELECT block_summary), `cli.py:202-214` (SELECT block_types + day_block_templates), `integrate_reddit_data.py:100` (INSERT extracted_blocks) | Ninguno | No | No — no hay test que verifique block flow | **multi_writer_conflict** | `schema.py:48` (CHECK), `core.sql:33` (block_types), `001_extraction_schema.sql:76` (CHECK) |
| **Session** | Ninguno — 3 schemas compiten: `schema.py:62-78` (session_summary, PK=reddit_url), `core.sql:115-127` (training_sessions, PK=autoincrement), `001_extraction_schema.sql:26-62` (extracted_sessions, PK=session_id K001) | `crud.py:22-53` (insert_session → session_summary), `cli.py:364-421` (log → training_sessions), `integrate_reddit_data.py:64-96` (INSERT extracted_sessions) | Ninguno | `pipeline.py:101,138` (SELECT session_summary), `cli.py:425-472` (SELECT training_sessions), `generator.py:448` (INSERT training_cycles reference) | Ninguno | No | Parcial — `test_crud.py` teste insert_session, `test_cli_critical_paths` teste log, pero no verifican cross-DB | **multi_writer_conflict** | `schema.py:62` (session_summary), `core.sql:115` (training_sessions), `001_extraction_schema.sql:26` (extracted_sessions) |
| **Week/Microcycle** | `008_workout_generator.sql:60-90` (training_cycles + cycle_weeks) — única definición | `generator.py:443-475` (INSERT training_cycles + cycle_weeks via cycle command) | Ninguno | `generator.py:478-520` (SELECT training_cycles via cycles command — solo lista, no usa para progresión) | N/A (única definición) | N/A | No — no hay test de ciclos | **latent_field** | `008_workout_generator.sql:60` (training_cycles), `generator.py:448` (INSERT), `generator.py:488` (SELECT pero solo display) |
| **movement_pattern** | Ninguno — 3 definiciones compiten: `exercise_normalizer.py:52-96` (9 valores: hinge/press/squat/pull/push/core/cardio/mixed/carry), `integrate_reddit_data.py:121-134` (6 valores: hinge/press_vertical/pull/squat/core_stability/unknown), `001_extraction_schema.sql:128-132` (CHECK 12 valores) | `post_parser.py:149` (escribe exercise_detail usando normalizer → 9 valores), `integrate_reddit_data.py:159` (escribe extracted_exercises usando map_movement_pattern → 6 valores) | `exercise_normalizer.py:52-96` (MOVEMENT_PATTERN_MAP), `integrate_reddit_data.py:121-134` (map_movement_pattern) — dos transformers no reconciliados | `generator.py:217-230` (filtra por pattern en exercise_dictionary), Nadie lee movement_pattern de exercise_detail para analytics | Ninguno | No — los dos transformers producen valores diferentes para el mismo ejercicio | Parcial — `test_parser.py` teste normalizer pero no verifica consistencia con integrate_reddit_data.py | **multi_writer_conflict** | `exercise_normalizer.py:52` (9 valores), `integrate_reddit_data.py:121` (6 valores), `001_extraction_schema.sql:128` (CHECK 12 valores) |
| **role_in_session** | `schema.py:21` (CHECK: 5 valores) y `001_extraction_schema.sql:133-136` (CHECK: 7 valores) — pero nadie los usa | `post_parser.py:150` (hardcode "main_circuit"), `integrate_reddit_data.py:179` (hardcode "main_circuit") | Ninguno | `crud.py:92` (inserta), `integrate_reddit_data.py:166` (inserta) — NADIE lee role_in_session para ninguna decisión o reporte | N/A (nadie lee, no hay conflicto operativo) | No | No — no hay test que verifique role_in_session values | **latent_field** | `post_parser.py:150` (hardcode), `integrate_reddit_data.py:179` (hardcode), `schema.py:21` (CHECK 5 valores nunca usados) |
| **volume_load** | `volume_calculator.py:24-31` (define cálculo: load × reps) + `schema.py:33` (define campo) — autoridad clara sobre QUÉ es y CÓMO se calcula | `post_parser.py:142` (llama calculate_volume_load), `crud.py:95` (inserta exercise_detail.volume_load_external_kg) | `volume_calculator.py:24-31` (calculate_volume_load), `:34-42` (calculate_system_load) | **NINGUNO** — pipeline.py no agrega por sesión, CLI no muestra, no hay query de reporte | N/A (solo un writer, solo un transformer) | N/A | Parcial — `test_parser.py` teste cálculo pero no verifica que datos lleguen a DB ni se consuman | **writer_reader_disconnected** | `volume_calculator.py:24` (cálculo definido), `crud.py:95` (inserta), `pipeline.py` (no hay aggregation query), `cli.py` (no muestra) |
| **duration** | `schema.py:32` (time_under_work_raw), `:53` (work_time_raw), `:66` (duration_total_raw) + `core.sql:141` (duration_seconds en session_sets/finisher_templates) — múltiples campos sin datos | `post_parser.py:138` (parse_time_duration → time_under_work_raw por ejercicio), pipeline.py NO llena duration_total_raw | `post_parser.py:138` (parse_time_duration) | **NINGUNO** — work_time_raw nunca se llena a nivel bloque, duration_total_raw siempre None, density nunca se calcula | N/A | No | No | **latent_field** | `schema.py:32,53,66` (campos existen), `post_parser.py:138` (parser existe), `pipeline.py` (no llena duration_total_raw) |
| **rpe / internal load** | `core.sql:141` (rpe en session_sets CHECK 1-10) — única definición | **NINGUNO** — cli.py log no pide rpe por set, solo energy_level por sesión | Ninguno | **NINGUNO** | N/A | N/A | No | **latent_field** | `core.sql:141` (campo rpe existe), `cli.py:364` (log command no pide rpe, solo energy) |
| **Frontend WorkoutDay / WorkoutBlock tags** | `mockProgram.ts:1-24` (WorkoutBlockTag type: HEAVY/MAIN/FINISHER/MOBILITY/RECOVERY, WorkoutBlock type, WorkoutDay type) — autarquía total del frontend | `mockProgram.ts:26-113` (hardcoded array workoutWeek) | Ninguno | `WorkoutPage.tsx:3` (import workoutWeek), `:21-33` (renderiza tabs y bloques) | N/A (isla mock) | No — no hay adapter de ningún backend a estos types | No — App.test.tsx existe pero teste render básico, no data flow | **mock_only** | `mockProgram.ts:1` (WorkoutBlockTag), `WorkoutPage.tsx:3` (import), `core.sql:33` (block_types incompatibles con tags) |

---

# 3. Conflictos que impiden declarar SSOT

## Conflicto 1: Exercise — tres catálogos sin jerarquía

Hay tres definiciones de Exercise que no comparten IDs, campos ni valores:

| Fuente | PK | Campos únicos | Ejercicios |
|--------|----|--------------|------------|
| `exercise_normalizer.py` | clave dict (nombre raw) | exercise_name_canonical, movement_pattern, implement_type | 30 |
| `week_a.sql → exercises` | INTEGER autoincrement | category, equipment, weight_type | 28 |
| `exercise_dictionary` | INTEGER autoincrement | aliases (JSON), primary_muscles (JSON), is_verified | Depende de seed |

Ningún código traduce entre ellos. generator.py lee exercises (SQL). block_a.py lee EXERCISE_CANONICAL_MAP (Python). exercise_dictionary tiene aliases pero nadie los usa para lookup.

**Para fijar autoridad:** Elegir UNA tabla como catálogo maestro. Los demás se convierten en vistas o imports.

## Conflicto 2: Block — tres schemas con valores incompatibles

| Fuente | Valores aceptados | Se llena realmente |
|--------|------------------|-------------------|
| `schema.py` block_summary | main, accessory, finisher, mixed | Sí, pero siempre "main" |
| `core.sql` block_types | A, accessory, B | Sí (seed data) |
| `001_extraction_schema.sql` extracted_blocks | main, accessory, finisher, mixed, conditioning, stability | Sí (integrate_reddit_data.py) |

No hay traducción entre "A" (core.sql) y "main" (schema.py/001). No hay código que mapee "accessory" de extracted_blocks a "accessory" de block_types.

**Para fijar autoridad:** Elegir UNA definición de block_type. Traducir las demás.

## Conflicto 3: Session — tres tablas con PKs diferentes

| Fuente | PK | Campos clave |
|--------|----|-------------|
| `session_summary` | session_id (hash de reddit_url) | session_date_raw, session_type_raw, reddit_url |
| `training_sessions` | INTEGER autoincrement | date (ISO), day_template_id, energy_level |
| `extracted_sessions` | session_id (K001, K002...) | session_date_raw, session_type_raw, session_status |

No hay código que relacione una session_summary con un training_sessions. No hay foreign key cruzada.

**Para fijar autoridad:** Definir si son la misma entidad o entidades diferentes (raw vs logged).

## Conflicto 4: movement_pattern — tres vocabularios sin traducción

| Fuente | Valores | Ejemplo conflicto |
|--------|---------|-------------------|
| `exercise_normalizer.py` | hinge, press, squat, pull, push, core, cardio, mixed, carry | "press" |
| `integrate_reddit_data.py` | hinge, press_vertical, pull, squat, core_stability, unknown | "press_vertical" |
| `001 CHECK constraint` | hinge, press_vertical, press_horizontal, squat, pull, carry, rotation, core_stability, conditioning, odd_object, complex_mixed, unknown | "press_vertical" + "press_horizontal" |

Un ejercicio como "Strict Press" recibe "press" en workouts.db y "press_vertical" en training.db. Filtrar por "press" no devuelve "press_vertical".

**Para fijar autoridad:** Elegir UN vocabulario. Crear tabla de traducción si hay datos legacy.

---

# 4. Campos latentes que hoy no justifican existir

| Campo | Dónde existe | Quién lo escribe | Quién lo lee | Por qué es latente |
|-------|-------------|-----------------|-------------|-------------------|
| `role_in_session` | schema.py:21, 001:133 | post_parser.py (hardcode "main_circuit"), integrate_reddit_data.py (hardcode "main_circuit") | NADIE | Siempre tiene el mismo valor. Los otros 4-6 valores del CHECK constraint nunca se usan. No afecta ninguna decisión. |
| `work_time_raw` | schema.py:53 | NADIE | NADIE | Nunca se llena. density_load_kg_per_min nunca se calcula porque depende de este campo. |
| `duration_total_raw` | schema.py:66 | pipeline.py (inserta None) | NADIE | Siempre None. No hay fuente de duración total. |
| `avg_hr_raw` | schema.py:67 | NADIE | NADIE | Nunca se llena. No hay fuente de HR. |
| `bodyweight_load_kg_raw` | schema.py:25 | post_parser.py:154 (inserta None) | volume_calculator.py:34 (recibe None) | Siempre None. system_load_per_rep_kg siempre igual a external_load_per_rep_kg. |
| `rpe` | core.sql:141 | NADIE | NADIE | CLI no pide RPE. Parser no extrae RPE. Campo existe pero sin datos posibles. |
| `performance_outcome_raw` | schema.py:36 | post_parser.py:167 (inserta None) | NADIE | Siempre None. |
| `training_cycles.status` | 008:70 | generator.py:454 (inserta "active") | generator.py:488 (SELECT para display) | Se crea pero no hay lógica que use status para progresión. |
| `cycle_weeks.volume_target` | 008:86 | NADIE | NADIE | Campo existe pero nunca se calcula ni se usa. |
| `cycle_weeks.intensity_target` | 008:85 | NADIE | NADIE | Campo existe pero nunca se calcula ni se usa. |

**Decisión:** Estos campos pueden eliminarse del schema sin afectar funcionalidad actual. O pueden mantenerse como "contract future" si se declara explícitamente.

---

# 5. Ruta mínima para fijar autoridad sin rediseño total

Para que cada entidad tenga una autoridad clara, se necesita un mínimo de 5 decisiones + 5 implementaciones:

## Decisiones (no requieren código)

1. **Exercise:** ¿exercise_dictionary es el catálogo maestro, o exercises (seed), o un merge?
2. **Block:** ¿extracted_blocks es la fuente de bloques reales, o block_types + day_block_templates?
3. **Session:** ¿training_sessions es la sesión de log, y extracted_sessions es la extracción cruda? (Separación legítima de etapas)
4. **movement_pattern:** ¿Qué set de valores es el oficial? ¿Los 12 del CHECK constraint?
5. **¿workouts.db sigue vivo o se migra todo a training.db?**

## Implementaciones mínimas (requieren código)

1. **Traducción movement_pattern:** Crear mapping explícito entre los 3 vocabularios. Un solo dict que mapee "press" → "press_vertical", "core" → "core_stability", etc.

2. **Activar block_hint:** Que post_parser.py use detect_block_label() o que reddit_parser_v2.py use block_hint real (no hardcode "main"). Esto fija autoridad de block_type.

3. **Agregar volumen por sesión:** Query SQL: `SELECT session_id, SUM(volume_load_external_kg) FROM exercise_detail GROUP BY session_id`. No requiere schema change.

4. **Eliminar campos latentes o marcarlos como "future contract":** Decidir si work_time_raw, avg_hr_raw, rpe se mantienen o eliminan.

5. **Definir contrato frontend:** Crear adapter que mapee training.db → WorkoutDay type, O cambiar frontend para consumir schema real.

---

# 6. Top 5 decisiones que deben tomarse ya

## Decisión 1: ¿Una DB o dos?

**Opción A:** training_data/training.db es la DB del dominio. workouts.db es pipeline de extracción que alimenta training.db. Migrar datos de workouts.db a extracted_* tables.

**Opción B:** workouts.db es la DB de analytics (session_summary, block_summary, exercise_detail con métricas). training.db es la DB de templates y logging. Conviven con roles separados.

**Opción C:** Ambas son legacy. Nuevo schema diseñado desde el sistema de diseño de sesiones.

**Bloquea:** Toda decisión de SSOT. Sin resolver esto, no se puede nombrar autoridad.

## Decisión 2: ¿Cuál es el contrato de Exercise?

**Opción A:** exercise_dictionary es el catálogo maestro (tiene aliases, primary_muscles, movement_pattern). exercises (seed) y EXERCISE_CANONICAL_MAP (Python) son imports que se migran a exercise_dictionary.

**Opción B:** exercises (core.sql) es el catálogo maestro (tiene category, equipment, weight_type). exercise_dictionary es un suplemento de canonicalización. EXERCISE_CANONICAL_MAP se elimina.

**Bloquea:** Selección dinámica de ejercicios. Sin catálogo único, el filtrado es inconsistente.

## Decisión 3: ¿movement_pattern usa qué vocabulario?

**Opción A:** Los 12 valores del CHECK constraint de 001_extraction_schema.sql. Es el más completo. Migrar exercise_normalizer.py e integrate_reddit_data.py a este set.

**Opción B:** Nuevo vocabulario diseñado desde el sistema de clasificación triple (plano/cadena/patrón). Los 12 valores existentes se mapean a los nuevos.

**Bloquea:** Filtrado de ejercicios por patrón. Sin vocabulario único, "press" ≠ "press_vertical".

## Decisión 4: ¿El frontend consume de DB o mantiene mock?

**Opción A:** Frontend mantiene mock hasta que backend esté listo. Contrato de datos se define después.

**Opción B:** Se crea adapter/bff que mapee training.db → WorkoutDay type. Frontend cambia import de mockProgram.ts a adapter.

**Opción C:** Frontend cambia su types para matchear schema real (block_types, exercises, etc.).

**Bloquea:** Integración frontend-backend. Sin esta decisión, el frontend es una isla permanentemente.

## Decisión 5: ¿role_in_session se activa o se elimina?

**Opción A:** Se activa. Parser asigna rol real según block_hint. Se eliminan los CHECK constraints que no se usan.

**Opción B:** Se elimina de exercise_detail. La distinción de bloques se hace por block_id (cada bloque es una fila en block_summary/extracted_blocks con su propio type).

**Opción C:** Se mantiene como latent_field hasta que el sistema de secciones esté diseñado.

**Bloquea:** Distinción de bloques en sesiones. Sin esto, todo es "main_circuit".
