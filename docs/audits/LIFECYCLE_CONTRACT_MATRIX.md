# Matriz de Lifecycle Contractual — Workout Repository

**Fecha:** 2026-03-19
**Objetivo:** Determinar si las múltiples superficies son competencia ilegítima, etapas legítimas, legacy sin puente, o mezcla dominio/presentación

---

# 1. Veredicto de lifecycle

De las 4 entidades conflictivas:

- **Exercise:** legacy_without_bridge + duplicate_illegitimate. exercise_normalizer.py (kettlebell) y exercises table (training_data) son dos sistemas que nunca se conectaron. exercise_dictionary y exercise_normalizer.py hacen el mismo trabajo (canonicalización) con lógica diferente — eso es duplicación ilegítima.

- **Block:** legacy_without_bridge + unresolved. block_summary (kettlebell) y extracted_blocks (training_data) son dos implementaciones del mismo concepto (bloques de Reddit) que nunca se fusionaron. block_types (templates) es una entidad diferente (bloques de programa, no de extracción) pero vive en la misma DB sin relación clara.

- **Session:** raw_to_processed + legacy_without_bridge. session_summary (v1) y extracted_sessions (v2) son dos etapas de extracción de Reddit — v2 es más rico pero nunca reemplazó a v1. training_sessions es una entidad diferente (logging del usuario) que vive en la misma DB que extracted_sessions sin puente.

- **movement_pattern:** duplicate_illegitimate. Tres vocabularios que clasifican el mismo concepto con valores incompatibles. No son etapas de un pipeline — son tres implementaciones paralelas sin reconciliación.

---

# 2. Matriz contractual por entidad

## 2.1 Exercise

| Superficie | Rol en lifecycle | DB | Qué contiene | Quién la llena | Quién la lee | Relación con las demás | Evidencia |
|-----------|-----------------|-----|-------------|---------------|-------------|----------------------|-----------|
| `exercise_normalizer.py:14-45` (EXERCISE_CANONICAL_MAP) | Raw capture/normalize | N/A (Python dict en memoria) | 30 ejercicios → nombre canonical + movement_pattern + implement_type | post_parser.py:110 (llama normalize_exercise_name) | post_parser.py:149 (lee movement_pattern), :151 (lee implement_type) | **legacy_without_bridge** con exercises table — diferentes sistemas, diferentes DBs, sin traducción | `exercise_normalizer.py:14` (dict), `post_parser.py:110` (llama) |
| `training_data/infra/seeds/week_a.sql:28-57` → exercises table | Canonical persistence | training.db | 28 ejercicios con category, equipment, weight_type, description | week_a.sql (seed INSERT), cli.py exercises (no crea, solo lista) | generator.py:158 (SELECT), cli.py:317 (SELECT) | **legacy_without_bridge** con exercise_normalizer.py. **unresolved** con exercise_dictionary — misma DB, diferente schema, sin FK ni relación declarada | `week_a.sql:28` (INSERT), `generator.py:158` (SELECT) |
| `training_data/infra/migrations/002_exercise_dictionary.sql` → exercise_dictionary table | Normalize/transform | training.db | canonical_name, aliases (JSON), primary_muscles (JSON), movement_pattern | 002_exercise_dictionary.sql (seed INSERT) | generator.py:164 (JOIN para movement_pattern), integrate_reddit_data.py no la usa directamente | **duplicate_illegitimate** con exercise_normalizer.py — ambos canonicalizan nombres con lógica diferente. **unresolved** con exercises table — misma DB, sin JOIN declarado entre ellas | `002_exercise_dictionary.sql` (schema + seed), `generator.py:164` (LEFT JOIN) |

**Diagnóstico:** exercise_dictionary y exercise_normalizer.py son **duplicate_illegitimate** — dos canonicalizadores que nunca se sincronizaron. exercises table es un **tercer catálogo** con schema diferente que vive en la misma DB que exercise_dictionary pero sin relación. exercise_normalizer.py es **legacy** del sistema kettlebell que nunca se migró a training_data.

## 2.2 Block

| Superficie | Rol en lifecycle | DB | Qué contiene | Quién la llena | Quién la lee | Relación con las demás | Evidencia |
|-----------|-----------------|-----|-------------|---------------|-------------|----------------------|-----------|
| `schema.py:44-57` → block_summary | Canonical persistence | workouts.db | block_id, block_label_raw, block_type (main/accessory/finisher/mixed), volume metrics | crud.py:56-75 (insert_block) — siempre block_type="main" por defecto | pipeline.py:145 (SELECT), export_to_json | N/A — es la única definición en workouts.db | `schema.py:44` (tabla), `crud.py:68` (INSERT) |
| `core.sql:33-39` → block_types | Presentation/template | training.db | code (A/accessory/B), name, description, sequence_order | core.sql (seed INSERT) | cli.py:202-214 (SELECT para renderizar día) | **domain_vs_presentation** con extracted_blocks — block_types define la estructura de un programa, extracted_blocks captura datos reales | `core.sql:33` (tabla), `cli.py:202` (SELECT) |
| `001_extraction_schema.sql:68-104` → extracted_blocks | Raw capture/persistence | training.db | block_id (K001-B1), block_type (7 valores), implement_type, count_type | integrate_reddit_data.py:97-109 (INSERT) | **NINGUNO** — nadie lee extracted_blocks para analytics o display | **legacy_without_bridge** con block_summary — dos implementaciones del mismo concepto (bloques de Reddit) en diferentes DBs. **unresolved** con block_types — misma DB, diferentes propósitos, sin JOIN | `001_extraction_schema.sql:68` (tabla), `integrate_reddit_data.py:97` (INSERT) |

**Diagnóstico:** block_summary y extracted_blocks son **legacy_without_bridge** — dos implementaciones de "bloque de sesión de Reddit" que nunca se fusionaron. block_types es **domain_vs_presentation** — es la estructura de un programa (A/accessory/B), no es lo mismo que un bloque de extracción. La confusión viene de que ambos usan la palabra "block".

## 2.3 Session

| Superficie | Rol en lifecycle | DB | Qué contiene | Quién la llena | Quién la lee | Relación con las demás | Evidencia |
|-----------|-----------------|-----|-------------|---------------|-------------|----------------------|-----------|
| `schema.py:62-78` → session_summary | Canonical persistence (v1) | workouts.db | session_id (hash de reddit_url), session_date_raw, session_type_raw, duration_total_raw, avg_hr_raw, volume metrics | crud.py:22-53 (insert_session) | pipeline.py:101,138 (SELECT), export_to_json | **legacy_without_bridge** con extracted_sessions — v1 vs v2 de la misma extracción, diferentes DBs | `schema.py:62` (tabla), `crud.py:36` (INSERT) |
| `core.sql:115-127` → training_sessions | User logging | training.db | id (autoincrement), date (ISO), day_template_id, energy_level, notes | cli.py:364-421 (log command) | cli.py:425-472 (history command) | **unresolved** con extracted_sessions — misma DB, diferentes propósitos (logging vs extracción), sin JOIN ni FK entre ellas | `core.sql:115` (tabla), `cli.py:396` (INSERT) |
| `001_extraction_schema.sql:26-62` → extracted_sessions | Raw capture (v2) | training.db | session_id (K001), session_status (completa/parcial/ambigua), non_training_tail, validation_notes | integrate_reddit_data.py:64-96 (INSERT) | **NINGUNO** — nadie lee extracted_sessions para analytics o display | **legacy_without_bridge** con session_summary — v2 más rico que v1 pero nunca lo reemplazó. **unresolved** con training_sessions — misma DB, sin relación | `001_extraction_schema.sql:26` (tabla), `integrate_reddit_data.py:64` (INSERT) |

**Diagnóstico:** session_summary y extracted_sessions son **legacy_without_bridge** — v1 y v2 de extracción de Reddit que nunca se consolidaron. training_sessions es una **entidad diferente** (logging del usuario) que vive en la misma DB que extracted_sessions pero sin puente. Las tres tablas representan "sesión" pero con propósitos diferentes: v1 extracción, v2 extracción, logging.

## 2.4 movement_pattern

| Superficie | Rol en lifecycle | DB | Qué contiene | Quién la llena | Quién la lee | Relación con las demás | Evidencia |
|-----------|-----------------|-----|-------------|---------------|-------------|----------------------|-----------|
| `exercise_normalizer.py:52-96` (MOVEMENT_PATTERN_MAP) | Normalize/transform | N/A (Python dict) | 30 ejercicios → 9 valores (hinge/press/squat/pull/push/core/cardio/mixed/carry) | post_parser.py:149 (llama get_movement_pattern) | post_parser.py:149 (escribe exercise_detail.movement_pattern) | **duplicate_illegitimate** con integrate_reddit_data.py — ambos clasifican el mismo concepto con valores incompatibles | `exercise_normalizer.py:52` (MAP) |
| `integrate_reddit_data.py:121-134` (map_movement_pattern) | Normalize/transform | N/A (Python function) | nombre ejercicio → 6 valores (hinge/press_vertical/pull/squat/core_stability/unknown) | integrate_reddit_data.py:159 (llama map_movement_pattern) | integrate_reddit_data.py:159 (escribe extracted_exercises.movement_pattern) | **duplicate_illegitimate** con exercise_normalizer.py — misma función, diferentes valores | `integrate_reddit_data.py:121` (function) |
| `001_extraction_schema.sql:128-132` (CHECK constraint) | Schema definition | training.db (constraint) | 12 valores aceptados (hinge/press_vertical/press_horizontal/squat/pull/carry/rotation/core_stability/conditioning/odd_object/complex_mixed/unknown) | N/A (es constraint, no se llena) | integrate_reddit_data.py:159 (escribe valor que debe pasar CHECK) | **raw_to_processed** con integrate_reddit_data.py — el CHECK define el target, map_movement_pattern es el source que no matchea exactamente | `001_extraction_schema.sql:128` (CHECK) |

**Diagnóstico:** exercise_normalizer.py e integrate_reddit_data.py son **duplicate_illegitimate** — dos implementaciones paralelas de la misma clasificación con vocabularios incompatibles. No son etapas de un pipeline — son dos sistemas que nunca se reconciliaron. El CHECK constraint de 001 es el **target schema** pero ninguno de los dos transformers lo respeta completamente.

---

# 3. Casos de duplicación ilegítima certificados

| Caso | Superficie A | Superficie B | Por qué es ilegítima | Evidencia |
|------|-------------|-------------|---------------------|-----------|
| **Canonicalización de ejercicios** | `exercise_normalizer.py:7-9` (normalize_exercise_name) | `exercise_dictionary` (aliases JSON) | Ambos hacen lo mismo (mapear nombre raw → canonical) con lógica diferente y sin sincronización. exercise_normalizer.py tiene 30 ejercicios hardcodeados. exercise_dictionary tiene aliases JSON. No comparten datos. | `exercise_normalizer.py:7` (normalize_exercise_name), `002_exercise_dictionary.sql` (aliases column) |
| **Clasificación por movement_pattern** | `exercise_normalizer.py:52-96` (9 valores) | `integrate_reddit_data.py:121-134` (6 valores) | Ambos clasifican ejercicios por patrón de movimiento con vocabularios incompatibles. "press" vs "press_vertical". "core" vs "core_stability". No hay tabla de traducción. | `exercise_normalizer.py:52` (MOVEMENT_PATTERN_MAP con "press"), `integrate_reddit_data.py:125` (return "press_vertical") |

---

# 4. Casos de pipeline legítimo certificados

| Caso | Superficie A | Superficie B | Por qué es legítimo | Evidencia |
|------|-------------|-------------|---------------------|-----------|
| **Extraction v1 → v2** | `session_summary` + `block_summary` + `exercise_detail` (workouts.db) | `extracted_sessions` + `extracted_blocks` + `extracted_exercises` (training.db) | Son dos versiones del pipeline de extracción de Reddit. v2 es más rico (confidence, block_hint, validation_notes). Podrían ser raw→processed si se declara que v1 es legacy y v2 es el pipeline actual. Pero hoy NO hay puente entre ellos — no son etapas de un pipeline, son dos pipelines paralelos. | `schema.py` (3 tablas v1), `001_extraction_schema.sql` (3 tablas v2) |

**Nota:** Este caso ES legítimo como concepto (v1→v2) pero NO está implementado como pipeline (no hay código que tome v1 output y lo transforme a v2). Es **raw_to_processed** en intención pero **legacy_without_bridge** en realidad.

| Caso | Superficie A | Superficie B | Por qué es legítimo | Evidencia |
|------|-------------|-------------|---------------------|-----------|
| **Templates vs Extraction** | `block_types` + `day_block_templates` + `block_exercise_templates` (core.sql) | `extracted_blocks` + `extracted_exercises` (001) | Son entidades diferentes: templates definen la estructura de un programa (qué debería hacerse), extraction captura datos reales (qué se hizo según Reddit). Es legítimo que coexistan. La confusión viene de que ambos usan la palabra "block". | `core.sql:33` (block_types: A/accessory/B), `001_extraction_schema.sql:68` (extracted_blocks: tipos de extracción) |

| Caso | Superficie A | Superficie B | Por qué es legítimo | Evidencia |
|------|-------------|-------------|---------------------|-----------|
| **Extraction vs Logging** | `extracted_sessions` (001) | `training_sessions` (core.sql) | Son entidades diferentes: extracted_sessions captura lo que Reddit dice que se hizo, training_sessions es lo que el usuario confirma que hizo. Es legítimo que coexistan como "raw claim" vs "verified log". Pero hoy no hay puente que relacione una extracted_session con una training_session. | `001_extraction_schema.sql:26` (extracted_sessions), `core.sql:115` (training_sessions) |

---

# 5. Casos unresolved que bloquean SSOT final

| Caso | Superficie A | Superficie B | Qué falta para resolver | Bloquea |
|------|-------------|-------------|------------------------|---------|
| **exercises vs exercise_dictionary** | `exercises` table (28 ejercicios, category/equipment) | `exercise_dictionary` table (aliases, primary_muscles, movement_pattern) | No hay FK entre ellas. No hay JOIN en ningún código. No hay declaración de si son la misma entidad o entidades complementarias. ¿exercise_dictionary es un suplemento de exercises? ¿O son dos catálogos independientes? | Catálogo maestro de ejercicios |
| **extracted_blocks vs block_types** | `extracted_blocks` (7 tipos de extracción) | `block_types` (A/accessory/B de template) | No hay JOIN. No hay declaración de relación. ¿extracted_blocks.block_type debería mapear a block_types.code? ¿O son completamente independientes? | Definición de qué es un "bloque" |
| **extracted_sessions vs training_sessions** | `extracted_sessions` (K001, session_status) | `training_sessions` (autoincrement, date, energy_level) | No hay FK cruzada. No hay código que relacione una extracción con un log. ¿Son la misma sesión en diferentes estados (raw vs verified)? ¿O entidades diferentes? | Flujo de extracción → verificación |

---

# 6. Decisiones mínimas necesarias para declarar autoridad

## Sin romper etapas útiles

### Decisión 1: exercise_dictionary absorbe exercise_normalizer.py

**Acción:** Migrar los 30 ejercicios de EXERCISE_CANONICAL_MAP a exercise_dictionary como aliases. Eliminar exercise_normalizer.py. post_parser.py importa de exercise_dictionary vía query SQL.

**No rompe:** El pipeline de extracción sigue funcionando. exercise_dictionary ya existe y tiene datos.

**Fija autoridad:** exercise_dictionary es el único canonicalizador.

### Decisión 2: exercises table es el catálogo de display, exercise_dictionary es el catálogo de canonicalización

**Acción:** Declarar explícitamente que exercises es para templates/display (category, equipment) y exercise_dictionary es para parsing/canonicalización (aliases, movement_pattern). Agregar FK de exercises → exercise_dictionary si corresponde.

**No rompe:** generator.py sigue leyendo exercises. integrate_reddit_data.py sigue usando exercise_dictionary.

**Fija autoridad:** exercises para display, exercise_dictionary para canonicalización. Dos roles legítimos.

### Decisión 3: movement_pattern adopta los 12 valores del CHECK constraint

**Acción:** Crear mapping table o dict que mapee los 9 valores de exercise_normalizer.py y los 6 de integrate_reddit_data.py a los 12 valores del CHECK. Migrar datos existentes. Eliminar los vocabularios viejos.

**No rompe:** Los datos existentes se migran. El CHECK constraint ya define el target.

**Fija autoridad:** Los 12 valores del CHECK son el vocabulario oficial.

### Decisión 4: extracted_blocks es la fuente de bloques de extracción, block_types es la estructura de programa

**Acción:** Declarar que son entidades diferentes con nombres que no deben confundirse. extracted_blocks = "qué bloques se detectaron en Reddit". block_types = "qué tipos de bloques existen en un programa". No necesitan JOIN.

**No rompe:** Ninguno depende del otro hoy.

**Fija autoridad:** Dos entidades legítimas con propósito claro.

### Decisión 5: session_summary (v1) se deprecia, extracted_sessions (v2) es el pipeline activo

**Acción:** Migrar datos de session_summary a extracted_sessions si hay datos únicos. pipeline.py se reescribe para usar reddit_parser_v2.py + escribir a extracted_*. workouts.db se deprecia o se mantiene como archive.

**No rompe:** training.db ya tiene extracted_* tables. v2 parser ya existe.

**Fija autoridad:** extracted_sessions es la fuente de sesiones extraídas. training_sessions es el log del usuario. Dos entidades diferentes.

---

# Resumen de clasificaciones finales

| Entidad | Relación entre superficies | ¿Se puede fijar autoridad sin rediseño? |
|---------|---------------------------|----------------------------------------|
| **Exercise** | legacy_without_bridge + duplicate_illegitimate | Sí — declarar exercises (display) + exercise_dictionary (canonical). Migrar normalizer a dictionary. |
| **Block** | legacy_without_bridge + domain_vs_presentation | Sí — declarar extracted_blocks (extracción) ≠ block_types (programa). Son entidades diferentes. |
| **Session** | legacy_without_bridge + raw_to_processed (intención) | Sí — deprecar session_summary (v1), usar extracted_sessions (v2). Separar de training_sessions (logging). |
| **movement_pattern** | duplicate_illegitimate | Sí — adoptar 12 valores del CHECK. Crear mapping desde los otros vocabularios. |
