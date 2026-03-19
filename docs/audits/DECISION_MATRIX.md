# Decisiones Contractuales — SSOT Operativo

**Fecha:** 2026-03-19
**Objetivo:** Cerrar las 4 decisiones que bloquean SSOT operativo
**Alcance:** Solo decisiones, no auditoría adicional

---

# 1. Executive decision summary

De las 4 decisiones que bloquean SSOT:

- **2 están listas para decidir ahora** (Exercise canonicalization, movement_pattern vocabulary)
- **1 está lista con condición** (Session extraction authority — requiere aceptar que v2 reemplaza v1)
- **1 necesita un artefacto antes de decidir** (Boundary extraction vs logging — falta verificar si hay datos únicos en v1 que no estén en v2)

Si se aceptan las 3 decisiones listas, la ruta de migración mínima es: 3 dicts/mappings + 1 deprecation notice. No requiere schema change. No rompe readers existentes si se implementa como capa de compatibilidad.

---

# 2. Decision matrix

## Decision 1: Exercise canonicalization

| Campo | Valor |
|-------|-------|
| **Decision topic** | ¿Cuál es el canonicalizador oficial de ejercicios? |
| **Current conflict** | exercise_normalizer.py (30 ejercicios, Python dict) y exercise_dictionary (SQL table, aliases JSON) hacen el mismo trabajo con lógica diferente. exercises table (SQL, 28 ejercicios, category/equipment) es un tercer catálogo sin relación clara. |
| **Options considered** | **A)** exercise_dictionary absorbe exercise_normalizer.py — dictionary es el único canonicalizador, normalizer se elimina. **B)** exercises table absorbe ambos — un solo catálogo con todos los campos. **C)** Nuevo merged table que combine los tres. |
| **Recommended option** | **A) exercise_dictionary es el canonicalizador. exercises es el catálogo de display.** |
| **Why this option wins** | exercise_dictionary ya tiene la estructura correcta para canonicalización (canonical_name, aliases JSON, movement_pattern, is_verified). exercises tiene campos de display que dictionary no necesita (category, equipment, weight_type). Separar por propósito es más limpio que merge. No requiere crear tablas nuevas. |
| **What evidence supports it** | `exercise_dictionary` tiene `aliases` (JSON) diseñado para canonicalización (`002_exercise_dictionary.sql:9`). `exercises` tiene `category` (ballistic/grind/ accessory/conditioning) diseñado para display (`core.sql:16`). `generator.py:164` ya JOINea exercise_dictionary para movement_pattern. `generator.py:158` lee exercises para display. |
| **What remains uncertain** | ¿exercise_dictionary tiene aliases para todos los 30 ejercicios de exercise_normalizer.py? Falta verificar cobertura. Si faltan aliases, la migración requiere agregarlos. |
| **Readers/writers affected** | **Writers:** post_parser.py (actualmente usa normalizer, migraría a dictionary query). integrate_reddit_data.py (ya podría usar dictionary pero no lo hace). **Readers:** generator.py (ya lee exercises y hace JOIN con dictionary — no cambia). cli.py (lee exercises — no cambia). |
| **Migration cost** | Bajo. (1) Agregar aliases faltantes a exercise_dictionary para cubrir los 30 ejercicios de normalizer. (2) Cambiar post_parser.py para que importe de exercise_dictionary vía query en lugar de dict Python. (3) Eliminar EXERCISE_CANONICAL_MAP de normalizer.py. No schema change. No data migration. |
| **Rollback path** | Revertir post_parser.py al import de normalizer.py. Los aliases agregados a dictionary quedan como mejora sin daño. |
| **Decision status** | **ready_to_decide** — la separación por propósito (canonicalization vs display) está clara. Solo falta verificar cobertura de aliases (artefacto menor). |

## Decision 2: movement_pattern vocabulary

| Campo | Valor |
|-------|-------|
| **Decision topic** | ¿Qué set de valores de movement_pattern es el oficial? |
| **Current conflict** | exercise_normalizer.py define 9 valores. integrate_reddit_data.py define 6 valores. 001_extraction_schema.sql CHECK constraint define 12 valores. Son incompatibles ("press" ≠ "press_vertical"). |
| **Options considered** | **A)** Adoptar los 12 valores del CHECK constraint. **B)** Adoptar los 9 valores de exercise_normalizer.py. **C)** Nuevo vocabulario diseñado desde el sistema de clasificación triple (plano/cadena/patrón). |
| **Recommended option** | **A) Los 12 valores del CHECK constraint son el vocabulario oficial.** |
| **Why this option wins** | El CHECK constraint ya está definido y es el más completo (12 valores). Es el schema de training.db que es la DB más madura. Los 12 valores cubren todos los casos de los otros dos vocabularios (se puede mapear "press" → "press_vertical", "core" → "core_stability"). No requiere diseño nuevo. |
| **What evidence supports it** | `001_extraction_schema.sql:128-132` define CHECK constraint con 12 valores. Cada valor de exercise_normalizer.py (9) tiene mapping posible a los 12: "press" → "press_vertical", "core" → "core_stability", "cardio" → "conditioning". Los 6 valores de integrate_reddit_data.py son subset de los 12. |
| **What remains uncertain** | ¿Los 12 valores cubren todos los ejercicios del catálogo? Falta verificar si hay ejercicios que no encajan en ningún valor. Si hay ejercicios "unknown", necesitan clasificarse. |
| **Readers/writers affected** | **Writers:** post_parser.py (actualmente escribe 9 valores, migraría a 12). integrate_reddit_data.py (actualmente escribe 6 valores, migraría a 12). **Readers:** generator.py pattern command (filtra por exercise_dictionary.movement_pattern — necesita que los valores coincidan con los 12). |
| **Migration cost** | Bajo. (1) Crear mapping dict: {"press": "press_vertical", "core": "core_stability", "cardio": "conditioning", "mixed": "complex_mixed"}. (2) Actualizar MOVEMENT_PATTERN_MAP en normalizer.py para devolver valores del vocabulario de 12. (3) Actualizar map_movement_pattern en integrate_reddit_data.py (ya casi coincide, solo necesita agregar "carry" y "rotation"). (4) Opcional: UPDATE en exercise_detail para migrar valores existentes. |
| **Rollback path** | Revertir los dicts de mapping. Los datos migrados en exercise_detail pueden volver a valores viejos con UPDATE reverso si se guardó el mapping original. |
| **Decision status** | **ready_to_decide** — el CHECK constraint ya define el target. Solo falta verificar cobertura (artefacto menor). |

## Decision 3: Session extraction authority

| Campo | Valor |
|-------|-------|
| **Decision topic** | ¿Cuál es la fuente oficial de sesiones extraídas de Reddit? |
| **Current conflict** | session_summary (v1, workouts.db, 3 sesiones reales) y extracted_sessions (v2, training.db, 3 sesiones vía integrate_reddit_data.py) son dos implementaciones de la misma extracción. No hay puente entre ellas. |
| **Options considered** | **A)** extracted_sessions (v2) reemplaza session_summary (v1). workouts.db se deprecia. **B)** Ambas coexisten como etapas diferentes (v1=raw, v2=processed). **C)** Migrar datos de v1 a v2, eliminar v1. |
| **Recommended option** | **A) extracted_sessions es la autoridad de extracción. session_summary se deprecia.** |
| **Why this option wins** | v2 tiene schema más rico (session_status, non_training_tail, validation_notes, confidence scoring). v2 es el pipeline que integrate_reddit_data.py realmente usa. v1 tiene limitaciones conocidas (block_type siempre "main", role_in_session siempre "main_circuit"). Migrar v1→v2 es posible pero requiere verificar si hay datos únicos. |
| **What evidence supports it** | `001_extraction_schema.sql:26` (extracted_sessions con session_status, validation_notes). `schema.py:62` (session_summary sin session_status, sin validation_notes). `integrate_reddit_data.py:64` (INSERT a extracted_sessions). `pipeline.py:40` (INSERT a session_summary via post_parser). |
| **What remains uncertain** | **Falta verificar:** ¿Las 3 sesiones en session_summary (workouts.db) tienen datos que NO están en extracted_sessions (training.db)? Si session_summary tiene datos únicos (reddit_url, scraped_at), necesitan migrarse. Si son las mismas 3 sesiones, no hay migración de datos. **Artefacto requerido:** Comparar session_summary.reddit_url vs extracted_sessions.reddit_url para ver si hay sesiones en v1 que no estén en v2. |
| **Readers/writers affected** | **Writers:** pipeline.py (actualmente escribe session_summary, migraría a extracted_sessions). integrate_reddit_data.py (ya escribe extracted_sessions — no cambia). **Readers:** pipeline.py export_to_json (lee session_summary, migraría a extracted_sessions). Nadie más lee session_summary para analytics. |
| **Migration cost** | Medio. (1) Verificar si hay datos únicos en v1 (artefacto requerido). (2) Si hay datos únicos, INSERT a extracted_sessions desde session_summary. (3) Reescribir pipeline.py para usar reddit_parser_v2.py + escribir a extracted_sessions. (4) Deprecar workouts.db (mantener como archive o eliminar). |
| **Rollback path** | Si workouts.db no se elimina, se puede revertir pipeline.py al v1. Los datos en extracted_sessions quedan sin daño. |
| **Decision status** | **blocked_by_missing_evidence** — falta verificar si session_summary tiene datos únicos que no estén en extracted_sessions. **Artefacto requerido:** Query comparativa de reddit_urls entre ambas tablas. |

## Decision 4: Boundary between extraction and user logging

| Campo | Valor |
|-------|-------|
| **Decision topic** | ¿Cuál es la relación entre extracted_sessions (lo que Reddit dice) y training_sessions (lo que el usuario confirma)? |
| **Current conflict** | extracted_sessions y training_sessions viven en la misma DB (training.db) sin FK ni relación declarada. No hay código que relacione una extracción con un log. |
| **Options considered** | **A)** Separación clara: extracted = raw claim, training = verified log. Sin FK, son entidades independientes. **B)** FK bridge: training_sessions tiene extracted_session_id nullable que la vincula a la extracción fuente. **C)** Merge: una sola tabla con status (raw/verified). |
| **Recommended option** | **A) Separación clara sin FK. Son entidades independientes con propósito declarado.** |
| **Why this option wins** | Agregar FK ahora es premature — no hay código que necesite la relación. La separación es clara desde los schemas (extracted tiene session_status, non_training_tail; training tiene energy_level, day_template_id). Declarar la relación en docs es suficiente. Si en el futuro se necesita el puente, se agrega FK entonces (migration costo bajo). |
| **What evidence supports it** | `001_extraction_schema.sql:26` (extracted_sessions con session_status, non_training_tail — campos de extracción). `core.sql:115` (training_sessions con energy_level, day_template_id — campos de logging). Los campos son completamente diferentes — no hay overlap. `cli.py:396` (INSERT training_sessions sin referencia a extracted). `integrate_reddit_data.py:64` (INSERT extracted_sessions sin referencia a training). |
| **What remains uncertain** | ¿En el futuro se querrá vincular un log con su extracción fuente? Si sí, FK bridge es el camino. Pero hoy no hay caso de uso. |
| **Readers/writers affected** | **Ninguno.** No hay código que necesite la relación hoy. La decisión es puramente declarativa (documentar el boundary). |
| **Migration cost** | Cero. Solo documentar en schema o docs que extracted_sessions ≠ training_sessions y que tienen propósito diferente. |
| **Rollback path** | N/A — no hay cambio de código ni schema. |
| **Decision status** | **ready_to_decide** — la separación es clara desde los schemas. Solo requiere declaración documental. |

---

# 3. Decisions that are ready now

| # | Decision | Recommended option | Migration cost | Rollback |
|---|----------|-------------------|----------------|----------|
| 1 | Exercise canonicalization | exercise_dictionary es canonicalizador, exercises es display | Bajo (aliases + import change) | Revertir import |
| 2 | movement_pattern vocabulary | 12 valores del CHECK constraint | Bajo (mapping dicts) | Revertir dicts |
| 4 | Boundary extraction vs logging | Separación clara sin FK | Cero (solo docs) | N/A |

---

# 4. Decisions still blocked

| # | Decision | What blocks it | Artefacto requerido |
|---|----------|---------------|---------------------|
| 3 | Session extraction authority | No se sabe si session_summary tiene datos únicos que no estén en extracted_sessions | Query comparativa: `SELECT reddit_url FROM session_summary WHERE reddit_url NOT IN (SELECT reddit_url FROM extracted_sessions)` en ambas DBs |

---

# 5. Minimal migration sequence if ready decisions are accepted

## Paso 1: Declarar boundary extraction/logging (costo: 0)

- Documentar en `schema.py` o `core.sql` que extracted_sessions y training_sessions son entidades diferentes
- No code change

## Paso 2: Fijar movement_pattern vocabulary (costo: bajo)

- Crear mapping dict en `exercise_normalizer.py`:
  ```python
  PATTERN_LEGACY_MAP = {
      "press": "press_vertical",
      "core": "core_stability", 
      "cardio": "conditioning",
      "mixed": "complex_mixed",
  }
  ```
- Actualizar `get_movement_pattern()` para devolver valores del vocabulario de 12
- Actualizar `map_movement_pattern()` en `integrate_reddit_data.py` para que sus 6 valores coincidan con los 12
- Opcional: `UPDATE exercise_detail SET movement_pattern = 'press_vertical' WHERE movement_pattern = 'press'`

## Paso 3: Fijar exercise canonicalization (costo: bajo)

- Verificar cobertura de aliases en exercise_dictionary (query: ¿cuántos ejercicios de EXERCISE_CANONICAL_MAP no tienen alias?)
- Agregar aliases faltantes a exercise_dictionary
- Cambiar `exercise_normalizer.py:normalize_exercise_name()` para que consulte exercise_dictionary vía query en lugar de dict Python
- Eliminar `EXERCISE_CANONICAL_MAP` de exercise_normalizer.py

## Paso 4: Resolver sesión extraction (requiere artefacto primero)

- Ejecutar query comparativa entre session_summary y extracted_sessions
- Si no hay datos únicos en v1 → deprecar directamente
- Si hay datos únicos → migrar datos → deprecar
- Reescribir pipeline.py para usar v2

---

# Artefactos requeridos antes de implementar

| Artefacto | Para qué decisión | Qué hace | Cómo obtenerlo |
|-----------|------------------|----------|----------------|
| Cobertura de aliases | Decision 1 | Verificar que exercise_dictionary tiene aliases para los 30 ejercicios de normalizer | Query: `SELECT canonical_name FROM exercise_dictionary` vs EXERCISE_CANONICAL_MAP keys |
| Cobertura de patterns | Decision 2 | Verificar que los 12 valores cubren todos los ejercicios del catálogo | Query: `SELECT DISTINCT movement_pattern FROM exercises LEFT JOIN exercise_dictionary` |
| Comparativa session URLs | Decision 3 | Verificar si hay sesiones en v1 que no estén en v2 | Query: `SELECT reddit_url FROM session_summary` en workouts.db vs `SELECT reddit_url FROM extracted_sessions` en training.db |
