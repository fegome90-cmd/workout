# MEMORY_ARCHITECTURE_v2_1.md

## Arquitectura de Memoria Gobernada - Versión 2.1

**Versión**: 2.1  
**Fecha**: 2026-03-17  
**Estado**: Draft Validado  
**Autor**: Sistema de Asistencia de Entrenamiento  
**Cambio principal**: Pipeline de resolución por capas, TTL archive-first, schema endurecido

---

## 1. Principios Rectores (Fail-Closed)

1. **Una sola fuente de verdad por tipo de dato** (SSOT)
2. **Engram = solo memoria operativa del agente** (no reglas de producto, no config, no preferencias)
3. **Lifecycle state ≠ confidence** (evolucionan independientemente)
4. **TTL por tipo con archive-first** (nunca purge directo sin archivo previo)
5. **Pipeline de resolución explícito**: 6 etapas determinísticas, no precedencia lineal

---

## 2. Las 3 Capas de Memoria

### 2.1 Capa 1: Product Rules / System Contracts

**Definición**: Invariantes del sistema que nunca cambian. Reglas de negocio fundamentales codificadas en software.

**Ubicación**: Código fuente, configuración del producto, schema de DB.

**Nunca van en Engram**:
- Gramática de sesiones (Block A = 4 movimientos)
- Estructura de datos (schema de DB)
- Validaciones inmutables
- Algoritmos core de generación

**Ejemplos**:
```
✓ "Block A debe tener exactamente 4 ejercicios" → Código de validación
✓ "No duplicar ejercicios entre bloques" → Lógica de generación
✓ "DayType enum válidos: practice, strength..." → Schema/Types
```

**¿Por qué no en Engram?**: Son inmutables, no aprendizajes. Si cambian, es cambio de producto.

---

### 2.2 Capa 2: User Profile / Persistent Constraints

**Definición**: Preferencias, restricciones y configuraciones persistentes del usuario. Datos que el usuario declara explícitamente.

**Ubicación**: Tabla `user_profile` en DB.

**Nunca van en Engram**:
- Equipamiento disponible
- Restricciones médicas permanentes
- Preferencias de formato
- Pesos default del usuario
- Horarios de entrenamiento preferidos

**Schema SQL (SQLite válido)**:
```sql
-- Pseudocódigo: Schema user_profile para SQLite
CREATE TABLE user_profile (
    user_id TEXT PRIMARY KEY,
    athlete_id TEXT UNIQUE,           -- ID externo opcional
    equipment_available TEXT,         -- JSON como TEXT
    medical_restrictions TEXT,        -- JSON como TEXT
    preferred_formats TEXT,           -- JSON como TEXT
    default_weights TEXT,             -- JSON como TEXT
    training_schedule TEXT,           -- JSON como TEXT
    created_at TEXT,                  -- ISO8601
    updated_at TEXT                   -- ISO8601
);
```

**Ejemplos**:
```
✓ "No tengo barra en casa" → user_profile.equipment_available
✓ "Prefiero formato vault siempre" → user_profile.preferred_formats
✓ "Mi hombro derecho tiene limitación" → user_profile.medical_restrictions
```

**¿Por qué no en Engram?**: Son configuraciones explícitas, no heurísticas aprendidas.

---

### 2.3 Capa 3: Engram Operational Memory

**Definición**: Memoria operativa del agente. Decisiones, heurísticas descubiertas, umbrales observados.

**Ubicación**: Engram (SQLite + FTS5).

**Solo estos 3 tipos**:
1. **decision** - Decisiones significativas con contexto
2. **heuristic** - Patrones observados que funcionan
3. **pain_tolerance** - Umbrales de carga/recuperación (con subtipos)

---

## 3. Schema Común Endurecido (Engram)

### 3.1 Campos Uniformes (Todos los tipos)

```yaml
observation:
  # Identificación
  id: TEXT PRIMARY KEY              -- UUID v4
  user_id: TEXT NOT NULL            -- FK a user_profile
  type: TEXT NOT NULL               -- decision | heuristic | pain_tolerance
  
  # Alcance y riesgo (NUEVO v2.1)
  scope: TEXT NOT NULL              -- universal | context_specific | session_local
  risk_class: TEXT NOT NULL         -- low | medium | high | critical
  
  # Estado del lifecycle (archive-first v2.1)
  status: TEXT NOT NULL             -- raw | candidate | validated | deprecated | archived
  created_at: TEXT NOT NULL         -- ISO8601
  last_validated_at: TEXT           -- ISO8601, NULL si status=raw
  archived_at: TEXT                 -- ISO8601, NULL hasta archivar
  
  # Confianza y evidencia
  confidence_score: REAL NOT NULL   -- 0.0 - 1.0, CHECK constraint
  evidence_count: INTEGER NOT NULL  -- >= 0, CHECK constraint
  
  # Contexto
  source: TEXT NOT NULL             -- Origen de la memoria
  topic_key: TEXT                   -- Clave de agrupación
  related_session_ids: TEXT         -- JSON array de session IDs
  
  # Contenido
  title: TEXT NOT NULL
  content: TEXT NOT NULL            -- JSON específico por tipo
```

### 3.2 Schema SQL Validado (SQLite real)

```sql
-- SQLITE VÁLIDO: Crear tabla observations
CREATE TABLE observations (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('decision', 'heuristic', 'pain_tolerance')),
    scope TEXT NOT NULL CHECK (scope IN ('universal', 'context_specific', 'session_local')),
    risk_class TEXT NOT NULL CHECK (risk_class IN ('low', 'medium', 'high', 'critical')),
    status TEXT NOT NULL CHECK (status IN ('raw', 'candidate', 'validated', 'deprecated', 'archived')),
    created_at TEXT NOT NULL,
    last_validated_at TEXT,
    archived_at TEXT,
    confidence_score REAL NOT NULL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    evidence_count INTEGER NOT NULL CHECK (evidence_count >= 0),
    source TEXT NOT NULL,
    topic_key TEXT,
    related_session_ids TEXT,  -- JSON array
    title TEXT NOT NULL,
    content TEXT NOT NULL,     -- JSON
    
    FOREIGN KEY (user_id) REFERENCES user_profile(user_id)
);

-- Índices recomendados
CREATE INDEX idx_obs_user_type ON observations(user_id, type);
CREATE INDEX idx_obs_status ON observations(status);
CREATE INDEX idx_obs_topic ON observations(topic_key);
CREATE INDEX idx_obs_archived ON observations(archived_at) WHERE archived_at IS NOT NULL;
```

### 3.3 Estados del Lifecycle (v2.1 - Archive-First)

| Estado | Definición | Transiciones permitidas |
|--------|-----------|------------------------|
| **raw** | Observación recién registrada | → candidate / → archived |
| **candidate** | Patrón candidato, buscando validación | → validated / → deprecated / → archived |
| **validated** | Regla operativa establecida | → deprecated / → archived |
| **deprecated** | Ya no aplica, pero preservada | → archived |
| **archived** | Copia de seguridad, no activa | → purged (solo garbage collection) |

**Principio archive-first**: Ningún estado transita a purged sin pasar por archived primero.

---

## 4. Tipos Operativos con Subtipos

### 4.1 Type: decision

**Propósito**: Registrar decisiones del agente con contexto completo.

**Campos específicos en content (JSON)**:
```json
{
  "context": "Situación que llevó a la decisión",
  "options_considered": ["opción_a", "opción_b"],
  "decision_made": "opción_elegida",
  "justification": "Por qué se eligió",
  "outcome": "Resultado observado",
  "outcome_recorded_at": "2026-03-17T10:00:00Z"
}
```

**Ejemplo**:
```yaml
id: "dec-001"
user_id: "user-123"
type: decision
scope: context_specific
risk_class: medium
status: validated
confidence_score: 0.85
evidence_count: 1
source: "generate_session"
topic_key: "turno-noche-fatiga"
title: "Decisión: practice-core sobre strength-legs"
content:
  context: "Usuario reporta turno de noche y recuperación regular"
  options_considered: ["strength-legs", "practice-core", "active-recovery"]
  decision_made: "practice-core"
  justification: "Turno de noche preserva mejor CNS con practice"
  outcome: "Usuario completó sesión reportando RPE 6"
  outcome_recorded_at: "2026-03-15T18:30:00Z"
```

---

### 4.2 Type: heuristic

**Propósito**: Patrones observados que funcionan como guía.

**Campos específicos en content (JSON)**:
```json
{
  "pattern_observed": "Qué se notó",
  "proposed_rule": "Qué hacer cuando aplica",
  "exceptions_noted": ["Cuándo NO aplica"],
  "activation_conditions": ["Condiciones para usar"],
  "success_rate": 0.85
}
```

---

### 4.3 Type: pain_tolerance (Refactorizado v2.1)

**Propósito**: Umbrales de carga, fatiga o recuperación.

**NUEVO: metric_subtype obligatorio**:

```json
{
  "metric_subtype": "volume | intensity | frequency | recovery_time | rpe_ceiling | session_duration",
  "threshold_value": "Valor o rango",
  "threshold_unit": "reps | kg | minutes | rpe_scale",
  "context": "Bajo qué condiciones aplica",
  "warning_signs": ["Señales de acercarse al límite"],
  "recovery_pattern": "Qué ayuda a recuperar",
  "measurement_method": "Cómo se determinó el umbral"
}
```

**Reglas de consulta por metric_subtype**:

| metric_subtype | TTL base | Regla de retención |
|---------------|----------|-------------------|
| volume | 365 días | Evidencia >= 3 para renovar |
| intensity | 365 días | Evidencia >= 3 para renovar |
| frequency | 180 días | Más volátil, revisar cada 6 meses |
| recovery_time | 365 días | Evidencia >= 2 para renovar |
| rpe_ceiling | 180 días | Contexto específico |
| session_duration | 90 días | Más volátil, ligado a temporada |

**Ejemplo**:
```yaml
id: "pt-001"
user_id: "user-123"
type: pain_tolerance
metric_subtype: "volume"  -- NUEVO v2.1
scope: context_specific
risk_class: high
status: validated
confidence_score: 0.70
evidence_count: 3
source: "observation post-sesiones"
topic_key: "volumen-maximo-post-turno"
title: "Umbral de volumen post-turno de noche"
content:
  metric_subtype: "volume"
  threshold_value: "80-100"
  threshold_unit: "reps"
  context: "Después de turno de noche de 12h"
  warning_signs: ["RPE >7", "Técnica se degrada"]
  recovery_pattern: "Día siguiente: active recovery"
  measurement_method: "Observación de 3 sesiones con fallo técnico >100 reps"
```

---

## 5. Política de Retención Archive-First (v2.1)

### 5.1 TTL por Tipo y Estado

| Tipo | Estado | TTL | Acción al expirar |
|------|--------|-----|-------------------|
| **decision** | raw | 7 días | → archived (si calidad baja) / purged |
| **decision** | candidate | 30 días | → archived (si no valida) |
| **decision** | validated | 90 días | → archived antes de purge |
| **heuristic** | candidate | 60 días | → archived (si no valida) |
| **heuristic** | validated | 180 días | → archived antes de renovar/purge |
| **pain_tolerance** | validated | 365 días | → archived antes de renovar |
| **deprecated** | cualquier | 90 días | → archived → purged |

### 5.2 Proceso de Expiración (Pseudocódigo)

```python
# PSEUDOCÓDIGO: Proceso de expiración archive-first
# NO ES CÓDIGO EJECUTABLE - Estructura lógica

function process_expiration():
    for each memory in get_memories_past_ttl():
        
        # PASO 1: Siempre archivar primero (archive-first)
        if memory.archived_at is NULL:
            archive_memory(memory)  # Copia a tabla archived_observations
            memory.archived_at = now()
            memory.status = "archived"
            save(memory)
            continue  # No purge en la misma iteración
        
        # PASO 2: Garbage collection de archived (solo si >90 días archivado)
        if memory.status == "archived":
            archive_age = now() - memory.archived_at
            if archive_age > 90_days:
                purge_memory(memory)  # Hard delete
```

### 5.3 SQLite para Expiración

```sql
-- SQLITE VÁLIDO: Query para encontrar memorias expiradas
-- Nota: Usar application logic para TTL específico por tipo

SELECT 
    id,
    type,
    status,
    created_at,
    last_validated_at,
    archived_at,
    julianday('now') - julianday(COALESCE(last_validated_at, created_at)) as days_since_validation
FROM observations
WHERE archived_at IS NULL
  AND status IN ('raw', 'candidate', 'validated', 'deprecated')
ORDER BY days_since_validation DESC;
```

---

## 6. Pipeline de Resolución por Capas (v2.1)

### 6.1 ¿Por qué ya no usamos precedencia lineal?

La matriz de precedencia lineal (user_input > system_contracts > DB > Engram) tenía estos problemas:

1. **Resolución binaria**: Cada conflicto se resolvía eligiendo una fuente, ignorando que múltiples fuentes pueden contribuir valor.
2. **No escala**: Con 5+ fuentes, la cadena de prioridad se vuelve arbitraria y difícil de justificar.
3. **Ignorancia de contexto**: No considera que una heurística de alta confianza puede override un DB fact de baja calidad.
4. **No permite scoring**: No hay mecanismo para ponderar múltiples inputs.

**La solución**: Un pipeline de 6 etapas donde cada capa produce candidatos que se scoringan antes de la decisión final.

### 6.2 Las 6 Etapas del Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│           PIPELINE DE RESOLUCIÓN POR CAPAS v2.1                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. APPLY_SYSTEM_CONTRACTS                                      │
│     └─ Input: User request + System contracts                   │
│     └─ Output: Hard constraints (non-negotiable)                │
│     └─ Si falla: RECHAZAR (fail-closed)                         │
│                                                                 │
│  2. APPLY_USER_PROFILE_CONSTRAINTS                              │
│     └─ Input: Hard constraints + User profile                   │
│     └─ Output: Constraint space reducido                        │
│     └─ Si equipo no disponible: Filtrar opciones                │
│                                                                 │
│  3. LOAD_DB_STATE                                               │
│     └─ Input: Constraint space + DB facts                       │
│     └─ Output: Estado actual + historial contextual             │
│     └─ Ej: Últimos pesos usados, volumen reciente               │
│                                                                 │
│  4. LOAD_MEMORY_CONTEXT                                         │
│     └─ Input: Estado + Engram (heurísticas válidas)             │
│     └─ Output: Contexto operativo + candidatos ponderados       │
│     └─ Solo: status=validated, confidence>0.6                   │
│                                                                 │
│  5. SCORE_CANDIDATES                                            │
│     └─ Input: Múltiples opciones + contexto completo            │
│     └─ Output: Scores por opción (0.0 - 1.0)                    │
│     └─ Considera: DB facts + heurísticas + perfil               │
│                                                                 │
│  6. PICK_PLAN                                                   │
│     └─ Input: Opciones scoreadas                                │
│     └─ Output: Plan seleccionado + justificación                │
│     └─ Si empate: Elegir más conservador (fail-closed)          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 6.3 Pseudocódigo del Pipeline

```python
# PSEUDOCÓDIGO: Pipeline de resolución por capas v2.1
# NO ES CÓDIGO EJECUTABLE - Estructura lógica del algoritmo

function resolve_session_plan(user_request, user_id):
    
    # ─────────────────────────────────────────────────────────────
    # ETAPA 1: Aplicar contratos del sistema (hard constraints)
    # ─────────────────────────────────────────────────────────────
    hard_constraints = apply_system_contracts(user_request)
    # Ej: Block A siempre 4 ejercicios, no negociable
    
    if hard_constraints.violated:
        return REJECT("Request violates system contracts")
    
    # ─────────────────────────────────────────────────────────────
    # ETAPA 2: Aplicar constraints del perfil de usuario
    # ─────────────────────────────────────────────────────────────
    user_profile = load_user_profile(user_id)
    available_equipment = user_profile.equipment_available
    
    constraint_space = filter_by_equipment(
        hard_constraints, 
        available_equipment
    )
    # Ej: Si no tiene barra, eliminar opciones con barra
    
    # ─────────────────────────────────────────────────────────────
    # ETAPA 3: Cargar estado desde DB
    # ─────────────────────────────────────────────────────────────
    db_state = load_db_state(user_id)
    # Ej: Últimos pesos, volumen últimos 7 días, último énfasis
    
    # ─────────────────────────────────────────────────────────────
    # ETAPA 4: Cargar contexto de memoria operativa
    # ─────────────────────────────────────────────────────────────
    memory_context = load_memory_context(
        user_id=user_id,
        filters={
            "status": "validated",
            "confidence_score_min": 0.6,
            "archived_at": None  # No cargar archivadas
        }
    )
    # Ej: Heurísticas de éxito post-turno, umbrales de volumen
    
    # ─────────────────────────────────────────────────────────────
    # ETAPA 5: Scorear candidatos
    # ─────────────────────────────────────────────────────────────
    candidates = generate_candidates(constraint_space)
    
    scored_candidates = []
    for candidate in candidates:
        score = 0.0
        factors = []
        
        # Factor DB: Qué tan alineado con historial reciente
        db_score = score_by_db_alignment(candidate, db_state)
        score += db_score * 0.30
        factors.append(f"db_alignment: {db_score}")
        
        # Factor Memory: Qué tan apoyado por heurísticas
        memory_score = score_by_memory_support(candidate, memory_context)
        score += memory_score * 0.40
        factors.append(f"memory_support: {memory_score}")
        
        # Factor Profile: Qué tan alineado con preferencias
        profile_score = score_by_profile_match(candidate, user_profile)
        score += profile_score * 0.30
        factors.append(f"profile_match: {profile_score}")
        
        scored_candidates.append({
            "candidate": candidate,
            "score": score,
            "factors": factors
        })
    
    # Ordenar por score descendente
    scored_candidates.sort(key=lambda x: x["score"], reverse=True)
    
    # ─────────────────────────────────────────────────────────────
    # ETAPA 6: Seleccionar plan final
    # ─────────────────────────────────────────────────────────────
    if len(scored_candidates) == 0:
        return REJECT("No candidates generated within constraints")
    
    # Si hay empate en top scores, elegir más conservador
    top_score = scored_candidates[0]["score"]
    top_candidates = [
        c for c in scored_candidates 
        if abs(c["score"] - top_score) < 0.05
    ]
    
    if len(top_candidates) > 1:
        # Tie-breaker: Elegir menos intensidad (fail-closed)
        selected = pick_most_conservative(top_candidates)
        tie_breaker_note = "Tie broken by conservatism rule"
    else:
        selected = top_candidates[0]
        tie_breaker_note = None
    
    # ─────────────────────────────────────────────────────────────
    # REGISTRAR DECISIÓN EN ENGRAM (para aprendizaje futuro)
    # ─────────────────────────────────────────────────────────────
    record_decision(
        user_id=user_id,
        context=user_request.context,
        options_considered=[c["candidate"].id for c in scored_candidates[:3]],
        decision_made=selected["candidate"].id,
        justification={
            "score": selected["score"],
            "factors": selected["factors"],
            "tie_breaker": tie_breaker_note
        }
    )
    
    return selected["candidate"]
```

---

## 7. Tabla de Reclasificación de Seeds v2.1

Revisión de seeds específicas solicitadas:

| Seed | Clasificación v2 | **Reclasificación v2.1** | Justificación |
|------|-----------------|-------------------------|---------------|
| "Preferencia por formatos estructurados" | heuristic | **User Profile** | Es preferencia explícita declara por usuario, no patrón inferido |
| "Skill-hub en cambios de fase" | heuristic | **heuristic** (CONFIRMADO) | Patrón operativo del agente, válido |
| "Tiempo máximo de sesión" | pain_tolerance | **pain_tolerance** (CONFIRMADO) | Umbral observado, pero agregar: metric_subtype="session_duration" |

### 7.1 Seeds Actualizadas v2.1

| # | Seed | Tipo v2.1 | Configuración |
|---|------|-----------|---------------|
| 1 | "Gramática Block A" | Product Rule | Código fuente |
| 2 | "Progresión conservadora post-turno" | heuristic | scope=context_specific |
| 3 | "Límite de volumen en Practice" | pain_tolerance | metric_subtype=volume |
| 4 | "No barra en home gym" | User Profile | equipment_available |
| 5 | "No duplicar ejercicios" | Product Rule | Código fuente |
| 6 | "Validación estructura antes de output" | Product Rule | Código fuente |
| 7 | **"Preferencia por formatos estructurados"** | **User Profile** | **preferred_formats (CAMBIO v2.1)** |
| 8 | "Diseño: DB vs Engram vs Vault" | decision | scope=universal |
| 9 | "Pesos default según contexto" | User Profile | default_weights |
| 10 | "CLI: --vault activa formato completo" | Product Rule | Código fuente |
| 11 | "No workouts completos en Engram" | Product Rule | Documentación |
| 12 | "Seguridad en títulos" | Product Rule | Código fuente |
| 13 | "Tiempo máximo de sesión" | pain_tolerance | **metric_subtype=session_duration** |
| 14 | "Skill-hub en cambios de fase" | heuristic | **CONFIRMADO v2.1** |
| 15 | "Selección de énfasis según disponibilidad" | Product Rule | Código fuente |

---

## 8. Guardrails v2.1

### 8.1 Guardrail 1: Validación Pre-escritura

```python
# PSEUDOCÓDIGO: Validación antes de escribir a Engram

function validate_memory_before_save(memory):
    # Rechazar product rules
    if memory.type in ["constraint", "programming_rule", "system_rule"]:
        raise ValueError("Tipo no va en Engram. Usar código fuente.")
    
    # Validar tipo permitido
    if memory.type not in ["decision", "heuristic", "pain_tolerance"]:
        raise ValueError("Tipo debe ser: decision, heuristic, pain_tolerance")
    
    # Validar campos requeridos v2.1
    required = ["id", "user_id", "type", "scope", "risk_class", 
                "status", "created_at", "confidence_score", 
                "evidence_count", "source", "title", "content"]
    for field in required:
        if memory[field] is None:
            raise ValueError(f"Campo requerido faltante: {field}")
    
    # Validar pain_tolerance tenga metric_subtype
    if memory.type == "pain_tolerance":
        content = parse_json(memory.content)
        if "metric_subtype" not in content:
            raise ValueError("pain_tolerance requiere metric_subtype")
    
    return True
```

### 8.2 Guardrail 2: Fail-Closed por Default

```python
# PSEUDOCÓDIGO: Aplicar principio fail-closed

function apply_fail_closed(constraint_space, candidates):
    # Si no hay candidatos, NO generar default genérico
    if len(candidates) == 0:
        return ERROR("No valid candidates within constraints")
    
    # Si hay empate, elegir menos riesgoso
    if tie_detected(top_candidates):
        return most_conservative(top_candidates)
    
    # Si confianza < 0.5, requerir confirmación
    if top_candidate.score < 0.5:
        return NEEDS_CONFIRMATION(top_candidate)
```

### 8.3 Guardrail 3: Una sola fuente de verdad

| Tipo de dato | Fuente de verdad | Nunca en |
|--------------|-----------------|---------|
| Reglas de negocio | Código fuente + tests | Engram, DB user |
| Preferencias usuario | user_profile table | Engram |
| Historial workouts | workouts table | Engram |
| Decisiones tomadas | Engram (type=decision) | user_profile |
| Umbrales observados | Engram (type=pain_tolerance) | user_profile |
| Heurísticas aprendidas | Engram (type=heuristic) | Código fuente |

---

## 9. Piloto Reducido Recomendado para Implementación

### 9.1 Alcance del Piloto MVP

**Fase 1 (2-3 semanas)**:
- [ ] Implementar schema SQL completo (observations + user_profile)
- [ ] Solo tipos: `heuristic` y `decision`
- [ ] Solo scopes: `context_specific` y `session_local`
- [ ] Solo statuses: `raw`, `candidate`, `validated` (sin archive aún)
- [ ] Pipeline etapas 1-3 (sin scoring ni memory context)
- [ ] TTL simple: 30 días para todo

**Fase 2 (2-3 semanas)**:
- [ ] Agregar tipo `pain_tolerance` con `metric_subtype`
- [ ] Implementar scoring básico (etapas 5-6)
- [ ] Agregar status `deprecated`
- [ ] TTL por tipo: 90/180 días

**Fase 3 (2 semanas)**:
- [ ] Implementar archive-first completo
- [ ] Agregar scope `universal`
- [ ] Agregar `risk_class`
- [ ] Garbage collection de `archived`

### 9.2 Queries Piloto Válidas (SQLite)

```sql
-- Query 1: Heurísticas activas para un usuario
SELECT * FROM observations 
WHERE user_id = ?
  AND type = 'heuristic'
  AND status = 'validated'
  AND archived_at IS NULL
ORDER BY confidence_score DESC;

-- Query 2: Memorias candidatas que necesitan validación
SELECT * FROM observations 
WHERE status = 'candidate'
  AND archived_at IS NULL
  AND julianday('now') - julianday(created_at) > 30;

-- Query 3: Decisions recientes para auditoría
SELECT * FROM observations 
WHERE type = 'decision'
  AND created_at > datetime('now', '-30 days')
ORDER BY created_at DESC;
```

---

## 10. Tabla de Cambios v2 → v2.1

| Componente | v2 | **v2.1** | Motivación |
|-----------|-----|---------|-----------|
| **Precedencia** | Matriz lineal (6 niveles) | **Pipeline 6 etapas** | Elimina simplificación peligrosa, permite scoring |
| **resolve_priority()** | Función if-else lineal | **Eliminada** | Reemplazada por pipeline coherente |
| **TTL** | Purge directo | **Archive-first** | Preserva datos antes de eliminar, permite recovery |
| **Estados** | 4 estados | **5 estados** (+archived) | Soporte para archive-first |
| **Schema** | 11 campos | **14 campos** (+user_id, scope, risk_class, archived_at) | Endurecimiento, trazabilidad, segmentación |
| **pain_tolerance** | Sin subtipos | **metric_subtype obligatorio** | Reglas de retención específicas por subtipo |
| **SQL** | Mixto válido/inválido | **Todo SQLite válido** o marcado como pseudocódigo | Claridad semántica |
| **Seed #7** | heuristic | **User Profile** | Preferencia explícita, no inferida |
| **Seed #14** | heuristic | **heuristic** (confirmado) | Clasificación correcta |
| **Fail-closed** | Documentado | **Codificado en pipeline** | pick_plan elige conservador en empate |

---

*Fin del documento v2.1*
