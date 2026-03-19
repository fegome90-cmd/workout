# Validación de Evidencia Faltante — Decisiones Contractuales

**Fecha:** 2026-03-19
**Objetivo:** Resolver las 3 incertidumbres que bloquean las decisiones SSOT

---

# 1. Veredicto de validación

**Las 3 decisiones están bloqueadas por un hallazgo no anticipado: los datos no existen.**

- **workouts.db está vacío** — 0 filas en session_summary, exercise_detail, block_summary. El pipeline nunca corrió o los datos se limpiaron.
- **exercise_dictionary no existe** — la tabla solo está en archivos SQL de migración que nunca se aplicaron a ninguna DB.
- **extracted_sessions/extracted_blocks/extracted_exercises no existen** — las tablas de extracción v2 nunca se crearon.
- **week_a.sql seed no se aplicó completamente** — exercises (10) y block_types (3) existen, pero block_exercise_templates, finisher_templates, day_block_templates tienen 0 filas.

Las decisiones propuestas asumían que estas tablas tenían datos y que se podía evaluar cobertura. No se puede. La pregunta no es "¿exercise_dictionary reemplaza a normalizer?" sino "¿exercise_dictionary existe?" — **no existe**.

---

# 2. Matriz de evidencia faltante resuelta

## Check A: Exercise canonicalization

| Chequeo | Query/check realizado | Resultado | Impacto en recomendación |
|---------|----------------------|-----------|-------------------------|
| ¿exercise_dictionary existe en alguna DB? | `sqlite3 training.db ".tables"` y `sqlite3 infra/training.db ".tables"` | **NO EXISTE** en ninguna DB. Solo en `002_exercise_dictionary.sql` (migration no aplicada). | **Bloqueante.** No se puede recomendar exercise_dictionary como canonicalizador si la tabla no existe. Primero debe aplicarse la migration. |
| ¿Cuántos ejercicios hay en exercises? | `SELECT COUNT(*) FROM exercises` en infra/training.db | **10 ejercicios** (Clean, Clean & Push Press, Goblet Squat, Half Snatch, Kneeling Press, Pull-up, Ring Dip, Ring Row, Strict Press, Swing) | Los 10 son subset de los 30 de EXERCISE_CANONICAL_MAP. Cobertura parcial solo si se asume que exercises es el catálogo. |
| ¿EXERCISE_CANONICAL_MAP tiene aliases que exercises no tiene? | Comparación manual: MAP tiene 49 keys (raw aliases) → 30 canonical names. exercises tiene 10 names. | **19 canonical names de MAP no están en exercises**: double jerk, double clean, double clean and jerk, squat, front squat, rdl, deadlift, single snatch, double snatch, row, kettlebell row, single arm row, chin-up, dip, push-up, sit-up, plank, hold, march, bike, run, jog, walk | exercises NO cubre MAP. Son catálogos diferentes con diferente propósito. |
| ¿Hay readers que usen exercises para algo más que display? | `grep -r "FROM exercises" training_data/src/` | `generator.py:158` (SELECT para display), `generator.py:164` (LEFT JOIN con exercise_dictionary que no existe), `cli.py:317` (SELECT para display). | Los reads son solo display/filter. No hay dependencia crítica de exercises como canonicalizador. |

**Veredicto Check A:** exercise_dictionary NO EXISTE como tabla. La recomendación de usarla como canonicalizador requiere primero aplicar la migration 002. exercises tiene solo 10 de 30 ejercicios de MAP — no es reemplazo. **La decisión sigue bloqueada** hasta que se aplique la migration o se decida un camino alternativo.

## Check B: movement_pattern vocabulary

| Chequeo | Query/check realizado | Resultado | Impacto en recomendación |
|---------|----------------------|-----------|-------------------------|
| ¿Qué valores de movement_pattern existen en workouts.db? | `SELECT DISTINCT movement_pattern FROM exercise_detail` | **Vacío** — 0 filas en exercise_detail. No hay datos de movement_pattern en ninguna DB. | **Bloqueante para validación de cobertura.** No se puede verificar si los 12 valores cubren los ejercicios reales porque no hay ejercicios reales con movement_pattern en DB. |
| ¿Qué valores produce exercise_normalizer.py? | Lectura de `MOVEMENT_PATTERN_MAP` en `exercise_normalizer.py:52-96` | **9 valores únicos**: hinge, press, squat, pull, push, core, cardio, mixed, carry (implícito por schema CHECK). Mapping: 30 ejercicios → 9 valores. | Los 9 son mapeables a los 12 del CHECK: press→press_vertical, core→core_stability, cardio→conditioning, mixed→complex_mixed. |
| ¿Qué valores produce integrate_reddit_data.py? | Lectura de `map_movement_pattern()` en `integrate_reddit_data.py:121-134` | **6 valores únicos**: hinge, press_vertical, pull, squat, core_stability, unknown. Mapping: substring match en nombre. | Los 6 son subset de los 12. Falta: carry, rotation, press_horizontal, conditioning, odd_object, complex_mixed. |
| ¿Hay ejercicios que queden sin clase al migrar a 12? | Análisis de EXERCISE_CANONICAL_MAP contra CHECK constraint | **2 ejercicios ambiguos**: "hold" y "march" no tienen mapping claro en los 12 valores. Podrían ser "core_stability" o "conditioning". "bike/run/jog/walk" serían "conditioning". | Ambigüedad menor. Se resuelve con decisión explícita (ej: hold→core_stability, march→conditioning). |

**Veredicto Check B:** No hay datos en DB para validar cobertura real. Los 12 valores del CHECK cubren todos los 9 valores de normalizer y los 6 de integrate_reddit_data con mapping directo. **La decisión puede cerrarse** si se acepta que la validación de cobertura se hace contra el catálogo de ejercicios (10 en exercises, 30 en MAP), no contra datos procesados.

## Check C: Session extraction authority

| Chequeo | Query/check realizado | Resultado | Impacto en recomendación |
|---------|----------------------|-----------|-------------------------|
| ¿Cuántas filas hay en session_summary? | `SELECT COUNT(*) FROM session_summary` | **0 filas.** workouts.db está vacío. | **Bloqueante.** No hay datos v1 que migrar. La pregunta "¿v1 tiene datos únicos?" no aplica — no hay datos. |
| ¿Cuántas filas hay en extracted_sessions? | `sqlite3 training.db ".tables"` | **La tabla NO EXISTE.** Migration 001 no aplicada. | **Bloqueante.** No hay tabla v2. No se puede comparar v1 vs v2 si ninguna tiene datos. |
| ¿Hay reddit_urls únicas en v1? | `SELECT reddit_url FROM session_summary` | **Vacío** — no hay URLs. | No hay datos que comparar. |
| ¿Hay campos en v1 que no sobrevivan en v2? | Comparación de schemas (schema.py vs 001_extraction_schema.sql) | v1 tiene: `avg_hr_raw`, `main_block_volume_kg`, `accessory_volume_kg`, `finisher_volume_kg`, `session_comparable_volume_kg`, `session_density_kg_per_min`, `peak_external_load_kg`. v2 NO tiene estos campos de métricas agregadas. v2 tiene: `session_status`, `non_training_tail`, `validation_notes`, `is_extracted`, `original_post_hint`. | Si hubiera datos en v1, los campos de métricas agregadas se perderían al migrar a v2. Pero no hay datos, así que es hipotético. |

**Veredicto Check C:** Ambas tablas están vacías o no existen. **La decisión puede cerrarse por defecto** — no hay datos v1 que preservar. La acción recomendada es: aplicar migration 001 para crear extracted_sessions, deprecar session_summary (ya está vacío), y correr el pipeline v2 sobre los 3 posts de raw-posts.json.

---

# 3. Decisiones que ya pueden cerrarse

| Decisión | Por qué puede cerrarse | Riesgo |
|----------|----------------------|--------|
| **movement_pattern vocabulary** | Los 12 valores del CHECK cubren todos los valores producidos por normalizer (9) e integrate_reddit_data (6) con mapping directo. No hay datos en DB que validar — la validación es contra código, no contra datos. | Bajo. Los 2 ejercicios ambiguos (hold, march) se resuelven con decisión explícita. |
| **Session extraction authority** | session_summary está vacío. extracted_sessions no existe pero puede crearse con migration. No hay datos v1 que preservar. La decisión es: aplicar migration 001, correr pipeline v2, deprecar v1. | Bajo. No hay datos que perder. |

---

# 4. Decisiones que siguen bloqueadas

| Decisión | Por qué sigue bloqueada | Qué falta |
|----------|------------------------|-----------|
| **Exercise canonicalization** | exercise_dictionary NO EXISTE como tabla. No se puede recomendar como canonicalizador si la tabla no fue creada. exercises tiene solo 10 de 30 ejercicios de MAP. | Aplicar migration 002 para crear exercise_dictionary. O decidir que exercises (con 10 ejercicios) es el catálogo y MAP se migra a exercises. |

---

# 5. Riesgo de cerrar en falso cada decisión

## movement_pattern vocabulary — RIESGO BAJO

**Riesgo:** Cerrar con "12 valores del CHECK" sin verificar cobertura real contra datos procesados.

**Por qué es bajo:** No hay datos procesados. La validación es contra el catálogo de ejercicios (10 en exercises, 30 en MAP). Los 12 valores cubren ambos catálogos con mapping directo. Los 2 ejercicios ambiguos son edge cases que se resuelven con decisión explícita.

**Si se cierra en falso:** Algún ejercicio futuro podría no encajar en los 12 valores. Se resuelve agregando un valor al CHECK constraint (ALTER TABLE, costo bajo).

## Session extraction authority — RIESGO BAJO

**Riesgo:** Cerrar con "v2 reemplaza v1" sin verificar si v1 tiene datos únicos.

**Por qué es bajo:** v1 está vacío (0 filas). No hay datos únicos que preservar. La migration 001 crea extracted_sessions con schema más rico.

**Si se cierra en falso:** Si en el futuro se llena session_summary por error, habría datos en v1 que no estarían en v2. Se previene deprecando session_summary (eliminar o marcar como legacy).

## Exercise canonicalization — RIESGO MEDIO

**Riesgo:** Cerrar con "exercise_dictionary es canonicalizador" sin que la tabla exista.

**Por qué es medio:** La recommendation es correcta en diseño pero no se puede implementar sin aplicar la migration primero. Si se cierra sin aplicar la migration, post_parser.py sigue usando MAP (que funciona pero no es SQL).

**Si se cierra en falso:** No hay riesgo de pérdida de datos. El riesgo es que la decisión quede como "decidida pero no implementada" y se olvide. Se previene con un TODO explícito: "aplicar migration 002 antes de migrar normalizer".

---

# 6. Estado real del repo (corrección de premisas anteriores)

Las auditorías previas asumían que las tablas tenían datos. La realidad:

| Tabla | DB | Estado real |
|-------|-----|-------------|
| session_summary | workouts.db | **VACÍA** (0 filas) |
| exercise_detail | workouts.db | **VACÍA** (0 filas) |
| block_summary | workouts.db | **VACÍA** (0 filas) |
| exercise_dictionary | NO EXISTE | Migration no aplicada |
| extracted_sessions | NO EXISTE | Migration no aplicada |
| extracted_blocks | NO EXISTE | Migration no aplicada |
| extracted_exercises | NO EXISTE | Migration no aplicada |
| exercises | infra/training.db | 10 filas (seed) |
| block_types | infra/training.db | 3 filas (seed) |
| training_types | infra/training.db | 4 filas (seed) |
| day_templates | infra/training.db | 7 filas (seed) |
| block_exercise_templates | infra/training.db | **VACÍA** (seed no aplicado) |
| finisher_templates | infra/training.db | **VACÍA** (seed no aplicado) |
| day_block_templates | infra/training.db | **VACÍA** (seed no aplicado) |
| training_sessions | infra/training.db | 2 filas (logging real) |
| session_sets | infra/training.db | 41 filas (logging real) |

**Conclusión:** El repo tiene pipeline code y schema definitions pero casi no tiene datos procesados. Las decisiones de SSOT deben considerar que el estado actual es "pre-datos" — las tablas se diseñaron pero no se llenaron.

---

# 7. Acciones mínimas para desbloquear

| Acción | Desbloquea | Costo |
|--------|-----------|-------|
| Aplicar migration 002 (exercise_dictionary) | Decision 1 (Exercise canonicalization) | Bajo (ejecutar SQL) |
| Aplicar migration 001 (extracted_*) | Decision 3 (Session extraction) | Bajo (ejecutar SQL) |
| Aplicar week_a.sql seed completo | Templates para testing | Bajo (ejecutar SQL) |
| Correr pipeline v2 sobre raw-posts.json (3 posts) | Datos reales para validar cobertura | Medio (ejecutar código) |
| Decidir hold/march mapping | Decision 2 (movement_pattern) | Cero (decisión explícita) |
