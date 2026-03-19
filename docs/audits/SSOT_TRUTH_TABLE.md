# Tabla de Verdad Operativa — Workout Repository

**Fecha:** 2026-03-19
**Estado:** Refinamiento de auditoría SSOT
**Objetivo:** Separar hallazgos certificados de inferencias y decisiones pendientes

---

# 1. Veredicto corregido

El repo tiene **dos pipelines paralelos que nunca se tocan**: Pipeline A (`post_parser.py` → `workouts.db`) y Pipeline B (`reddit_parser_v2.py` → `integrate_reddit_data.py` → `training.db`). Esto no es una duplicidad accidental — son dos etapas de procesamiento diferentes que nunca se integraron.

**Lo que sí está certificado:**
- Dos DBs existen y se llenan por separado
- movement_pattern tiene valores incompatibles entre los 3 puntos donde se define
- role_in_session se hardcodea a "main_circuit" en los 3 escritores
- volume_load se calcula y se guarda pero no se agrega ni reporta
- Frontend consume mock data sin conexión a backend

**Lo que es inferencia (no certificado):**
- Que una DB deba ser "autoritativa" sobre la otra — es decisión de arquitectura
- Que los parsers deban unificarse — es decisión de producto
- Que movement_pattern deba tener un solo set de valores — depende del uso que se le dé

**Lo que es decisión pendiente:**
- ¿workouts.db es raw extraction y training.db es processed domain?
- ¿O son dos sistemas competidores que deben fusionarse?
- ¿El frontend debe consumir de training.db, de workouts.db, o de un tercer contrato?

---

# 2. Tabla de verdad operativa

## 2.1 Entidades principales

| Entidad | Raw source | Processed source | Canonical contract actual | Writer real | Reader real | Tipo de conflicto | Derivable con datos actuales | Expuesto oficialmente hoy | Certidumbre | Decisión pendiente | Evidencia |
|---------|-----------|-----------------|-------------------------|-------------|-------------|-------------------|------------------------------|--------------------------|-------------|-------------------|-----------|
| **Exercise** | `raw-posts.json` (Reddit) | `training_data/infra/seeds/week_a.sql` (28 ejercicios seed) | Ninguno | `exercise_normalizer.py:14-45` (30 ejercicios en dict), `week_a.sql` (INSERT 28 rows), `exercise_dictionary` (INSERT en 002) | `block_a.py:7-38` (lee dict hardcodeado), `generator.py:158-180` (lee exercises table), `cli.py:317-361` (lee exercises table) | **duplicate_competing** | Parcial — hay 3 catálogos, se puede consultar cualquiera individualmente | No — no hay contrato que unifique | Alta | Sí — ¿cuál es el catálogo maestro? | `exercise_normalizer.py:14-45` (EXERCISE_CANONICAL_MAP), `week_a.sql:28-57` (INSERT exercises), `generator.py:158` (SELECT FROM exercises) |
| **Block** | `raw-posts.json` (Reddit) | Ninguna | Ninguno | `post_parser.py:150` (role="main_circuit"), `reddit_parser_v2.py:403` (type="main"), `integrate_reddit_data.py:179` (role="main_circuit"), `crud.py:56-75` (insert_block con block_type param) | `pipeline.py:145` (SELECT block_summary), `cli.py:202-214` (SELECT block_types), `integrate_reddit_data.py:100` (INSERT extracted_blocks) | **duplicate_competing** | No — block_type se escribe siempre como "main", no hay datos reales de bloques diferenciados | No — block_summary se llena pero block_type es siempre "main" | Alta | Sí — ¿block es un concepto de extracción o de template? | `post_parser.py:150` ("main_circuit"), `reddit_parser_v2.py:403` (type="main"), `schema.py:48` (CHECK: main/accessory/finisher/mixed), `core.sql:33` (block_types: A/accessory/B) |
| **Session** | `raw-posts.json` (Reddit) | `training_data/infra/seeds/week_a.sql` (day_templates) | Ninguno | `crud.py:22-53` (insert_session → session_summary), `cli.py:364-421` (log → training_sessions), `integrate_reddit_data.py:64-96` (INSERT extracted_sessions) | `pipeline.py:101,138` (SELECT session_summary), `cli.py:425-472` (SELECT training_sessions), `generator.py:448-475` (INSERT training_cycles) | **duplicate_competing** | Sí — se puede consultar cualquiera de las 3 tablas individualmente | No — no hay contrato que unifique las 3 definiciones | Alta | Sí — ¿session es dato crudo (Reddit) o dato procesado (template)? | `schema.py:62-78` (session_summary), `core.sql:115-127` (training_sessions), `001_extraction_schema.sql:26-62` (extracted_sessions) |
| **Week/Microcycle** | Ninguno | `training_data/008_workout_generator.sql` | Ninguno | `generator.py:443-475` (INSERT training_cycles + cycle_weeks) | `generator.py:478-520` (SELECT training_cycles) | **latent** | No — cycle_weeks no tiene sesiones asociadas, no hay progresión | No — se crea pero no se usa | Alta | Sí — ¿week es template estático o entidad dinámica? | `008_workout_generator.sql:60-90` (training_cycles, cycle_weeks), `generator.py:448` (INSERT) |

## 2.2 Capacidades derivadas

| Capacidad | Raw source | Processed source | Canonical contract actual | Writer real | Reader real | Tipo de conflicto | Derivable con datos actuales | Expuesto oficialmente hoy | Certidumbre | Decisión pendiente | Evidencia |
|-----------|-----------|-----------------|-------------------------|-------------|-------------|-------------------|------------------------------|--------------------------|-------------|-------------------|-----------|
| **movement_pattern** | `exercise_normalizer.py:52-96` (9 valores), `integrate_reddit_data.py:121-134` (6 valores) | `001_extraction_schema.sql:128-132` (CHECK 12 valores) | Ninguno | `post_parser.py:149` (escribe exercise_detail), `integrate_reddit_data.py:159` (escribe extracted_exercises) | `generator.py:217-230` (filtra por pattern), Ninguno lee de exercise_detail para analytics | **duplicate_competing** | Parcial — se puede filtrar en training.db si exercise_dictionary tiene datos | Sí — generator.py pattern funciona | Alta | Sí — ¿qué set de valores es el oficial? | `exercise_normalizer.py:52-96` (MOVEMENT_PATTERN_MAP), `integrate_reddit_data.py:121` (map_movement_pattern), `001_extraction_schema.sql:128` (CHECK constraint) |
| **role_in_session** | `schema.py:21` (CHECK: 5 valores), `001_extraction_schema.sql:133-136` (CHECK: 7 valores) | Ninguno | Ninguno | `post_parser.py:150` (hardcode "main_circuit"), `integrate_reddit_data.py:179` (hardcode "main_circuit") | `crud.py:92` (inserta), `integrate_reddit_data.py:166` (inserta) — NADIE lee para analytics | **latent** | No — el campo se escribe siempre con el mismo valor | No — nadie consume role_in_session para tomar decisiones | Alta | Sí — ¿el parser debe asignar rol o el usuario? | `post_parser.py:150` (hardcode), `integrate_reddit_data.py:179` (hardcode), `schema.py:21` (CHECK), `001_extraction_schema.sql:133` (CHECK) |
| **volume_load** | `volume_calculator.py:24-31` (calcula load × reps) | `schema.py:33` (campo volume_load_external_kg) | Ninguno | `post_parser.py:142` (llama calculate_volume_load), `crud.py:95` (inserta exercise_detail) | **NINGUNO** — pipeline.py no agrega, CLI no muestra, no hay query de reporte | **desconectado** | Sí — volumen por ejercicio existe en DB. Volumen por sesión es derivable con `SUM() GROUP BY session_id`. Volumen por semana NO es derivable (no hay week association). | No — se calcula pero no se expone | Alta | Sí — ¿se agregan métricas o queda por ejercicio? | `volume_calculator.py:24` (calculate_volume_load), `crud.py:95` (inserta), `pipeline.py` (no hay aggregation query) |
| **duration** | `schema.py:32` (time_under_work_raw), `schema.py:53` (work_time_raw), `schema.py:66` (duration_total_raw) | Ninguno | Ninguno | `post_parser.py:138` (parse_time_duration), `crud.py:95` (inserta) | **NINGUNO** — work_time_raw nunca se llena, duration_total_raw siempre None | **latent** | No — los campos de duración no tienen datos reales | No | Alta | Sí — ¿de dónde viene la duración? (parser, usuario, timer) | `schema.py:32,53,66` (campos existen), `post_parser.py:138` (parse_time_duration), `pipeline.py` (no llena duration_total_raw) |
| **rpe** | `core.sql:141` (rpe en session_sets CHECK 1-10) | Ninguno | Ninguno | **NINGUNO** — cli.py log no llena rpe por set | **NINGUNO** | **latent** | No — no hay datos de RPE en ninguna DB | No | Alta | Sí — ¿RPE es input del usuario o se deriva de otros datos? | `core.sql:141` (campo rpe existe), `cli.py:364` (log command no pide rpe) |
| **block_summary** | `schema.py:44-57` (tabla) | Ninguno | Ninguno (block_type siempre "main") | `crud.py:56-75` (insert_block) | `pipeline.py:145` (SELECT), `export_to_json` (exporta) | **schema_runtime_gap** | Parcial — tabla se llena pero block_type es siempre "main", no hay distinción real | Parcial — se puede consultar pero los datos son planos | Alta | Sí — ¿block_summary se usa o se reemplaza por extracted_blocks? | `schema.py:44` (tabla), `crud.py:68` (inserta), `post_parser.py:150` (siempre "main_circuit") |
| **session_summary** | `schema.py:62-78` (tabla) | Ninguno | Ninguno (sin métricas derivadas) | `crud.py:22-53` (insert_session) | `pipeline.py:101,138` (SELECT), `export_to_json` (exporta) | **schema_runtime_gap** | Parcial — tabla se llena pero duration_total_raw=None, avg_hr_raw=None, métricas de volumen nunca se calculan | Parcial — se puede consultar pero campos clave están vacíos | Alta | No | `schema.py:62` (tabla), `crud.py:36` (inserta), `pipeline.py:138` (lee) |

## 2.3 Parsers

| Parser | Raw source | Processed source | Writer real | Reader real | Tipo de conflicto | Derivable | Expuesto | Certidumbre | Decisión pendiente | Evidencia |
|--------|-----------|-----------------|-------------|-------------|-------------------|-----------|----------|-------------|-------------------|-----------|
| **post_parser.py (v1)** | `raw-posts.json` | `exercise_detail`, `block_summary`, `session_summary` en workouts.db | `post_parser.py:145-169` (parse_exercise_line), `pipeline.py:54-82` (process_post_to_db) | `pipeline.py:145-151` (SELECT para export) | **none** — es el parser activo del pipeline A | N/A | Sí — pipeline.py lo usa | Alta | No — funciona, tiene limitaciones conocidas | `pipeline.py:14` (import parse_post), `pipeline.py:40` (llama parse_post) |
| **reddit_parser_v2.py (v2)** | `raw-posts.json` | ParseResult dict (en memoria) | `reddit_parser_v2.py:380-428` (parse_reddit_post) | `integrate_reddit_data.py` (lee ParseResult para mapear a extracted_*) | **raw_vs_processed** — v2 produce output más rico pero integrate_reddit_data.py lo simplifica | N/A | No — pipeline.py NO lo usa, integrate_reddit_data.py lo usa pero ignora block_hint | Alta | Sí — ¿v2 reemplaza a v1 o coexisten? | `reddit_parser_v2.py:403` (output type="main"), `integrate_reddit_data.py` (import v2 pero mapeo propio) |
| **integrate_reddit_data.py** | Output de reddit_parser_v2.py | `extracted_sessions`, `extracted_blocks`, `extracted_exercises` en training.db | `integrate_reddit_data.py:64-96` (insert_extracted_session), `:149-179` (insert_extracted_exercise) | **NINGUNO** — nadie lee extracted_* para analytics o UI | **desconectado** — escribe a training.db pero nadie consume esos datos | N/A | No | Alta | Sí — ¿extracted_* se usa o se descarta? | `integrate_reddit_data.py:162` (INSERT extracted_exercises), `generator.py` (lee exercises, NO extracted_exercises) |

## 2.4 Frontend

| Contrato | Raw source | Processed source | Writer real | Reader real | Tipo de conflicto | Derivable | Expuesto | Certidumbre | Decisión pendiente | Evidencia |
|----------|-----------|-----------------|-------------|-------------|-------------------|-----------|----------|-------------|-------------------|-----------|
| **WorkoutDay** | Ninguno (mock) | `mockProgram.ts:26-113` | `mockProgram.ts` (hardcoded) | `WorkoutPage.tsx:3` (import workoutWeek) | **mock_island** — datos aislados sin backend | No — no hay backend que produzca este formato | Sí — el frontend lo renderiza | Alta | Sí — ¿frontend consume de DB o mantiene mock? | `mockProgram.ts:26` (workoutWeek array), `WorkoutPage.tsx:3` (import) |
| **WorkoutBlock tag** | Ninguno | `mockProgram.ts:1` (HEAVY/MAIN/FINISHER/MOBILITY/RECOVERY) | `mockProgram.ts` | `WorkoutPage.tsx` (renderiza tags) | **mock_island** — tags no corresponden a ningún schema | No | Sí — se renderiza | Alta | Sí — ¿tags del frontend se mapean a block_types o se cambian? | `mockProgram.ts:1` (WorkoutBlockTag), `core.sql:33` (block_types incompatibles) |
| **PrepExercise** | Ninguno | `mockProgram.ts:33-41` (McGill Big 3 hardcoded) | `mockProgram.ts` | `WorkoutPage.tsx` (renderiza prep) | **mock_island** | No | Sí | Alta | Sí — ¿warmup viene de rutinas.sql o se genera? | `mockProgram.ts:3` (PrepExercise type), `rutinas.sql:1` (warmup_exercises table no conectada) |

---

# 3. Hallazgos certificados

Estos están verificados con evidencia concreta de código:

1. **Dos DBs existen y se llenan por separado** — `workouts.db` por pipeline.py, `training.db` por integrate_reddit_data.py + cli.py log. Evidencia: `pipeline.py:173` (DB_PATH), `training_data/src/cli.py:37` (DB_PATH).

2. **movement_pattern tiene 3 conjuntos de valores incompatibles** — 9 en exercise_normalizer.py, 6 en integrate_reddit_data.py, 12 en CHECK constraint. Evidencia: archivos citados.

3. **role_in_session se hardcodea a "main_circuit" en los 3 escritores** — post_parser.py:150, integrate_reddit_data.py:179, y el único valor que exercise_detail recibe. Evidencia: archivos citados.

4. **volume_load se calcula y se guarda pero no se agrega** — volume_calculator.py calcula, crud.py inserta, pipeline.py no tiene query de SUM/GROUP BY. Evidencia: pipeline.py (no hay aggregation).

5. **detect_block_label() existe pero nunca se llama** — definida en post_parser.py:77-93, testeada en test_parser.py, pero no hay call site en post_parser.py ni pipeline.py. Evidencia: grep de llamadas.

6. **block_hint se calcula en v2 pero se descarta** — reddit_parser_v2.py:176 detecta "accessory"/"finisher"/"prep", pero :403 hardcodea type="main". Evidencia: código citado.

7. **Frontend consume mock data sin conexión a backend** — mockProgram.ts define datos hardcoded, WorkoutPage.tsx los importa, no hay adapter ni API call. Evidencia: archivos citados.

8. **generator.py lee exercises de training.db pero NO de extracted_exercises** — SELECT en exercises table (seed), no en extracted_exercises (pipeline B). Evidencia: generator.py:158-180.

---

# 4. Hallazgos que siguen siendo inferencia

Estos parecen probables pero no están certificados con evidencia de código:

1. **"workouts.db es raw y training.db es processed"** — Es una interpretación razonable dado que training.db tiene schema más completo, pero ningún código lo declara explícitamente. Podría ser que training.db sea un segundo intento que nunca reemplazó al primero.

2. **"Los parsers deben unificarse"** — Es una conclusión natural de ver dos parsers con lógica divergente, pero podría ser intencional: v1 para pipeline rápido, v2 para extracción más precisa. No hay docs que lo aclaren.

3. **"exercise_dictionary es el catálogo maestro"** — Tiene sentido como tabla de canonicalización, pero su contenido depende de seed data (002_exercise_dictionary.sql) que puede no estar completa. No hay evidencia de que sea exhaustiva.

4. **"extracted_blocks debería usarse para distinguir bloques"** — Tiene 7 valores de block_type vs block_summary que siempre es "main". Pero no hay evidencia de que extracted_blocks tenga datos reales con block_type != "main".

5. **"volume_per_session es derivable"** — Técnicamente sí: `SELECT session_id, SUM(volume_load_external_kg) FROM exercise_detail GROUP BY session_id`. Pero: (1) no sé si volume_load_external_kg tiene datos reales en workouts.db, (2) no sé si include_in_volume_calc=1 para todos los ejercicios. Necesito verificar datos reales.

---

# 5. Decisiones arquitectónicas abiertas

| Decisión | Qué bloquea | Qué depende de ella |
|----------|-------------|---------------------|
| ¿workouts.db y training.db son etapas de un pipeline o sistemas competidores? | No se puede nombrar SSOT sin resolver esto | Toda la cadena de datos |
| ¿post_parser.py v1 o reddit_parser_v2 v2 es el parser oficial? | Dos parsers con output diferente para el mismo input | Cómo se llena la DB |
| ¿exercise_normalizer.py o exercise_dictionary es el catálogo maestro? | Dos catálogos con diferentes ejercicios y clasificaciones | Cómo se filtran ejercicios |
| ¿movement_pattern usa 9, 6 o 12 valores? | Tres conjuntos incompatibles | Cómo se clasifican ejercicios por patrón |
| ¿role_in_session lo asigna el parser, el usuario o un post-procesador? | Todos los valores son "main_circuit" hoy | Cómo se distinguen bloques |
| ¿El frontend consume de DB o mantiene mock? | Tags del frontend no corresponden a ningún schema | Qué datos llegan al usuario |
| ¿volume_load se agrega a nivel sesión/semana o queda por ejercicio? | Métrica calculada pero no expuesta | Qué analytics son posibles |

---

# 6. Top 5 ambigüedades que impiden fijar SSOT final

## Ambigüedad 1: Dos DBs sin declaración de propósito

**Problema:** `workouts.db` y `training.db` existen. Ningún código, comentario o doc declara cuál es cuál. ¿workouts.db es la fuente cruda de extracción y training.db es el dominio procesado? ¿O son dos intentos que nunca se integraron?

**Evidencia:** `pipeline.py:173` (escribe a workouts.db), `training_data/src/cli.py:37` (lee de training.db). No hay código que escriba a ambas. No hay docs que expliquen la relación.

**Para resolver:** Necesita declaración explícita del propósito de cada DB.

## Ambigüedad 2: Tres movement_pattern sets sin reconciliación

**Problema:** exercise_normalizer.py define 9 valores. integrate_reddit_data.py define 6 valores diferentes. 001_extraction_schema.sql define 12 valores en CHECK constraint. ¿Cuál es el contrato?

**Evidencia:** Los 3 archivos citados. "press" vs "press_vertical". "core" vs "core_stability". "cardio" vs "conditioning".

**Para resolver:** Necesita definición canónica de valores aceptados y migración de datos existentes.

## Ambigüedad 3: block_hint se calcula pero no se usa

**Problema:** reddit_parser_v2.py Stage 2 detecta "accessory"/"finisher"/"prep" como block_hint. Pero Stage 5 hardcodea type="main". ¿La detección es un feature incompleto o fue descartada intencionalmente?

**Evidencia:** `reddit_parser_v2.py:176` (detecta), `:403` (descarta). No hay comentario que explique por qué.

**Para resolver:** Necesita confirmar si block_hint debe usarse o eliminarse.

## Ambigüedad 4: extracted_exercises vs exercises (dos tablas, mismo concepto)

**Problema:** training.db tiene `exercises` (seed data, 28 ejercicios) y `extracted_exercises` (pipeline B output). generator.py lee de `exercises`, no de `extracted_exercises`. ¿Son complementarias o competidoras?

**Evidencia:** `generator.py:158` (SELECT FROM exercises), `integrate_reddit_data.py:162` (INSERT INTO extracted_exercises). No hay JOIN entre ellas.

**Para resolver:** Necesita definir si exercises es catálogo y extracted_exercises es log, o si son dos formas de lo mismo.

## Ambigüedad 5: Frontend tags vs backend block_types

**Problema:** Frontend espera tags (HEAVY, MAIN, FINISHER, MOBILITY, RECOVERY). backend tiene block_types (A, accessory, B) y extracted_blocks (main, accessory, finisher, mixed, conditioning, stability). Ningún conjunto se mapea al otro.

**Evidencia:** `mockProgram.ts:1` (WorkoutBlockTag), `core.sql:33` (block_types), `001_extraction_schema.sql:76` (block_type CHECK).

**Para resolver:** Necesita definir contrato entre frontend y backend. ¿Se cambian los tags del frontend o se agregan block_types al backend?
