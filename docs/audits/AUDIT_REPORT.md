# Auditoría Técnica: Workout Repository

**Fecha:** 2026-03-19
**Alcance:** Repositorio completo (`kettlebell/` + `training_data/` + `docs/`)
**Metodología:** Inspección directa de archivos, trazabilidad de datos entre capas, verificación de uso real de cada campo/schema/modelo

---

# 1. Veredicto ejecutivo

El repositorio contiene **dos sistemas parcialmente solapados** que nunca se han integrado: uno en `kettlebell/scripts/` orientado a extracción de Reddit + generación hardcodeada, y otro en `training_data/` orientado a tracking de sesiones con schema relacional más avanzado.

**El repo es principalmente logging + analítica parcial**, no un motor de planificación. La generación de rutinas hoy es una lookup table hardcodeada en Python (25 ejercicios, 5 day types, 4 emphases), sin ninguna lógica de selección dinámica, sin clasificación por plano/cadena, sin secciones de warmup o conditioning, y sin capacidad de personalización.

**La brecha con el diseño conceptual es estructural.** El diseño describe un sistema de clasificación triple (plano/cadena/patrón), secciones con identidad, jerarquía macro→micro, y motor de selección. Nada de esto existe en código. Lo que existe son:
- 2 schemas SQL con campos que đựen soportar estos conceptos pero que ningún código llena ni consume
- Un parser que detecta `role_in_session` y `movement_pattern` pero siempre los hardcodea a `"main_circuit"` y `"mixed"`
- Un CLI que genera sesiones desde diccionarios Python estáticos
- Documentación avanzada que describe capacidades que no existen en software

**Un LLM hoy NO podría usar el sistema de forma confiable** para planificar. No hay catálogo consultable por plano/cadena, no hay reglas de sección, no hay motor de selección, no hay persistencia de ciclos, y no hay forma de entender qué hace cada ejercicio en el contexto de una sesión.

---

# 2. Inventario de superficies relevantes

| Superficie | Ruta/archivo | Tipo | Qué evidencia aporta |
|------------|-------------|------|---------------------|
| Schema Reddit pipeline | `kettlebell/scripts/db/schema.py` | schema | exercise_detail con movement_pattern, role_in_session, implement_type, volume_load |
| Schema training_data core | `training_data/infra/schema/core.sql` | schema | exercises (category), block_types, day_templates, finisher_templates, session_sets |
| Schema extraction | `training_data/infra/migrations/001_extraction_schema.sql` | schema | extracted_exercises con movement_pattern (12 valores), role_in_session (7 valores), confidence |
| Schema workout generator | `training_data/infra/migrations/008_workout_generator.sql` | schema | muscle_groups, exercise_muscles, training_cycles, cycle_weeks, workout_presets, generated_workouts |
| Schema warmup | `training_data/infra/schema/rutinas.sql` | schema | warmup_exercises con category, movement_pattern, preparation_for |
| Modelos CLI | `kettlebell/scripts/cli/models/session.py` | model | Exercise, Block, Session dataclasses |
| Enums CLI | `kettlebell/scripts/cli/models/enums.py` | model | DayType (5), Emphasis (4) |
| Normalizer | `kettlebell/scripts/parser/exercise_normalizer.py` | parser | EXERCISE_CANONICAL_MAP, MOVEMENT_PATTERN_MAP, IMPLEMENT_TYPE_MAP |
| Post parser | `kettlebell/scripts/parser/post_parser.py` | parser | detect_block_label, parse_exercise_line, role_in_session hardcoded |
| Reddit parser v2 | `kettlebell/scripts/parser/reddit_parser_v2.py` | parser | 5-stage parser, block_hint detection, confidence scoring |
| Load parser | `kettlebell/scripts/parser/load_parser.py` | parser | parse_load, normalize_kg |
| Volume calculator | `kettlebell/scripts/parser/volume_calculator.py` | parser | calculate_volume_load, calculate_system_load |
| Block A generator | `kettlebell/scripts/cli/generators/block_a.py` | generator | BLOCK_A_TEMPLATES hardcodeados por DayType |
| Block B generator | `kettlebell/scripts/cli/generators/block_b.py` | generator | _get_finishers hardcodeado por Emphasis |
| Accessory generator | `kettlebell/scripts/cli/generators/accessory.py` | generator | ACCESSORY_TEMPLATES hardcodeados por Emphasis |
| Session builder | `kettlebell/scripts/cli/generators/session_builder.py` | generator | build_session: orquesta generators hardcodeados |
| CLI main | `kettlebell/scripts/cli/main.py` | CLI | session create, session list, plan week, version |
| CLI training_data | `training_data/src/cli.py` | CLI | week, day, exercises, log, history |
| Generator CLI | `training_data/src/generator.py` | CLI | muscle, pattern, presets, build, cycle |
| Template markdown | `kettlebell/scripts/cli/templates/markdown.py` | output | render_session_markdown, slugify |
| Template obsidian | `kettlebell/scripts/cli/templates/obsidian_vault.py` | output | render_vault_session con frontmatter |
| Console | `kettlebell/scripts/cli/console.py` | output | Rich tables, panels, progress |
| Pipeline | `kettlebell/scripts/pipeline.py` | orchestration | scraper → parser → SQLite → JSON |
| Reddit integration | `training_data/integrate_reddit_data.py` | orchestration | Reddit data → extracted_sessions/blocks/exercises |
| Tests CLI | `kettlebell/scripts/tests/cli/` (4 files) | test | test_create_session, test_console, test_exceptions, test_integration |
| Tests parsers | `kettlebell/scripts/tests/test_parser.py`, `test_reddit_parser_v2.py` | test | parser edge cases |
| Tests generators | `kettlebell/scripts/tests/test_block_a.py`, `test_block_b.py`, `test_session_builder.py` | test | generator outputs |
| Tests training_data | `training_data/tests/` | test | test_cli_critical_paths, test_generator |
| Fixture raw-posts | `kettlebell/scripts/data/raw-posts.json` | fixture | 3 Reddit posts de ImportantDig1191 |
| Seed week_a | `training_data/infra/seeds/week_a.sql` | fixture | 28 ejercicios, 4 días de entrenamiento |
| Mock frontend | `kettlebell/src/features/workout/data/mockProgram.ts` | fixture | 5 días mock con prep + work blocks |
| Docs diseño | `docs/design/SESSION_DESIGN_SYSTEM.md` | doc | Sistema de clasificación triple, secciones, macro→micro |
| Docs investigación | `docs/research/MOVEMENT_CLASSIFICATION_FRAMEWORKS.md` | doc | Fascial chains, planes, patterns, McGill Big 3 |
| Docs approaches | `docs/design/CLI_APPROACHES.md` | doc | 4 approaches comparados |
| Docs architecture | `docs/architecture/ARCHITECTURE.md` | doc | Arquitectura del proyecto |

---

# 3. Matriz diseño vs repo

| Capacidad esperada | Estado real | Evidencia | Brecha | Severidad |
|-------------------|-------------|-----------|--------|-----------|
| **Clasificación por plano** | NO EXISTE | Ningún campo en ningún schema tiene "plane". Ningún código clasifica por plano. `docs/design/SESSION_DESIGN_SYSTEM.md` lo describe pero no hay implementación. | Total | Crítica |
| **Clasificación por cadena** | NO EXISTE | `training_data/infra/migrations/008_workout_generator.sql` tiene `muscle_groups` con `posterior_chain` como muscle, pero no hay campo "chain" ni "fascial_line". Ningún código clasifica por cadena. | Total | Crítica |
| **Clasificación por patrón** | IMPLEMENTADO PARCIALMENTE | `exercise_normalizer.py` tiene `MOVEMENT_PATTERN_MAP` con 30 ejercicios → 9 patrones (hinge, press, squat, pull, push, core, cardio, mixed). `training_data/001_extraction_schema.sql` define 12 valores de movement_pattern. Pero: (1) el normalizer solo cubre 30 ejercicios, (2) los patrones son inconsistentes entre sistemas ("press" vs "press_vertical"), (3) el parser post_parser.py hardcodea role_in_session="main_circuit" para TODOS los ejercicios sin distinguir patrones. | Alta | Alta |
| **role_in_session** | IMPLEMENTADO PERO DESCONECTADO | `schema.py` define 5 valores (main_circuit, accessory, finisher, prep, mobility). `post_parser.py` línea 150 hardcodea SIEMPRE a "main_circuit". `001_extraction_schema.sql` define 7 valores (main_circuit, accessory_strength, accessory_conditioning, finisher, skill_practice, warmup, unknown). El CRUD (`crud.py:92`) inserta el campo. Pero NUNCA se diferencia entre bloques — todos los ejercicios parseados van al mismo "Main" block. | Alta | Alta |
| **Bloques de sesión** | IMPLEMENTADO PERO RÍGIDO | `session_builder.py` genera 3 bloques (Block A, Accessory, Block B) pero SIEMPRE con la misma estructura. No hay warmup, no hay conditioning separado, no hay target separado. Los bloques son determinados por `DayType` y `Emphasis` con ejercicios hardcodeados. `training_data/infra/schema/core.sql` tiene `block_types` (A, accessory, B) y `day_block_templates`. El CLI training_data renderiza los 3 bloques correctamente. | Media | Alta |
| **Volumen/carga externa** | IMPLEMENTADO Y USADO | `volume_calculator.py` calcula `volume_load_external_kg = load × reps`. `schema.py` tiene el campo. El parser lo llena. El CRUD lo guarda. Pero: (1) no se usa en ningún reporte o analytics, (2) no hay agregación por sesión o semana, (3) el CLI no muestra volumen. | Implementado pero no usado | Media |
| **Carga interna** | NO EXISTE | `schema.py` tiene `system_volume_load_kg` (external + bodyweight). `volume_calculator.py` tiene `calculate_system_load`. Pero bodyweight_load_kg_raw nunca se llena (siempre None). No hay RPE en el pipeline de Reddit. `training_data/core.sql` tiene `rpe` en `session_sets` pero es para logging manual. | Parcial | Media |
| **Intensidad** | DECLARADO PERO NO IMPLEMENTADO | `training_data/008_workout_generator.sql` tiene `intensity_level` en workout_presets (low/medium/high). `training_data/infra/seeds/week_a.sql` tiene `rest_between_rounds_seconds` por training_type. Pero no hay cálculo de intensidad (% 1RM, RPE, density). | Baja | Baja |
| **Densidad** | DECLARADO PERO NO IMPLEMENTADO | `kettlebell/scripts/db/schema.py` tiene `density_load_kg_per_min` en block_summary. `block_summary` tiene `work_time_raw`. Pero: (1) work_time_raw nunca se llena, (2) density nunca se calcula, (3) no hay código que compute density = volume/time. | Baja | Baja |
| **Fatiga** | NO EXISTE | Ningún campo en ningún schema. Ningún código calcula fatiga (acumulada, aguda, crónica). `training_data/core.sql` tiene `energy_level` en training_sessions pero es input manual, no cálculo. | Total | Media |
| **Agregación semanal** | NO EXISTE | `training_data/008_workout_generator.sql` tiene `cycle_weeks` con `volume_target` e `intensity_target`. Pero: (1) no hay código que agregue volumen por semana, (2) no hay código que compare week vs week, (3) `generator.py` crea ciclos pero no calcula métricas. | Total | Alta |
| **Monotonía** | NO EXISTE | Ningún campo, ningún cálculo. No hay forma de medir ratio volumen/intensidad. | Total | Baja |
| **Strain** | NO EXISTE | Ningún campo, ningún cálculo. | Total | Baja |
| **Baseline/agudo** | NO EXISTE | No hay concepto de baseline. No hay comparación agudo vs crónico. `energy_level` existe pero no se usa para trending. | Total | Baja |
| **Integración con LLM** | NO EXISTE | Ningún código invoca un LLM. No hay prompts, no hay structured output, no hay validación de respuestas LLM. Los docs (`CLI_APPROACHES.md`) lo describen como futuro. | Total | N/A (futuro) |

---

# 4. Lo que sí está implementado de verdad

## Usable hoy

1. **Extracción de Reddit a SQLite** — `pipeline.py` + `reddit_parser_v2.py` + `integrate_reddit_data.py` parsean posts de Reddit y guardan en `training_data` con extractions schema. 3 sesiones reales procesadas (K002, K003, K004). `kettlebell/scripts/data/raw-posts.json` tiene los datos fuente.

2. **Catálogo de ejercicios en SQL** — `training_data/infra/seeds/week_a.sql` define 28 ejercicios con categoría (ballistic/grind/accessory/conditioning), equipment, weight_type. `training_data/infra/schema/core.sql` define la tabla `exercises`. El CLI `training_data/src/cli.py exercises` lista el catálogo.

3. **Template de semana con bloques** — `training_data/infra/seeds/week_a.sql` define Week A con 4 días de trabajo, cada uno con Block A + Accessory + Block B. El CLI `training_data/src/cli.py day 1` renderiza los 3 bloques correctamente con ejercicios, sets, reps, pesos.

4. **Logging de sesiones** — `training_data/src/cli.py log` inserta training_sessions. `training_data/src/cli.py history` muestra historial con energy_level.

5. **Generación hardcodeada de sesiones** — `kettlebell/scripts/cli/main.py session create` genera sesiones con ejercicios fijos por DayType/Emphasis. Funciona pero no es dinámico.

6. **Output markdown y Obsidian** — `kettlebell/scripts/cli/templates/` renderiza sesiones en markdown simple y Obsidian vault con frontmatter.

7. **Cálculo de volumen por ejercicio** — `volume_calculator.py` calcula `load × reps` correctamente. El parser lo llena.

## Usable con pequeño ajuste

8. **Búsqueda por muscle group** — `training_data/src/generator.py muscle shoulders` consulta `exercise_muscles` + `muscle_groups`. Funciona si los datos están cargados. Pero la clasificación es por músculo, no por cadena/plano.

9. **Búsqueda por movement pattern** — `training_data/src/generator.py pattern hinge` consulta `exercise_dictionary`. Funciona pero solo cubre los ejercicios en el diccionario, y los patrones son inconsistentes entre sistemas.

10. **Workout presets** — `training_data/008_workout_generator.sql` define 6 presets (Shoulder Focus, Leg Day, etc.) con target_muscles. `generator.py presets` los lista. Pero no hay motor que use los presets para generar sesiones.

## Existe pero no sirve todavía

11. **Cycles/weeks** — `training_data/src/generator.py cycle` crea training_cycles y cycle_weeks en DB. Pero no calcula métricas, no progresa, no genera sesiones.

12. **Generated workouts** — `training_data/008_workout_generator.sql` tiene tabla `generated_workouts` pero ningún código la escribe.

13. **Warmup exercises** — `training_data/infra/schema/rutinas.sql` define tabla `warmup_exercises` con category y movement_pattern. Pero no hay seed data, no hay código que la consulte, no hay integración con el generador.

---

# 5. Lo que sigue siendo solo arquitectura o intención

1. **Clasificación por plano de movimiento** — Solo existe en `docs/design/SESSION_DESIGN_SYSTEM.md`. Ningún campo en ningún schema. Ningún código.

2. **Clasificación por cadena fascial** — Solo existe en `docs/research/MOVEMENT_CLASSIFICATION_FRAMEWORKS.md`. `muscle_groups` tiene "posterior_chain" como muscle, no como cadena fascial.

3. **Secciones con identidad (warmup, pre-conditioning, conditioning, target, accessory, finisher)** — Solo existe en `docs/design/SESSION_DESIGN_SYSTEM.md`. El código actual tiene 3 bloques rígidos (A, Accessory, B).

4. **Ejercicios fijos de warmup (shoulder rotation, dead hang, McGill Big 3)** — Solo existe en `docs/design/SESSION_DESIGN_SYSTEM.md`. `kettlebell/src/features/workout/data/mockProgram.ts` tiene McGill Big 3 como prep pero es mock data hardcodeada.

5. **Motor de selección por reglas** — Solo existe en `docs/design/CLI_APPROACHES.md`. No hay código que filtre ejercicios por plano/cadena/patrón.

6. **Jerarquía macro→micro** — `training_data/008_workout_generator.sql` tiene `training_cycles` y `cycle_weeks` pero ningún código las usa para progresión real.

7. **Personalización diaria (RPE, estado del usuario)** — Solo existe en `docs/design/SESSION_DESIGN_SYSTEM.md` y `docs/design/CLI_APPROACHES.md`. `training_data/core.sql` tiene `rpe` en `session_sets` pero es para logging, no para planificación.

8. **Motor de reglas YAML** — Solo existe en `docs/design/CLI_APPROACHES.md`.

9. **Integración LLM** — Solo existe en `docs/design/CLI_APPROACHES.md`.

10. **Agregación semanal de métricas** — No existe en ningún código.

---

# 6. Contradicciones y puntos blandos

## Contradicción 1: Schema avanzado, código que no lo usa

`kettlebell/scripts/db/schema.py` define `exercise_detail` con `movement_pattern`, `role_in_session`, `implement_type`, `volume_load_external_kg`, `volume_load_system_kg`, `density_load_kg_per_min`. Pero:
- `post_parser.py` hardcodea `role_in_session="main_circuit"` para TODOS los ejercicios (línea 150)
- `volume_calculator.py` calcula volume pero el resultado no se usa en ningún reporte
- `density_load_kg_per_min` nunca se calcula porque `work_time_raw` nunca se llena
- El CRUD guarda estos campos pero nadie los lee

## Contradicción 2: Dos schemas que no se hablan

`kettlebell/scripts/db/schema.py` y `training_data/infra/schema/core.sql` definen sistemas diferentes:
- kettlebell: `exercise_detail`, `block_summary`, `session_summary` (extraction-focused)
- training_data: `exercises`, `block_types`, `day_templates`, `finisher_templates`, `training_cycles` (template-focused)

No hay código que sincronice entre ellos. No hay shared types. No hay migración o referencia cruzada. Son dos sistemas aislados.

## Contradicción 3: Parser detecta bloques pero no los usa

`post_parser.py` tiene `detect_block_label()` que detecta "warmup", "accessory", "finisher", "mobility" en líneas. Pero nunca se invoca en `parse_post()`. Todo va a un solo block "Main".

`reddit_parser_v2.py` Stage 2 tiene `detect_delimiters()` que detecta block_hint ("main", "accessory", "prep"). Pero Stage 5 no usa block_hint — todo va a un solo block "Main" (línea 402-409).

## Contradicción 4: movement_pattern existe en 3 sistemas diferentes con valores diferentes

- `kettlebell/scripts/db/schema.py`: 9 valores (hinge, press, squat, pull, push, core, cardio, mixed + carry)
- `kettlebell/scripts/parser/exercise_normalizer.py`: 9 valores (hinge, press, squat, pull, push, core, cardio, mixed — sin carry explícito)
- `training_data/001_extraction_schema.sql`: 12 valores (hinge, press_vertical, press_horizontal, squat, pull, carry, rotation, core_stability, conditioning, odd_object, complex_mixed, unknown)

Los valores no son consistentes. "press" vs "press_vertical"/"press_horizontal". "core" vs "core_stability". "cardio" vs "conditioning". Ningún código reconcilia estas diferencias.

## Contradicción 5: CLI genera sesiones pero no puede leerlas

`kettlebell/scripts/cli/main.py session create` genera markdown. Pero no hay comando para leer una sesión generada, consultar su contenido, o agregarla a un ciclo. `training_data/src/cli.py day` lee de la DB pero de templates pre-seedados, no de sesiones generadas.

## Contradicción 6: Workout generator tiene schema pero no tiene motor

`training_data/008_workout_generator.sql` define `workout_presets`, `generated_workouts`, `v_routine_builder_options` view. Pero `training_data/src/generator.py build` hace un SELECT simple por muscle group y categoría — no usa presets, no escribe a generated_workouts, no respeta la view. Es un lookup básico, no un motor de generación.

## Contradicción 7: Frontend mock no coincide con backend

`kettlebell/src/features/workout/data/mockProgram.ts` tiene estructura `prep + work` con tags (HEAVY, MAIN, FINISHER, MOBILITY, RECOVERY). Pero el backend genera `Block A + Accessory + Block B`. El mock tiene "McGill Curl-up" como prep pero el backend no genera warmup. El mock tiene "Everest Complex" como HEAVY pero el backend no tiene concepto de heavy block.

---

# 7. Brecha mínima para volverlo útil para planificación

Para que un LLM pueda entender la sesión, distinguir bloques, estimar carga, acumular microciclo y no planificar a ciegas, se necesitan estas piezas mínimas:

1. **Catálogo de ejercicios consultable por patrón + categoría** — Ya existe en `training_data/infra/seeds/week_a.sql` (28 ejercicios). Necesita: query que devuelva ejercicios filtrados por pattern + category. Ya casi está en `generator.py` pero necesita limpieza.

2. **Reglas de sección (qué va en cada bloque)** — No existe. Mínimo: un dict/JSON que mapee `section → allowed_patterns + allowed_categories`. Ejemplo: `{warmup: [mobility], conditioning: [ballistic, grind], target: [grind], finisher: [ballistic, conditioning]}`.

3. **Bloques de sesión diferenciados** — Parcialmente existe. `training_data/core.sql` tiene `block_types` (A, accessory, B). Necesita: agregar "warmup" y "conditioning" como block types, o reestructurar.

4. **Agregación de volumen por sesión** — El cálculo existe (`volume_calculator.py`). Necesita: query que sume volume_load por session_id, y que lo muestre en el CLI.

5. **Ciclo semanal con progresión** — `training_data/008_workout_generator.sql` tiene `training_cycles` y `cycle_weeks`. Necesita: código que asocie sesiones a cycle_weeks y que calcule volumen total por semana.

**No se necesita** (para el mínimo viable): clasificación por plano, cadena fascial, motor de reglas YAML, integración LLM, monotonía, strain. Esos son refinamientos posteriores.

---

# 8. Prioridad de trabajo

| # | Cambio | Por qué importa | Esfuerzo | Dependencia | Impacto planificación |
|---|--------|-----------------|----------|-------------|----------------------|
| 1 | Unificar movement_pattern a un solo set de valores | Hay 3 sistemas con valores diferentes. Sin esto, la clasificación es inútil. | Bajo | Ninguna | Alto — base para todo filtrado |
| 2 | Dejar de hardcodear role_in_session="main_circuit" | El parser debe asignar rol real según el bloque detectado. Sin esto, no hay distinción entre bloques. | Bajo | #1 | Alto — permite distinguir bloques |
| 3 | Activar detect_block_label() en post_parser.py | El código existe pero no se invoca. Activarlo permite parsear warmup, accessory, finisher por separado. | Bajo | #2 | Alto — permite sesiones multi-bloque |
| 4 | Crear tabla/query de reglas de sección | Mínimo: qué patrones y categorías van en warmup/conditioning/target/accessory/finisher. | Medio | #1 | Alto — permite selección dinámica |
| 5 | Agregar volumen por sesión al CLI | El cálculo existe pero no se muestra. Mostrarlo permite al LLM estimar carga. | Bajo | Ninguna | Medio — feedback de carga |
| 6 | Unificar schemas (kettlebell + training_data) o elegir uno | Dos sistemas aislados generan confusión. Elegir uno y migrar. | Alto | Todas | Medio — reduce duplicación |
| 7 | Agregar block types "warmup" y "conditioning" | El diseño requiere 5-6 secciones. Actualmente hay 3. | Bajo | #4 | Medio — permite estructura completa |
| 8 | Conectar generator.py build con generated_workouts | El schema existe pero no se escribe. Conectar permite tracking de sesiones generadas. | Medio | #4 | Medio — persistencia |
| 9 | Agregar agregación semanal de volumen | Permite al LLM entender carga acumulada y progresión. | Medio | #5 | Bajo — refinamiento |
| 10 | Implementar clasificación por plano | Completar el modelo de clasificación triple. | Alto | #1 | Bajo — refinamiento |

---

# Notas finales

- **No hay código muerto significativo.** Todo lo que existe se usa o se usó recientemente. El problema no es código muerto, es código que no llega a donde debería.
- **Los tests existen pero son superficiales.** Testean que los generators devuelvan algo, no que la lógica sea correcta o que los datos fluyan entre capas.
- **La documentación está muy adelantada al código.** Los docs describen un sistema que no existe. Esto es útil como visión pero peligroso si se confunde con estado actual.
- **El seed data de training_data es el activo más valioso.** 28 ejercicios clasificados por categoría, con bloques, finishers, y pesos recomendados. Es la base real sobre la que construir.
