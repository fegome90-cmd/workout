# 1. Veredicto ejecutivo

La distancia entre el repo actual y el modelo objetivo es **estructural**.

Hoy el repo tiene tres cosas reales, pero separadas:
- **parsering parcial** de posts Reddit;
- **templates de sesiones/bloques**;
- **logging muy superficial** de sesiones.

No tiene hoy un sistema operativo que una:
- ejercicio → bloque → sesión → semana/microciclo,
- carga externa + carga interna,
- distribución del estímulo,
- fatiga acumulada.

La parte más aprovechable ya existe en semillas:
- bloques explícitos (`main/accessory/finisher`, y en otros lados `prep`);
- `movement_pattern`;
- `role_in_session`;
- `volume_load` por ejercicio en el parser v1;
- tablas para sets con `rpe` en `training_data`.

Pero esas semillas **no están conectadas end-to-end**, muchas no se llenan, otras son placeholders, y varias viven en taxonomías incompatibles entre capas.

En el estado actual, el sistema sirve para:
- **describir/templates de workouts**,
- **extraer parcialmente ejercicios**,
- **registrar encabezados de sesión**.

No sirve todavía para:
- análisis serio de sesión,
- análisis semanal,
- ni planificación asistida real para un LLM.

La UI además sigue mayormente en **mock data**, y el runtime versionado está prácticamente vacío (`workouts.db` sin filas; `sessions.json` vacío; `training_data/data/` vacío).

# 2. Inventario de evidencia del repo

| Superficie | Archivo/ruta | Qué existe realmente | Evidencia concreta |
|---|---|---|---|
| Schema ingestión workouts | `kettlebell/scripts/db/schema.py` | Tablas `exercise_detail`, `block_summary`, `session_summary` con muchas columnas de resumen/densidad | `schema.py:12-39`, `44-57`, `62-78` |
| Persistencia real workouts | `kettlebell/scripts/db/crud.py` | Se persisten bien detalles de ejercicio; sesión y bloque guardan casi solo identidad/metadatos mínimos | `crud.py:22-53`, `56-75`, `78-111` |
| Pipeline operativo | `kettlebell/scripts/pipeline.py` | Sigue usando parser v1; exporta JSON plano; no calcula agregados de bloque/sesión | `pipeline.py:14-17`, `39-40`, `53-84`, `134-165` |
| Parser v1 | `kettlebell/scripts/parser/post_parser.py` | Calcula `movement_pattern`, `implement_type`, `volume_load`, etc.; `role_in_session` fijo en `main_circuit`; colapsa todo a un bloque Main | `post_parser.py:145-169`, `149-150`, `199-214` |
| Parser v2 | `kettlebell/scripts/parser/reddit_parser_v2.py` | Segmenta mejor y filtra ruido; detecta hints de bloque; pero no calcula pattern/role/volume y devuelve un solo bloque Main | `reddit_parser_v2.py:145-184`, `298-370`, `399-428` |
| Clasificación de patrones | `kettlebell/scripts/parser/exercise_normalizer.py` | `movement_pattern` plano (`hinge/press/squat/pull/...`), sin primary/secondary | `exercise_normalizer.py:52-96`, `150-151` |
| Cálculo de volumen | `kettlebell/scripts/parser/volume_calculator.py` | `volume_load` por ejercicio existe; exclusión simple de holds/cardio | `volume_calculator.py:24-50` |
| Modelo de bloques en CLI | `kettlebell/scripts/cli/models/session.py` | La sesión sí se modela como `block_a`, `accessory`, `block_b`; `total_volume()` cuenta reps, no carga | `session.py:20-32`, `35-80` |
| Export template CLI | `kettlebell/scripts/cli/templates/obsidian_vault.py` | RPE target estático por `day_type`; volumen estimado solo para Block A; métricas post-sesión quedan vacías | `obsidian_vault.py:53-61`, `73`, `86-88`, `104-121`, `170-179` |
| Schema training core | `training_data/infra/schema/core.sql` | Templates semanales/bloques + `training_sessions` + `session_sets`/`session_finisher_sets` con `rpe` | `core.sql:45-108`, `115-162` |
| Schema extracción Reddit | `training_data/infra/migrations/001_extraction_schema.sql` | `extracted_sessions`, `extracted_blocks`, `extracted_exercises` con `movement_pattern`, `role_in_session`, duración, carga | `001_extraction_schema.sql:26-62`, `68-104`, `110-164` |
| Generator/cycles | `training_data/infra/migrations/008_workout_generator.sql`, `training_data/src/generator.py` | Hay tablas de ciclos/presets/músculos; el generador filtra ejercicios por músculo/categoría y crea ciclos básicos, no planifica carga/fatiga | `008_workout_generator.sql:60-158`, `generator.py:325-440`, `442-470` |
| Logging CLI | `training_data/src/cli.py` | `log` solo inserta una fila en `training_sessions`; no guarda sets ni finishers ejecutados | `cli.py:365-404` |
| Reporting/export | `training_data/src/obsidian_export.py` | Exporta markdown desde templates; la progresión semanal del ciclo es hardcoded; RPE/tiempo/sueño quedan manuales | `obsidian_export.py:115-210`, `244-289` |
| Frontend metrics | `kettlebell/src/features/metrics/MetricsPage.tsx` | Tarjetas mock (`4.2k`, `91%`, `7.8`), sin consumo de datos reales | `MetricsPage.tsx:17-31` |
| Contrato frontend latente | `kettlebell/src/features/metrics/useSessions.ts` | Espera volumen/densidad por sesión y bloque, pero lee `sessions.json` vacío y no se usa | `useSessions.ts:3-67`; `kettlebell/src/data/sessions.json:1-5` |
| Frontend workout/cycles | `kettlebell/src/features/workout/WorkoutPage.tsx`, `workout/data/mockProgram.ts`, `cycles/CyclesPage.tsx` | Workout con mocks; ciclos es placeholder | `WorkoutPage.tsx:5-104`, `mockProgram.ts:26-121`, `CyclesPage.tsx:38-45` |
| Tests DB/parser | `kettlebell/scripts/tests/*` | Cubren schema/CRUD/parser, pero no agregación real de sesión o microciclo | `test_schema.py:18-49`, `test_crud.py:27-246`, `test_parser.py:19-97`, `test_reddit_parser_v2.py:28-291` |
| Tests training_data | `training_data/tests/*` | Cobertura superficial; además el harness mockea `typer` y rompe validación real | `test_generator.py:26-90`, `test_cli_critical_paths.py:40-135`, `conftest.py:1-12` |
| Estado runtime del repo | `kettlebell/data/workouts.db`, `kettlebell/src/data/sessions.json`, `training_data/data/` | Sin datos operativos reales | consulta local: `workouts.db` con 0 filas en sus 3 tablas; `sessions.json` con `sessions: []`; `training_data/data/` vacío |

# 3. Matriz de contraste contra el modelo objetivo

| Capacidad objetivo | Estado actual | Evidencia en repo | Brecha | Severidad |
|---|---|---|---|---|
| `pattern_primary` | EXISTE PERO ESTÁ MAL MODELADA | `movement_pattern` plano en `exercise_normalizer.py:52-96`; taxonomía distinta en `001_extraction_schema.sql:128-132` | No existe jerarquía `hip/knee/ankle/spine/...` ni consistencia entre capas | alta |
| `pattern_secondary` | NO EXISTE | No aparece campo secundario en `exercise_detail` ni `extracted_exercises` | Sin hinge/squat/lunge/carry/rotation como segunda dimensión estable | alta |
| `role_in_session` | EXISTE PARCIALMENTE | Campo existe en schemas (`schema.py:20-22`, `001_extraction_schema.sql:133-136`), pero v1 lo fija a `main_circuit` (`post_parser.py:149-150`) e integración training_data también (`integrate_reddit_data.py:178-180`) | Existe nominalmente, no como clasificación confiable | alta |
| `volume_load` | EXISTE PARCIALMENTE | v1 calcula `volume_load_external_kg` y `volume_load_system_kg` (`post_parser.py:142-165`, `volume_calculator.py:24-42`) | Solo por ejercicio en una rama; v2 no lo calcula; la capa de sesión no lo resume | media |
| `intensity_zone` | NO EXISTE | Hay `rpe_target` estático por `day_type` en template (`obsidian_vault.py:170-179`) y `intensity_target` en `cycle_weeks` (`008_workout_generator.sql:83-85`) | No hay zona de intensidad por ejercicio ni cálculo operativo | alta |
| `density_score` | NO EXISTE | No hay score 0-10 por ejercicio | Las únicas densidades son columnas latentes a nivel bloque/sesión | alta |
| `fatigue_score` | NO EXISTE | No hay campo ni cálculo de fatiga por ejercicio/sesión | Sin señal usable por LLM | alta |
| `stimulus_vector` | EXISTE PARCIALMENTE | `muscle_groups` + `exercise_muscles` (`008_workout_generator.sql:8-54`), `primary_muscles` en `exercise_dictionary` (`001_extraction_schema.sql:187-201`) | No hay vector 0-10 por regiones/atributos ni agregado por sesión | alta |
| `external_load_total` | EXISTE PERO ESTÁ LATENTE / NO EXPLOTADA | Columnas `session_comparable_volume_kg` y volúmenes por bloque existen en `schema.py:68-73`; `useSessions.ts` las espera (`useSessions.ts:5-20`) | No se calculan ni se llenan | alta |
| `internal_load` | EXISTE PARCIALMENTE | `session_sets.rpe` existe en schema (`core.sql:141`), export markdown deja RPE/tiempo vacíos (`obsidian_export.py:173-180`) | No hay `sRPE * duration`, ni captura end-to-end de duración+sRPE | alta |
| `density_session` | EXISTE PERO ESTÁ LATENTE / NO EXPLOTADA | `session_density_kg_per_min` y `density_load_kg_per_min` existen en `schema.py:49-55`, `71-72` | No hay cálculo ni persistencia real | alta |
| `section_balance` | EXISTE PARCIALMENTE | Bloques A/accessory/B en `session.py:45-47`, `core.sql:67-108`; hints prep/accessory/finisher en parser v2 (`reddit_parser_v2.py:175-180`) | Hay unidades de sesión, pero no proporciones, duración por bloque ni balance porcentual | media |
| `pattern_balance` | EXISTE PERO ESTÁ LATENTE / NO EXPLOTADA | `movement_pattern` existe por ejercicio (`schema.py:20`, `post_parser.py:149`) | No hay agregación por sesión/semana | alta |
| `weekly_hard_sets_by_region` | NO EXISTE | No hay query, vista ni job semanal; `cycle_weeks` no lo calcula | Imposible con logging actual | alta |
| `weekly_exposures_by_pattern` | NO EXISTE | No hay agregación semanal sobre `movement_pattern` | Falta capa semanal | alta |
| `weekly_internal_load` | NO EXISTE | No hay cálculo semanal ni inputs completos de carga interna | Falta captura y agregación | alta |
| `weekly_monotony` | NO EXISTE | No hay serie semanal diaria calculada | Falta base estadística | alta |
| `weekly_strain` | NO EXISTE | No hay monotony ni weekly load operativos | Falta casi todo el modelo | alta |
| `acute_vs_baseline` | NO EXISTE | No hay baseline rolling ni comparadores agudos/crónicos | Falta historial útil y agregación | alta |

# 4. Lo que ya está bien encaminado

## reusable now
- **Unidades de planificación por bloque** ya existen en varios lados:
  - `block_a/accessory/block_b` en `kettlebell/scripts/cli/models/session.py:35-80`
  - templates de bloque en `training_data/infra/schema/core.sql:67-108`
- **Carga externa por ejercicio** ya puede existir en la rama v1:
  - `external_load_per_rep_kg`, `total_reps_num`, `volume_load_external_kg` en `post_parser.py:152-165`
- **Schemas de extracción más ricos** ya contemplan `movement_pattern`, `role_in_session`, duración y bloque:
  - `001_extraction_schema.sql:26-62`, `68-104`, `110-164`

## reusable with minor refactor
- **Columnas resumen ya creadas** para bloque/sesión:
  - `block_summary` y `session_summary` en `schema.py:44-78`
  - hoy no se llenan, pero evitan crear todo desde cero
- **Mapeo muscular** (`muscle_groups`, `exercise_muscles`) puede servir como base para un stimulus vector
  - `008_workout_generator.sql:8-54`
- **Contrato frontend** para sesiones ya existe:
  - `useSessions.ts:3-67`
  - necesita datos reales y consumo real

## misleading / needs redesign
- **Parser v2 parece mejor**, pero hoy no entrega semántica suficiente para planificación:
  - no pattern/role/volume; bloque único Main
- **`movement_pattern` existe**, pero significa cosas distintas según capa
- **`log` en training_data parece logging de workout**, pero hoy solo guarda encabezado de sesión
- **Metrics UI parece tablero real**, pero son mocks
- **Exports Obsidian parecen analíticos**, pero varias métricas son vacías o hardcoded

# 5. Lo que está blando o mal resuelto

- **Split-brain del parser**
  - v1 tiene más campos “útiles para fitness”, pero es frágil y tiene bug en `session_type_raw` (`post_parser.py:177-179`)
  - v2 segmenta mejor texto, pero perdió semántica analítica y no materializa bloques reales
  - el pipeline productivo sigue en v1 (`pipeline.py:16`, `39-40`)

- **Bloques detectados pero mal representados**
  - v2 detecta hints de `prep/accessory/finisher`, pero el output final colapsa todo a `Main` (`reddit_parser_v2.py:399-409`)
  - eso rompe la restricción conceptual clave del modelo objetivo

- **Nominalidad sin uso**
  - `session_summary` y `block_summary` tienen columnas de densidad/volumen, pero nadie las calcula (`schema.py:44-78` vs `crud.py:22-75`)
  - `useSessions.ts` espera volumen/densidad, pero `sessions.json` está vacío y el hook no alimenta la UI

- **Duplicidad entre capas**
  - `kettlebell/scripts/db` modela ingestión/summary
  - `training_data/infra/schema` modela templates + logging + extracción
  - `kettlebell/scripts/cli/models/session.py` modela sesiones planificadas
  - estas capas no comparten una taxonomía ni una ruta de datos única

- **Problemas de naming**
  - `movement_pattern` no es estable:
    - v1: `hinge/press/squat/pull/push/core/cardio/mixed`
    - extracción training_data: `hinge/press_vertical/press_horizontal/...`
  - esto hace difícil derivar `pattern_balance` reproducible

- **Cálculos imposibles con datos actuales**
  - `weekly_monotony`, `weekly_strain`, `acute_vs_baseline`: imposibles sin serie diaria confiable
  - `internal_load`: imposible sin duración real + sRPE real por sesión
  - `weekly_hard_sets_by_region`: imposible sin sets ejecutados + mapeo anatómico usable
  - `section_balance`: imposible sin duración/volumen por bloque bien materializados

- **Debt de tests**
  - parser tests pasan, pero no prueban bien separación real de bloques
  - DB tests cubren schema/CRUD, no agregación
  - training_data tests son superficiales y el harness está roto:
    - `training_data/tests/conftest.py:11-12` mockea `typer` con `MagicMock`
    - ejecución local: `74 passed, 2 failed`, ambos por `pytest.raises(typer.BadParameter)` invalidado por ese mock

- **Riesgo directo para un LLM**
  - puede sobrevalorar carga por usar `total_volume()` de la CLI, que hoy son **reps**, no kg (`session.py:74-80`)
  - puede mezclar accesorios/finishers/prep con trabajo principal porque `role_in_session` no es confiable
  - puede leer mock metrics como si fueran métricas reales

# 6. Arquitectura mínima recomendada

| Capa | Paso | Por qué | Qué desbloquea | Depende de |
|---|---|---|---|---|
| capa 1: quick wins sobre lo existente | Unificar una sola ruta de parser operativa: mantener la robustez estructural de v2 pero rellenar pattern/role/load/volume antes de persistir | Hoy hay dos parsers con fortalezas incompatibles y el pipeline usa la rama equivocada | Ingestión usable para bloques, roles y carga externa por ejercicio | ninguna |
| capa 1: quick wins sobre lo existente | Poblar de verdad `block_summary` y `session_summary` desde `exercise_detail` en el pipeline/export | Las columnas ya existen; hoy están vacías | `external_load_total`, `density_session`, base de `pattern_balance` y `section_balance` | parser unificado |
| capa 1: quick wins sobre lo existente | Corregir path/bootstrap de `training_data/data/training.db` y dejar el repo runnable con datos mínimos | Hoy el flujo no está listo out-of-the-box | CLI/reporting verificables, menos falsa capacidad | ninguna |
| capa 1: quick wins sobre lo existente | Dejar de mostrar métricas mock como si fueran reales; o conectar `MetricsPage` al JSON exportado solo cuando haya datos | Hoy la UI induce a error | Exposición honesta de estado real al usuario/LLM | summaries poblados |
| capa 2: cambios de schema/modelo necesarios | Añadir taxonomía estable `pattern_primary` + `pattern_secondary` sin destruir `movement_pattern` legacy | El modelo objetivo necesita dos ejes; hoy hay uno plano y divergente | `pattern_balance`, exposures por patrón, mejor razonamiento del LLM | capa 1 parser unificado |
| capa 2: cambios de schema/modelo necesarios | Modelar bloque de sesión como entidad ejecutada con tipo estable (`prep/main/target/accessory/finisher`), orden y duración | Hoy el bloque existe en templates y hints, no en ejecución analítica confiable | `section_balance`, densidad por bloque, interpretación correcta de sesión | capa 1 summaries |
| capa 2: cambios de schema/modelo necesarios | Extender logging real para sets ejecutados + duración de sesión + sRPE de sesión | Sin esto no hay carga interna ni fatiga semanal | `internal_load`, readiness/fatiga, ajustes del próximo día | DB runnable |
| capa 2: cambios de schema/modelo necesarios | Añadir mapping de estímulo por ejercicio hacia regiones (`lower_anterior`, `upper_pull`, etc.) | El LLM hoy no puede cuantificar sesgo anatómico | `stimulus_vector`, hard sets por región, balance de estímulo | taxonomía estable |
| capa 3: capacidades de planificación reales para microciclo | Construir agregaciones semanales/materialized views o jobs: exposures, hard sets, internal load, monotony, strain | El modelo objetivo es semanal, no solo por ejercicio/sesión | Microciclo utilizable por UI/CLI/LLM | logging real + taxonomía + summaries |
| capa 3: capacidades de planificación reales para microciclo | Exponer esas agregaciones en un contrato único consumible por UI y por el LLM | Hoy la información está fragmentada y mockeada | Planificación asistida real y feedback del siguiente bloque | agregaciones semanales |

# 7. Próximos cambios concretos de mayor ROI

| cambio | impacto | esfuerzo | riesgo | por qué entra antes que otros |
|---|---|---|---|---|
| 1. Sustituir la ingesta productiva para que no use `post_parser.py` tal como está hoy | alto | medio | medio | Hoy el pipeline corre por una rama frágil y con bug; todo lo demás depende de arreglar esto |
| 2. Materializar bloques reales (`prep/main/accessory/finisher`) en la salida persistida | alto | medio | medio | Sin bloques confiables, densidad, balance de secciones y lectura del estímulo salen mal |
| 3. Calcular y persistir `external_load_total` y volúmenes por bloque/sesión usando columnas ya existentes | alto | bajo-medio | bajo | Reutiliza schema actual y desbloquea métricas inmediatas sin rediseño grande |
| 4. Hacer que `training_data log` capture sets ejecutados + duración + sRPE de sesión | alto | medio | medio | Sin datos ejecutados, la capa semanal es imposible |
| 5. Fijar una taxonomía única para `pattern_primary/pattern_secondary` y compatibilizar legacy `movement_pattern` | alto | medio | medio | Reduce ambigüedad entre capas y hace calculable `pattern_balance` |
| 6. Construir un mapping mínimo de estímulo por ejercicio/región | alto | medio | medio | Permite detectar sesgo anterior/posterior, push/pull, trunk/carry; clave para LLM |
| 7. Corregir bootstrap de `training_data/data/training.db` y dejar fixtures de datos reales mínimos | medio | bajo | bajo | Hoy varias capacidades ni siquiera son ejecutables en repo limpio |
| 8. Reemplazar métricas mock del frontend por datos exportados reales o esconderlas hasta tenerlos | medio | bajo | bajo | Evita inducir a error al usuario/LLM |
| 9. Añadir agregaciones semanales: exposures, hard sets, internal load | alto | medio-alto | medio | Es el primer punto donde aparece microciclo real |
| 10. Añadir monotony/strain/acute-vs-baseline encima de la capa semanal | alto | medio | medio | Va después porque depende de tener serie diaria consistente |

# 8. Riesgos de producto si seguimos como estamos

- **Sobrevalorar volumen**
  - la CLI de sesión usa `total_volume()` como reps totales, no kg
  - un LLM puede confundir cantidad de repeticiones con carga externa real

- **No distinguir bloques**
  - si accessory/finisher/prep no quedan materializados, el LLM puede leer toda la sesión como “trabajo principal”
  - eso distorsiona densidad, prioridad y fatiga

- **No detectar sesgo anatómico**
  - sin `stimulus_vector` o al menos mapping regional confiable, el sistema no detecta exceso de posterior chain, falta de upper pull, etc.

- **Estimar mal fatiga semanal**
  - sin duración real + sRPE + logging de sets, la carga interna semanal es una suposición
  - monotony/strain/acute-vs-baseline no son calculables hoy

- **Confundir parsering con planificación**
  - extraer “Swings 5 reps @ 40kg” no alcanza para decidir progresión semanal
  - faltan bloque, intención, densidad, distribución y fatiga

- **Falso sentido de madurez por la UI**
  - `MetricsPage` y `DashboardPage` sugieren un sistema de métricas listo, pero hoy son mocks/placeholders
  - eso puede inducir a decisiones de producto o prompts LLM basados en capacidades inexistentes

- **Falsa confianza por tests verdes parciales**
  - el parser v2 pasa tests, pero todavía entrega unidades semánticamente defectuosas en casos reales
  - training_data tiene tests superficiales y un harness frágil

## Key Learnings:
1. El repo ya tiene bloques, `movement_pattern`, `role_in_session` y volumen por ejercicio, pero no están integrados en una ruta única de datos.
2. La brecha grande no está en “agregar más campos”, sino en conectar parser, persistencia, logging ejecutado y agregación semanal.
3. Hoy el sistema está más cerca de templates + parsering + logging descriptivo parcial que de planificación asistida real.
