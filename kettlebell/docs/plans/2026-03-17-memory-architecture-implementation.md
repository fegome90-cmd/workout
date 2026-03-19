# Plan de Implementación: Arquitectura de Memoria Gobernada v2.1.1

**ID**: PLAN-2026-03-17-MEMORY-ARCH  
**Fecha**: 2026-03-17  
**Estado**: Draft  
**Autor**: Sistema de Asistencia de Entrenamiento  
**Referencia**: MEMORY_ARCHITECTURE_v2_1_1.md  

---

## 1. Resumen Ejecutivo

### Objetivo
Implementar la arquitectura de memoria gobernada v2.1.1 en el sistema Kettlebell, migrando desde el estado actual (sin persistencia de memoria operativa) a un sistema con 3 capas diferenciadas: Product Rules, User Profile categorizado, y Engram Operational Memory.

### Alcance
- **Incluye**: Schema de base de datos, pipeline de resolución de 6 etapas, sistema de archivado, y API de gestión de memorias.
- **Excluye**: Migración de datos históricos (no existen), integración con servicios externos, cambios en la lógica de generación de workouts (solo el motor de decisión).

### Restricciones
- SQLite como única base de datos (ya establecido).
- TypeScript/React en frontend (ya establecido).
- Python en backend futuro (no aplica para este plan).

---

## 2. Fases de Implementación

### FASE 1: Fundamentos (Semanas 1-3)
**Objetivo**: Establecer schema y operaciones CRUD básicas.

#### Tarea 1.1: Schema de Base de Datos
**Responsable**: Backend/Database  
**Duración**: 3 días  
**Dependencias**: Ninguna

**Acciones**:
1. Crear tabla `user_profile` con campos categorizados:
   - `hard_profile_constraints`: `equipment_available`, `medical_restrictions`
   - `soft_preferences`: `preferred_formats`, `training_schedule`
   - `defaults`: `default_weights`

2. Crear tabla `observations` (Engram):
   - Campos: `id`, `user_id`, `type`, `scope`, `risk_class`, `status`, `created_at`, `last_validated_at`, `confidence_score`, `evidence_count`, `source`, `topic_key`, `title`, `content`
   - **EXCEPCIÓN TEMPORAL**: No incluir `archived_at` (se agrega en Fase 3)
   - Índices: `idx_obs_user_type`, `idx_obs_status`, `idx_obs_topic`

3. Crear types TypeScript correspondientes.

**Criterios de Aceptación**:
- [ ] Script de migración SQLite ejecuta sin errores.
- [ ] Types TypeScript compilan sin errores.
- [ ] Tests de integración pasan (conexión, CRUD básico).

**Riesgo**: Cambio de schema durante desarrollo.  
**Mitigación**: Usar `IF NOT EXISTS` en SQLite, versionar migraciones.

---

#### Tarea 1.2: API de User Profile
**Responsable**: Backend/API  
**Duración**: 3 días  
**Dependencias**: Tarea 1.1

**Acciones**:
1. Implementar endpoints:
   - `GET /api/user-profile/:userId`
   - `PUT /api/user-profile/:userId`
   - Validación de categorías (hard constraints vs preferences vs defaults).

2. Implementar helpers de categorización:
   - `isHardConstraint(field)`
   - `isSoftPreference(field)`
   - `isDefault(field)`

**Criterios de Aceptación**:
- [ ] Endpoints responden con códigos HTTP correctos.
- [ ] Validación rechaza campos no permitidos.
- [ ] Tests unitarios cubren 80%+ de código.

---

#### Tarea 1.3: API Básica de Engram (sin lifecycle completo)
**Responsable**: Backend/API  
**Duración**: 4 días  
**Dependencias**: Tarea 1.1

**Acciones**:
1. Implementar operaciones CRUD para observations:
   - `POST /api/observations` (crear)
   - `GET /api/observations/:id` (leer)
   - `PUT /api/observations/:id` (actualizar)
   - `DELETE /api/observations/:id` (eliminar - hard delete temporal)

2. Validaciones de tipo:
   - `type` ∈ {`decision`, `heuristic`} (excluir `pain_tolerance` para Fase 1)
   - `scope` ∈ {`context_specific`, `session_local`} (excluir `universal`)
   - `status` ∈ {`raw`, `candidate`, `validated`} (excluir `deprecated`, `archived`)

3. Validar que `content` sea JSON válido.

**Criterios de Aceptación**:
- [ ] CRUD completo funcional.
- [ ] Validaciones rechazan tipos no permitidos en Fase 1.
- [ ] Tests de integración pasan.

**NOTA DE ARQUITECTURA**: Esta fase usa hard delete en lugar de archive-first como **EXCEPCIÓN TEMPORAL** documentada. Se corrige en Fase 3.

---

#### Tarea 1.4: Pipeline - Etapas 1-3 (sin scoring)
**Responsable**: Backend/Core  
**Duración**: 5 días  
**Dependencias**: Tarea 1.2, 1.3

**Acciones**:
1. Implementar `apply_system_contracts()`:
   - Validar invariantes (Block A = 4 ejercicios, etc.).
   - Retornar `ConstraintSpace` o error.

2. Implementar `apply_hard_profile_constraints()`:
   - Filtrar por `equipment_available`.
   - Filtrar por `medical_restrictions`.
   - **Importante**: Filtran ANTES de generar candidatos.

3. Implementar `load_db_state_with_fallback()`:
   - Cargar últimos pesos de DB.
   - Fallback a `user_profile.default_weights` si DB es null.

**Criterios de Aceptación**:
- [ ] Pipeline etapas 1-3 ejecuta sin errores.
- [ ] Hard constraints filtran ejercicios inválidos.
- [ ] Defaults aplican cuando DB no tiene datos.
- [ ] Tests unitarios cubren cada etapa.

---

#### Tarea 1.5: Integración Frontend - User Profile UI
**Responsable**: Frontend  
**Duración**: 4 días  
**Dependencias**: Tarea 1.2

**Acciones**:
1. Crear formulario de configuración de usuario:
   - Sección "Equipment" (hard constraints).
   - Sección "Restrictions" (hard constraints).
   - Sección "Preferences" (soft preferences).
   - Sección "Defaults" (defaults).

2. Visualizar categorías diferenciadas (UI indica qué es constraint vs preference).

**Criterios de Aceptación**:
- [ ] Usuario puede guardar perfil completo.
- [ ] Validación en frontend antes de enviar.
- [ ] Tests E2E pasan (crear/editar perfil).

---

### FASE 2: Scoring y Tipos Completos (Semanas 4-6)
**Objetivo**: Completar pipeline con scoring y agregar tipo `pain_tolerance`.

#### Tarea 2.1: Tipo pain_tolerance con metric_subtype
**Responsable**: Backend/API  
**Duración**: 3 días  
**Dependencias**: Fase 1 completada

**Acciones**:
1. Extender validaciones para aceptar `type = pain_tolerance`.
2. Validar que `content.metric_subtype` exista y sea válido:
   - Valores permitidos: `volume`, `intensity`, `frequency`, `recovery_time`, `rpe_ceiling`, `session_duration`.
3. Actualizar schema TypeScript.

**Criterios de Aceptación**:
- [ ] API acepta y valida `pain_tolerance`.
- [ ] `metric_subtype` obligatorio en content JSON.
- [ ] Tests validan rechazo si falta `metric_subtype`.

---

#### Tarea 2.2: Pipeline - Etapas 4-6 (Scoring Completo)
**Responsable**: Backend/Core  
**Duración**: 5 días  
**Dependencias**: Tarea 2.1

**Acciones**:
1. Implementar `load_memory_context()`:
   - Filtrar: `status = validated`, `confidence_score > 0.6`.
   - Excluir memorias archivadas (todas en Fase 2, ya que no hay archivado aún).

2. Implementar `score_candidates()`:
   - Placeholders calibrables:
     - `w_db = 0.30` (DB alignment)
     - `w_memory = 0.40` (Memory support)
     - `w_profile = 0.30` (Profile match)
   - Clamp de scores a [0.0, 1.0].

3. Implementar `pick_plan()`:
   - Seleccionar candidato con mayor score.
   - Tie-breaker: elegir más conservador.
   - Registrar decisión en Engram.

**Criterios de Aceptación**:
- [ ] Pipeline 6 etapas ejecuta end-to-end.
- [ ] Scoring produce valores en rango [0.0, 1.0].
- [ ] Tie-breaker funciona correctamente.
- [ ] Decisiones se registran en observations.

---

#### Tarea 2.3: Sistema de Estados Extendido
**Responsable**: Backend/Core  
**Duración**: 3 días  
**Dependencias**: Tarea 2.1

**Acciones**:
1. Agregar estado `deprecated`.
2. Implementar transiciones:
   - `raw` → `candidate`
   - `candidate` → `validated` | `deprecated`
   - `validated` → `deprecated`
3. Implementar validación de transiciones (no permitir saltos inválidos).

**Criterios de Aceptación**:
- [ ] Transiciones válidas funcionan.
- [ ] Transiciones inválidas son rechazadas.
- [ ] Tests cubren todas las transiciones de estado.

---

#### Tarea 2.4: TTL por Tipo
**Responsable**: Backend/Core  
**Duración**: 2 días  
**Dependencias**: Tarea 2.3

**Acciones**:
1. Implementar mapa de TTL:
   - `decision`: 90 días
   - `heuristic`: 180 días
   - `pain_tolerance`: 365 días (con variación por `metric_subtype`)
2. Implementar query para detectar memorias expiradas.
3. Implementar job diario (cron) para revisar expiraciones.

**Criterios de Aceptación**:
- [ ] Query de expiración funciona correctamente.
- [ ] Job identifica memorias expiradas.
- [ ] Tests con fechas simuladas pasan.

---

#### Tarea 2.5: UI de Gestión de Memorias
**Responsable**: Frontend  
**Duración**: 4 días  
**Dependencias**: Tarea 2.1, 2.3

**Acciones**:
1. Crear vista "Memory Manager":
   - Lista de memorias con filtros (tipo, status, confianza).
   - Acciones: validar, deprecar, ver detalle.
2. Indicadores visuales de confianza (score) y estado.
3. Formulario para crear heurísticas manualmente.

**Criterios de Aceptación**:
- [ ] Usuario puede ver y gestionar memorias.
- [ ] Filtros funcionan correctamente.
- [ ] Tests E2E pasan.

---

### FASE 3: Archive-First Completo (Semanas 7-8)
**Objetivo**: Implementar ciclo de vida completo con archivado.

#### Tarea 3.1: Schema Archive-First
**Responsable**: Backend/Database  
**Duración**: 2 días  
**Dependencias**: Fase 2 completada

**Acciones**:
1. Agregar campo `archived_at` a tabla `observations`.
2. Crear tabla `observations_archived` (copia de estructura).
3. Actualizar types TypeScript.

**Criterios de Aceptación**:
- [ ] Migración ejecuta sin errores.
- [ ] Types actualizados compilan.

---

#### Tarea 3.2: Implementar Estados Archivado
**Responsable**: Backend/Core  
**Duración**: 3 días  
**Dependencias**: Tarea 3.1

**Acciones**:
1. Agregar estado `archived`.
2. Implementar función `archive_memory()`:
   - Copiar a `observations_archived`.
   - Actualizar `archived_at` y `status` en tabla principal.
3. Actualizar transiciones:
   - Todos los estados pueden transitar a `archived`.

**Criterios de Aceptación**:
- [ ] Archivado funciona para todas las transiciones.
- [ ] Datos se copian correctamente a tabla archived.
- [ ] Tests de integración pasan.

---

#### Tarea 3.3: Proceso de Expiración Archive-First
**Responsable**: Backend/Core  
**Duración**: 3 días  
**Dependencias**: Tarea 3.2

**Acciones**:
1. Implementar `process_expiration()` siguiendo el algoritmo archive-first:
   - Paso 1: Archivar memorias expiradas (si no están archivadas).
   - Paso 2: Garbage collect de `archived` después de 90 días adicionales.
2. Actualizar job diario para usar nuevo algoritmo.
3. **FIN EXCEPCIÓN TEMPORAL**: Ya no hay purge directo.

**Criterios de Aceptación**:
- [ ] Memorias expiradas se archivan, no se purgan directo.
- [ ] Garbage collection funciona después de 90 días en archived.
- [ ] Tests con fechas simuladas pasan.

---

#### Tarea 3.4: Scope Universal y Risk Class
**Responsable**: Backend/API  
**Duración**: 2 días  
**Dependencias**: Tarea 3.1

**Acciones**:
1. Extender `scope` para incluir `universal` (además de `context_specific`, `session_local`).
2. Implementar validación de `risk_class`:
   - Valores: `low`, `medium`, `high`, `critical`.
3. Actualizar lógica de scoring para considerar `risk_class` (opcional).

**Criterios de Aceptación**:
- [ ] API acepta `scope = universal`.
- [ ] `risk_class` se valida correctamente.
- [ ] Tests actualizados pasan.

---

#### Tarea 3.5: Gobernanza de Heurísticas
**Responsable**: Backend/Core + Frontend  
**Duración**: 2 días  
**Dependencias**: Tarea 3.4

**Acciones**:
1. Implementar detector de heurísticas migrables:
   - `evidence_count >= 25`
   - `confidence_score >= 0.95`
   - Sin excepciones por 90 días
2. Agregar indicador en UI: "Heurística candidata a migrar".
3. Documentar proceso de migración (PR, deprecar, archivar).

**Criterios de Aceptación**:
- [ ] Detector identifica heurísticas candidatas.
- [ ] UI muestra indicador correctamente.
- [ ] Documentación de proceso existe.

---

## 3. Criterios de Calidad Transversales

### Cobertura de Tests
- **Unitarios**: 80%+ por módulo.
- **Integración**: Todos los endpoints y operaciones de DB.
- **E2E**: Flujos críticos (crear perfil, generar sesión, gestionar memorias).

### Documentación
- **API**: OpenAPI/Swagger actualizado.
- **Arquitectura**: Diagramas de flujo del pipeline.
- **Runbooks**: Operación del sistema (backup, restore, troubleshooting).

### Observabilidad
- **Logs**: Todas las decisiones del pipeline logueadas.
- **Métricas**: Tiempo de scoring, tasa de expiración, confianza promedio.
- **Alertas**: Errores en job de expiración, baja cobertura de tests.

---

## 4. Riesgos y Mitigaciones

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|-------------|---------|-----------|
| Cambio de schema durante desarrollo | Media | Alto | Migraciones versionadas, `IF NOT EXISTS` |
| Performance de scoring con muchas memorias | Media | Medio | Índices en DB, paginación, caché de heurísticas |
| Confusión usuario: hard vs soft constraints | Media | Medio | UI clara con indicadores visuales, tooltips explicativos |
| Data loss en archivado | Baja | Crítico | Backup antes de Fase 3, tests de integridad |
| Complejidad de TTL por subtipo | Media | Medio | Documentación clara, tests exhaustivos |

---

## 5. Dependencias Externas

| Dependencia | Proveedor | Estado | Acción Requerida |
|------------|-----------|--------|------------------|
| SQLite | Built-in | ✅ Listo | Ninguna |
| TypeScript | NPM | ✅ Listo | Ninguna |
| Cron/Scheduler | OS/Node | ⚠️ Pendiente | Definir si usar node-cron o sistema OS |

---

## 6. Checklist de Go/No-Go por Fase

### Fase 1 Go/No-Go
- [ ] Schema de DB desplegado en ambiente de prueba.
- [ ] API User Profile con tests pasando.
- [ ] Pipeline etapas 1-3 ejecutando sin errores.
- [ ] UI de perfil funcional.

### Fase 2 Go/No-Go
- [ ] Pipeline 6 etapas completo ejecutando.
- [ ] Scoring produce resultados razonables (validación humana).
- [ ] UI de gestión de memorias funcional.
- [ ] TTL por tipo operativo.

### Fase 3 Go/No-Go
- [ ] Archive-first implementado y testeado.
- [ ] Garbage collection funcionando.
- [ ] Gobernanza de heurísticas operativa.
- [ ] Documentación completa.

---

## 7. Métricas de Éxito

| Métrica | Línea Base | Target Fase 1 | Target Fase 2 | Target Fase 3 |
|---------|-----------|---------------|---------------|---------------|
| Latencia scoring | N/A | N/A | <100ms | <100ms |
| Cobertura tests | 0% | 60% | 75% | 85% |
| Memorias activas | 0 | 10+ | 50+ | 100+ |
| Decisiones registradas | 0 | 5+ | 20+ | 50+ |
| Errores de pipeline | N/A | <5% | <2% | <1% |

---

## 8. Post-Implementación

### Fase 4: Optimización (Futuro, no en este plan)
- Revisión de pesos del scoring (calibración empírica).
- Machine learning para scoring (reemplazar heurísticas fijas).
- Compresión de tabla archived.
- Sharding por usuario si escala.

---

*Fin del Plan de Implementación*
