# MEMORY_ARCHITECTURE_v2_1_1.md

## Arquitectura de Memoria Gobernada - Versión 2.1.1

**Versión**: 2.1.1  
**Fecha**: 2026-03-17  
**Estado**: Draft Validado  
**Autor**: Sistema de Asistencia de Entrenamiento  
**Cambio principal**: Perfil de usuario categorizado, scoring calibrable, gobernanza de heurísticas

---

## 1. Principios Rectores (Fail-Closed)

1. **Una sola fuente de verdad por tipo de dato** (SSOT)
2. **Engram = solo memoria operativa del agente** (no reglas de producto, no config, no preferencias)
3. **Lifecycle state ≠ confidence** (evolucionan independientemente)
4. **TTL por tipo con archive-first** (nunca purge directo sin archivo previo)
5. **Pipeline de resolución explícito**: 6 etapas determinísticas
6. **User profile categorizado**: constraints duras vs preferencias vs defaults

---

## 2. Las 3 Capas de Memoria

### 2.1 Capa 1: Product Rules / System Contracts

**Definición**: Invariantes del sistema que nunca cambian.

**Ubicación**: Código fuente, schema de DB.

**Ejemplos**:
```
✓ "Block A debe tener exactamente 4 ejercicios" → Código de validación
✓ "No duplicar ejercicios entre bloques" → Lógica de generación
```

---

### 2.2 Capa 2: User Profile / Persistent Constraints (Categorizado v2.1.1)

**Definición**: Configuraciones persistentes del usuario, **categorizadas por impacto operativo**.

**Ubicación**: Tabla `user_profile` en DB.

#### 2.2.1 Categorías de User Profile

| Categoría | Campos | Impacto | Tratamiento en Pipeline |
|-----------|--------|---------|------------------------|
| **hard_profile_constraints** | `equipment_available`, `medical_restrictions` | Filtra opciones **antes** de generar candidatos | Etapa 2: Constraint space |
| **soft_preferences** | `preferred_formats`, `training_schedule` | Influye en scoring, **no bloquea** | Etapa 5: profile_score ponderado |
| **defaults** | `default_weights` | Fallback si DB no tiene dato | Etapa 3: DB → fallback a defaults |

#### 2.2.2 Schema SQL (SQLite válido)

```sql
-- SQLITE VÁLIDO: Schema user_profile con categorización lógica
CREATE TABLE user_profile (
    user_id TEXT PRIMARY KEY,
    athlete_id TEXT UNIQUE,
    
    -- hard_profile_constraints: Filtran antes de generar candidatos
    equipment_available TEXT,         -- Ej: ["kettlebells", "pullup_bar"]
    medical_restrictions TEXT,        -- Ej: ["no_barbell", "shoulder_limitation"]
    
    -- soft_preferences: Influyen en scoring, no bloquean
    preferred_formats TEXT,           -- Ej: {"default": "vault", "cli": "simple"}
    training_schedule TEXT,           -- Ej: {"preferred_times": ["18:00"]}
    
    -- defaults: Fallback si no hay datos en DB
    default_weights TEXT,             -- Ej: {"pair": 20, "single": 24}
    
    created_at TEXT,                  -- ISO8601
    updated_at TEXT                   -- ISO8601
);
```

#### 2.2.3 Diferencia Operativa

```
CASO 1: Hard Constraint
- Usuario: medical_restrictions = ["no_overhead_press"]
- Acción: Ejercicios de overhead press NO se generan como candidatos
- Etapa: 2 (filter_by_equipment_and_restrictions)

CASO 2: Soft Preference  
- Usuario: preferred_formats = {"default": "vault"}
- Acción: Los candidatos se generan igual, vault recibe +0.1 en profile_score
- Etapa: 5 (score_by_profile_match)

CASO 3: Default
- Usuario: default_weights = {"pair": 20}
- Acción: Si DB no tiene último peso para press, usar 20kg como inicial
- Etapa: 3 (load_db_state_with_fallback)
```

---

### 2.3 Capa 3: Engram Operational Memory

**Definición**: Memoria operativa del agente.

**Solo 3 tipos**: `decision`, `heuristic`, `pain_tolerance`

---

## 3. Schema Común Endurecido (Engram)

### 3.1 Campos Uniformes

Igual que v2.1: `id`, `user_id`, `type`, `scope`, `risk_class`, `status`, timestamps, `confidence_score`, `evidence_count`, `source`, `topic_key`, `related_session_ids`, `title`, `content`.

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
    related_session_ids TEXT,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    
    FOREIGN KEY (user_id) REFERENCES user_profile(user_id)
);
```

---

## 4. Tipos Operativos

### 4.1 Type: pain_tolerance (Schema Corregido v2.1.1)

**CAMBIO v2.1.1**: `metric_subtype` vive **solo en el campo content JSON**, no como campo de tabla. El schema de tabla no cambia.

**Campos específicos en content (JSON)**:
```json
{
  "metric_subtype": "volume | intensity | frequency | recovery_time | rpe_ceiling | session_duration",
  "threshold_value": "80-100",
  "threshold_unit": "reps",
  "context": "Después de turno de noche de 12h",
  "warning_signs": ["RPE >7", "Técnica se degrada"],
  "recovery_pattern": "Día siguiente: active recovery",
  "measurement_method": "Observación de 3 sesiones"
}
```

**Ejemplo completo (v2.1.1 - coherente con schema)**:
```yaml
id: "pt-001"
user_id: "user-123"
type: pain_tolerance
scope: context_specific
risk_class: high
status: validated
confidence_score: 0.70
evidence_count: 3
source: "observation post-sesiones"
topic_key: "volumen-maximo-post-turno"
title: "Umbral de volumen post-turno de noche"
content: |
  {
    "metric_subtype": "volume",
    "threshold_value": "80-100",
    "threshold_unit": "reps",
    "context": "Después de turno de noche de 12h",
    "warning_signs": ["RPE >7", "Técnica se degrada"],
    "recovery_pattern": "Día siguiente: active recovery",
    "measurement_method": "Observación de 3 sesiones con fallo técnico >100 reps"
  }
```

**Reglas de consulta por metric_subtype**:

| metric_subtype | TTL base | Regla de retención |
|---------------|----------|-------------------|
| volume | 365 días | evidence >= 3 |
| intensity | 365 días | evidence >= 3 |
| frequency | 180 días | Revisar cada 6 meses |
| recovery_time | 365 días | evidence >= 2 |
| rpe_ceiling | 180 días | Contexto específico |
| session_duration | 90 días | Ligado a temporada |

---

## 5. Política de Retención Archive-First

### 5.1 Estados del Lifecycle

| Estado | Transiciones |
|--------|-------------|
| raw | → candidate / → archived |
| candidate | → validated / → deprecated / → archived |
| validated | → deprecated / → archived |
| deprecated | → archived |
| archived | → purged (GC después de 90 días) |

### 5.2 Proceso de Expiración (Pseudocódigo)

```python
# PSEUDOCÓDIGO: Expiración archive-first

function process_expiration():
    for memory in get_memories_past_ttl():
        
        # PASO 1: Archivar primero (si no está archivado)
        if memory.archived_at is NULL:
            archive_memory(memory)
            memory.archived_at = now()
            memory.status = "archived"
            save(memory)
            continue
        
        # PASO 2: Garbage collection (solo si >90 días archivado)
        if memory.status == "archived":
            archive_age = now() - memory.archived_at
            if archive_age > 90_days:
                purge_memory(memory)
```

---

## 6. Pipeline de Resolución por Capas (v2.1.1)

### 6.1 Las 6 Etapas

```
┌─────────────────────────────────────────────────────────────────┐
│           PIPELINE DE RESOLUCIÓN POR CAPAS v2.1.1               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. APPLY_SYSTEM_CONTRACTS                                      │
│     └─ Hard constraints no negociables                          │
│                                                                 │
│  2. APPLY_HARD_PROFILE_CONSTRAINTS                              │
│     └─ equipment_available + medical_restrictions               │
│     └─ Filtran ANTES de generar candidatos                      │
│                                                                 │
│  3. LOAD_DB_STATE_WITH_FALLBACK                                 │
│     └─ DB facts + defaults (si DB null)                         │
│                                                                 │
│  4. LOAD_MEMORY_CONTEXT                                         │
│     └─ Heurísticas validadas (confidence > 0.6)                 │
│                                                                 │
│  5. SCORE_CANDIDATES                                            │
│     └─ Scoring ponderado (PLACEHOLDERS CALIBRABLES)             │
│     └─ w_db, w_memory, w_profile: SUMA = 1.0                    │
│                                                                 │
│  6. PICK_PLAN                                                   │
│     └─ Selección con tie-breaker conservador                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 6.2 Pseudocódigo del Pipeline (v2.1.1)

```python
# PSEUDOCÓDIGO: Pipeline v2.1.1 con user_profile categorizado
# NO ES CÓDIGO EJECUTABLE

# PLACEHOLDERS CALIBRABLES (no contrato fijo)
# Estos pesos deben determinarse por calibración empírica:
SCORING_WEIGHTS = {
    "db_alignment": 0.30,      # PLACEHOLDER: Calibrar según calidad de datos
    "memory_support": 0.40,    # PLACEHOLDER: Calibrar según confianza en heurísticas
    "profile_match": 0.30      # PLACEHOLDER: Calibrar según adherencia del usuario
}
# NOTA: Los tres pesos deben sumar 1.0

function resolve_session_plan(user_request, user_id):
    
    # ETAPA 1: System contracts
    hard_constraints = apply_system_contracts(user_request)
    if hard_constraints.violated:
        return REJECT("Request violates system contracts")
    
    # ETAPA 2: Hard profile constraints (FILTRAN antes de generar)
    # ─────────────────────────────────────────────────────────────
    user_profile = load_user_profile(user_id)
    
    hard_constraints = filter_by_equipment(
        hard_constraints,
        user_profile.equipment_available          # hard_profile_constraints
    )
    
    hard_constraints = filter_by_restrictions(
        hard_constraints,
        user_profile.medical_restrictions         # hard_profile_constraints
    )
    # Resultado: constraint_space reducido (algunas opciones ya no existen)
    
    # ETAPA 3: DB state con fallback a defaults
    # ─────────────────────────────────────────────────────────────
    db_state = load_db_state(user_id)
    
    # Fallback a defaults si DB no tiene dato
    if db_state.last_weights is NULL:
        db_state.last_weights = user_profile.default_weights   # defaults
    
    # ETAPA 4: Memory context
    memory_context = load_memory_context(
        user_id=user_id,
        filters={
            "status": "validated",
            "confidence_score_min": 0.6,
            "archived_at": None
        }
    )
    
    # ETAPA 5: Scorear candidatos (con pesos calibrables)
    # ─────────────────────────────────────────────────────────────
    candidates = generate_candidates(hard_constraints)
    
    scored_candidates = []
    for candidate in candidates:
        score = 0.0
        factors = []
        
        # Factor DB: Alineación con historial
        db_score = score_by_db_alignment(candidate, db_state)
        score += db_score * SCORING_WEIGHTS["db_alignment"]
        factors.append(f"db_alignment: {db_score}")
        
        # Factor Memory: Soporte de heurísticas
        memory_score = score_by_memory_support(candidate, memory_context)
        score += memory_score * SCORING_WEIGHTS["memory_support"]
        factors.append(f"memory_support: {memory_score}")
        
        # Factor Profile: Match con preferencias (NO constraints)
        # soft_preferences aplican aquí, no filtran antes
        profile_score = score_by_profile_match(
            candidate, 
            user_profile,
            soft_only=True  # Solo preferred_formats, training_schedule
        )
        score += profile_score * SCORING_WEIGHTS["profile_match"]
        factors.append(f"profile_match: {profile_score}")
        
        scored_candidates.append({
            "candidate": candidate,
            "score": min(1.0, max(0.0, score)),  # Clamp 0-1
            "factors": factors
        })
    
    scored_candidates.sort(key=lambda x: x["score"], reverse=True)
    
    # ETAPA 6: Pick plan con tie-breaker
    if len(scored_candidates) == 0:
        return REJECT("No candidates within constraints")
    
    top_score = scored_candidates[0]["score"]
    top_candidates = [
        c for c in scored_candidates 
        if abs(c["score"] - top_score) < 0.05
    ]
    
    if len(top_candidates) > 1:
        selected = pick_most_conservative(top_candidates)
        tie_breaker = "Tie broken by conservatism rule"
    else:
        selected = top_candidates[0]
        tie_breaker = None
    
    # Registrar decisión
    record_decision(
        user_id=user_id,
        context=user_request.context,
        options_considered=[c["candidate"].id for c in scored_candidates[:3]],
        decision_made=selected["candidate"].id,
        justification={
            "score": selected["score"],
            "factors": selected["factors"],
            "weights_used": SCORING_WEIGHTS,
            "tie_breaker": tie_breaker
        }
    )
    
    return selected["candidate"]
```

---

## 7. Gobernanza de Heurísticas (NUEVO v2.1.1)

### 7.1 Heurísticas con Riesgo de Migración

Algunas heurísticas pueden estabilizarse lo suficiente como para migrar a **procedure** (código) o **contract** (regla de producto).

**Señales de migración candidata**:
- `evidence_count > 20`
- `confidence_score > 0.95` por >6 meses
- Aplicación universal sin excepciones notadas

### 7.2 Ejemplo: "Skill-hub en cambios de fase"

| Atributo | Valor actual |
|----------|-------------|
| Tipo | heuristic |
| scope | universal |
| evidence_count | 15 |
| confidence_score | 0.88 |
| Riesgo de migración | **MEDIO** |

**Nota de gobernanza**:
```
HEURÍSTICA MONITOREADA PARA MIGRACIÓN: "Skill-hub en cambios de fase"

Actualmente válida como heuristic universal.

Condición para migrar a procedure:
- Cuando evidence_count >= 25 AND confidence_score >= 0.95
- Y no se registren excepciones por 3 meses

Acción al alcanzar condición:
1. Crear PR para codificar en módulo de transición de fase
2. Marcar heurística como "deprecated" con reason="migrated_to_procedure"
3. Archivar en observations_archived
```

### 7.3 Proceso de Migración de Heurísticas

```
1. IDENTIFICAR: Heurística con evidence_count > 20 y confidence > 0.95
2. AUDITAR: Revisar excepciones_notadas por 90 días
3. PROPONER: PR para codificar como procedure/contract
4. DEPRECAR: Marcar heurística original
5. ARCHIVAR: Mover a observations_archived con metadata de migración
6. VERIFICAR: Monitorizar que procedure funciona igual o mejor
```

---

## 8. Seeds Reclasificadas

| # | Seed | Tipo | Categoría (si aplica) |
|---|------|------|----------------------|
| 1 | "Gramática Block A" | Product Rule | - |
| 2 | "Progresión conservadora post-turno" | heuristic | scope=context_specific |
| 3 | "Límite de volumen en Practice" | pain_tolerance | metric_subtype=volume |
| 4 | "No barra en home gym" | User Profile | **hard_profile_constraints** |
| 7 | "Preferencia por formatos estructurados" | User Profile | **soft_preferences** |
| 9 | "Pesos default según contexto" | User Profile | **defaults** |
| 13 | "Tiempo máximo de sesión" | pain_tolerance | metric_subtype=session_duration |
| 14 | "Skill-hub en cambios de fase" | heuristic | MONITOREADA para migración |

---

## 9. Piloto Reducido (Alineado con Archive-First)

### 9.1 NOTA IMPORTANTE v2.1.1

**La Fase 1 del piloto es una EXCEPCIÓN TEMPORAL al lifecycle completo**.

Justificación: El equipo de implementación necesita estabilizar el schema y operaciones CRUD antes de agregar la complejidad de archivado.

### 9.2 Fases del Piloto

**Fase 1 (2-3 semanas) - EXCEPCIÓN TEMPORAL**:
- [ ] Schema completo (observations + user_profile)
- [ ] Tipos: `heuristic`, `decision`
- [ ] Scopes: `context_specific`, `session_local`
- [ ] **EXCEPCIÓN**: Solo statuses `raw`, `candidate`, `validated` (sin `archived`)
- [ ] **EXCEPCIÓN**: Purge directo de `deprecated` (sin pasar por `archived`)
- [ ] Pipeline etapas 1-3 (sin scoring)
- [ ] TTL simple: 30 días para todo

**Fase 2 (2-3 semanas)**:
- [ ] Agregar tipo `pain_tolerance` con `metric_subtype`
- [ ] Implementar scoring completo (etapas 5-6)
- [ ] Agregar status `deprecated`
- [ ] TTL por tipo: 90/180/365 días

**Fase 3 (2 semanas) - FULL ARCHIVE-FIRST**:
- [ ] **FIN EXCEPCIÓN**: Implementar `archived` status
- [ ] Agregar scope `universal`
- [ ] Agregar `risk_class`
- [ ] Garbage collection de `archived` → `purged`
- [ ] Todas las transiciones respetan archive-first

### 9.3 Queries Piloto (SQLite)

```sql
-- Heurísticas activas (Fase 1+)
SELECT * FROM observations 
WHERE user_id = ?
  AND type = 'heuristic'
  AND status = 'validated'
ORDER BY confidence_score DESC;

-- Memorias para archivar (Fase 3+)
SELECT * FROM observations 
WHERE status IN ('deprecated', 'validated')
  AND julianday('now') - julianday(last_validated_at) > 90;
```

---

## 10. Open Questions Closed (NUEVO v2.1.1)

| Pregunta | Estado | Resolución |
|----------|--------|-----------|
| ¿Qué pasa si un default entra en conflicto con DB facts? | **CERRADA** | DB facts siempre ganan a defaults. Defaults solo aplican cuando DB es NULL. |
| ¿Las soft_preferences pueden override una heurística de alta confianza? | **CERRADA** | No directamente. Las preferences influyen en el scoring (30%), pero una heurística validada con evidence_count > 10 puede tener peso ajustado en calibración. |
| ¿Cuándo una heurística se convierte en procedure? | **CERRADA** | Cuando evidence_count >= 25, confidence >= 0.95, y sin excepciones por 90 días. Ver Sección 7. |
| ¿Por qué equipment es hard constraint pero preferred_formats es soft? | **CERRADA** | Equipment limita la FÍSICA de qué ejercicios son posibles (safety). Formatos son preferencia de presentación (UX), no safety. |
| ¿Los pesos 0.30/0.40/0.30 son fijos? | **CERRADA** | Son PLACEHOLDERS CALIBRABLES. Deben sumar 1.0, pero valores específicos se determinan empíricamente. |
| ¿Fase 1 viola archive-first? | **CERRADA** | Sí, intencionalmente como EXCEPCIÓN TEMPORAL. Se documenta explícitamente y se corrige en Fase 3. |

---

## 11. Changelog v2.1 → v2.1.1

| Componente | v2.1 | **v2.1.1** | Motivación |
|-----------|------|-----------|-----------|
| **User Profile** | Monolítico | **3 categorías**: hard_profile_constraints, soft_preferences, defaults | Claridad operativa: qué filtra vs qué influye |
| **Pipeline Etapa 2** | "apply_user_profile_constraints" genérico | **"apply_hard_profile_constraints"** específico | Solo equipment/medical filtran antes de candidatos |
| **Pipeline Etapa 5** | Pesos 0.30/0.40/0.30 como fijos | **PLACEHOLDERS CALIBRABLES** | Permitir ajuste empírico sin cambiar arquitectura |
| **pain_tolerance** | metric_subtype duplicado (yaml + content) | **Solo en content JSON** | Un solo lugar de verdad, schema no cambia |
| **Gobernanza** | No existía | **Sección 7: Migración de heurísticas** | Preparar para heurísticas que se estabilizan |
| **Piloto Fase 1** | Sin archived | **Declarado como EXCEPCIÓN TEMPORAL** | Honestidad técnica, archive-first en Fase 3 |
| **Open Questions** | Implícitas | **Sección 10 explícita** | Documentar decisiones cerradas |

---

*Fin del documento v2.1.1*
