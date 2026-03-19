# MEMORY_ARCHITECTURE_v2.md

## Arquitectura de Memoria Gobernada - Versión 2.0

**Versión**: 2.0  
**Fecha**: 2026-03-17  
**Estado**: Draft  
**Autor**: Sistema de Asistencia de Entrenamiento  
**Cambio principal**: Separación estricta en 3 capas con clasificación corregida

---

## 1. Principios Rectores (Fail-Closed)

1. **Una sola fuente de verdad por tipo de dato**
2. **Engram = solo memoria operativa del agente** (no reglas de producto, no config, no preferencias)
3. **Lifecycle state ≠ confidence** (pueden evolucionar independientemente)
4. **TTL por tipo**, no retención uniforme
5. **Precedencia explícita**: user_input > system_contracts > DB_facts > Engram_heuristics

---

## 2. Las 3 Capas de Memoria

### 2.1 Capa 1: Product Rules / System Contracts

**Definición**: Invariantes del sistema que nunca cambian. Reglas de negocio fundamentales codificadas en el software.

**Ubicación**: Código fuente, configuración del producto, schema de DB.

**Nunca van en Engram**:
- Gramática de sesiones (Block A = 4 movimientos)
- Estructura de datos (schema de DB)
- Validaciones inmutables (Block A siempre 4 ejercicios)
- Algoritmos core de generación

**Ejemplos**:
```
✓ "Block A debe tener exactamente 4 ejercicios" → Código de validación
✓ "No duplicar ejercicios entre bloques" → Lógica de generación
✓ "DayType enum válidos: practice, strength..." → Schema/Types
```

**¿Por qué no en Engram?**: Son inmutables, no aprendizajes. Si cambian, es un cambio de producto, no una memoria.

---

### 2.2 Capa 2: User Profile / Persistent Constraints

**Definición**: Preferencias, restricciones y configuraciones persistentes del usuario. Datos que el usuario declara explícitamente y que deben persistir entre sesiones.

**Ubicación**: Tabla `user_profile` en DB, archivo de configuración, o Settings del sistema.

**Nunca van en Engram**:
- Equipamiento disponible ("solo tengo kettlebells")
- Restricciones médicas permanentes
- Preferencias de formato ("siempre quiero vault")
- Pesos default del usuario
- Horarios de entrenamiento preferidos

**Schema sugerido (DB)**:
```sql
CREATE TABLE user_profile (
    user_id TEXT PRIMARY KEY,
    equipment_available JSON,      -- ["kettlebells", "pullup_bar"]
    medical_restrictions JSON,     -- ["no_barbell", "shoulder_limitation"]
    preferred_formats JSON,        -- {"default": "vault", "cli": "simple"}
    default_weights JSON,          -- {"pair": 20, "single": 24, "heavy": 32}
    training_schedule JSON,        -- {"preferred_times": ["18:00", "07:00"]}
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

**Ejemplos**:
```
✓ "No tengo barra en casa" → user_profile.equipment_available
✓ "Prefiero formato vault siempre" → user_profile.preferred_formats
✓ "Mi hombro derecho tiene limitación" → user_profile.medical_restrictions
```

**¿Por qué no en Engram?**: Son configuraciones explícitas del usuario, no heurísticas aprendidas. Necesitan UI de configuración y persistencia garantizada.

---

### 2.3 Capa 3: Engram Operational Memory

**Definición**: Memoria operativa del agente. Decisiones tomadas, heurísticas descubiertas, umbrales observados, patrones de respuesta. Todo lo que el agente *aprende* sobre cómo operar mejor.

**Ubicación**: Engram (SQLite + FTS5).

**Solo estos 3 tipos**:
1. **decision** - Decisiones significativas con contexto y justificación
2. **heuristic** - Patrones observados que funcionan (pero no son reglas)
3. **pain_tolerance** - Umbrales de carga/recuperación observados

**¿Qué SÍ va en Engram?**:
```
✓ "Después de turno de noche, énfasis core funciona mejor que legs"
✓ "Usuario completa mejor cuando Block A ≤4 rondas post-turno"
✓ "Decisión: elegí practice sobre strength porque reportó fatiga"
```

**¿Por qué en Engram?**: Son observaciones operativas que guían decisiones futuras, no configuraciones fijas ni reglas de producto.

---

## 3. Schema Común de Memoria (Engram)

### 3.1 Campos Uniformes (Todos los tipos)

```yaml
observation:
  # Identificación
  id: TEXT PRIMARY KEY              # UUID generado por Engram
  type: TEXT                        # decision | heuristic | pain_tolerance
  
  # Estado del lifecycle (cómo evoluciona en el tiempo)
  status: TEXT                      # raw | candidate | validated | deprecated
  created_at: TIMESTAMP             # Cuándo se creó
  last_validated_at: TIMESTAMP      # Última vez que se confirmó válida
  
  # Confianza y evidencia (qué tan sólida es)
  confidence_score: FLOAT           # 0.0 - 1.0
  evidence_count: INTEGER           # Cuántas veces se observó/validó
  
  # Contexto
  source: TEXT                      # Qué generó esta memoria
  topic_key: TEXT                   # Clave para agrupar (ej: "post-night-shift")
  related_session_ids: JSON         # IDs de sesiones relacionadas en DB
  
  # Contenido (varía por tipo)
  title: TEXT                       # Título descriptivo
  content: TEXT                     # Contenido en formato específico del tipo
```

### 3.2 Estados del Lifecycle (status)

| Estado | Definición | Transiciones permitidas |
|--------|-----------|------------------------|
| **raw** | Observación recién registrada, sin procesar | → candidate (después de análisis) |
| **candidate** | Patrón candidato, buscando validación | → validated (5+ éxitos) / → deprecated (2+ fallos) |
| **validated** | Regla operativa establecida | → deprecated (evidencia contraria) |
| **deprecated** | Ya no aplica, archivada | Ninguna (estado terminal) |

### 3.3 Confidence Score

**Independiente del status**:
- Una memoria puede ser `status: candidate` con `confidence_score: 0.8` (candidata prometedora)
- Una memoria puede ser `status: validated` con `confidence_score: 0.6` (validada pero con reservas)

**Cálculo sugerido**:
```python
confidence_score = min(1.0, evidence_count / 10) * validation_boost
# validation_boost = 1.0 para raw/candidate, 1.2 para validated, 0.0 para deprecated
```

---

## 4. Tipos Operativos (Solo 3)

### 4.1 Type: decision

**Propósito**: Registrar decisiones del agente con contexto completo para auditoría y aprendizaje.

**Campos específicos en content (JSON)**:
```json
{
  "context": "Situación que llevó a la decisión",
  "options_considered": ["opción_a", "opción_b", "opción_c"],
  "decision_made": "opción_elegida",
  "justification": "Por qué se eligió esta opción",
  "outcome": "Resultado observado (opcional, se llena post-hoc)"
}
```

**Ejemplo válido**:
```yaml
type: decision
status: validated
confidence_score: 0.85
evidence_count: 1
source: "generate_session comando"
topic_key: "turno-noche-fatiga"
content:
  context: "Usuario reporta turno de noche y recuperación regular"
  options_considered: ["strength-legs", "practice-core", "active-recovery"]
  decision_made: "practice-core"
  justification: "Turno de noche preserva mejor CNS con practice. Core menos demandante que legs."
  outcome: "Usuario completó sesión reportando RPE 6, técnica limpia"
```

**TTL**: 90 días (se archiva después si no se refuerza)

---

### 4.2 Type: heuristic

**Propósito**: Patrones observados que funcionan como guía, pero no son reglas estrictas.

**Campos específicos en content (JSON)**:
```json
{
  "pattern_observed": "Qué se notó repetidamente",
  "proposed_rule": "Qué hacer cuando aplica el patrón",
  "exceptions_noted": ["Cuándo NO aplica"],
  "scope": "universal | context_specific"
}
```

**Ejemplo válido**:
```yaml
type: heuristic
status: validated
confidence_score: 0.90
evidence_count: 6
source: "pattern_detection post-sesiones"
topic_key: "volumen-post-turno"
content:
  pattern_observed: "Usuario completa mejor sesiones con ≤4 rondas post-turno de noche"
  proposed_rule: "Para turno de noche, limitar Block A a 4 rondas máximo"
  exceptions_noted: ["Si usuario reporta 'excelente recuperación', puede intentar 5"]
  scope: "context_specific"
```

**TTL**: 180 días (heurísticas validadas persisten más)

---

### 4.3 Type: pain_tolerance

**Propósito**: Registrar umbrales de carga, fatiga o recuperación observados para este usuario específico.

**Campos específicos en content (JSON)**:
```json
{
  "metric_type": "volume | intensity | frequency | recovery_time",
  "threshold_value": "Valor o rango observado",
  "context": "Bajo qué condiciones aplica",
  "warning_signs": ["Señales de acercarse al límite"],
  "recovery_pattern": "Qué ayuda a recuperar"
}
```

**Ejemplo válido**:
```yaml
type: pain_tolerance
status: candidate
confidence_score: 0.70
evidence_count: 3
source: "observation post-sesiones"
topic_key: "volumen-maximo-post-turno"
content:
  metric_type: "volume"
  threshold_value: "80-100 reps en Block A"
  context: "Después de turno de noche de 12h"
  warning_signs: ["RPE >7", "Técnica se degrada", "Usuario pide reducir"]
  recovery_pattern: "Día siguiente debe ser active recovery o descanso"
```

**TTL**: 365 días (pain tolerance es estable, pero puede evolucionar)

---

## 5. Política de Retención (TTL por Tipo)

| Tipo | TTL | Justificación | Acción al expirar |
|------|-----|---------------|-------------------|
| **decision** | 90 días | Decisiones específicas pierden relevancia | Archivar a `deprecated` |
| **heuristic** | 180 días | Patrones validados son más estables | Revisar: si evidence_count < 3, deprecar; si no, renovar |
| **pain_tolerance** | 365 días | Umbrales fisiológicos son estables | Revisar: si sigue aplicando, renovar con evidence_count reseteado a 1 |

### 5.1 Proceso de Expiración

```
1. Cron diario revisa memorias con last_validated_at > TTL
2. Para cada memoria expirada:
   a. Si status == deprecated: eliminar permanente (hard delete)
   b. Si status == validated: 
      - Revisar con evidence_count
      - Si evidence_count >= 3: renovar (last_validated_at = now)
      - Si evidence_count < 3: marcar deprecated
   c. Si status == candidate: marcar deprecated
   d. Si status == raw: eliminar permanente
3. Notificar al agente de memorias renovadas o deprecadas
```

---

## 6. Matriz de Precedencia Corregida

**Orden de prioridad (mayor a menor)**:

### 6.1 Jerarquía de Fuentes

```
1. USER INPUT (explícito en esta sesión)
   └─ "Hoy quiero hacer legs a pesar del turno" → Hacer legs
   
2. SYSTEM CONTRACTS (invariantes de producto)
   └─ Block A SIEMPRE tiene 4 ejercicios (no negociable)
   
3. USER PROFILE (configuración persistente)
   └─ user_profile.equipment_available = ["kettlebells"] → No sugerir barra
   
4. DB FACTS (datos históricos estructurados)
   └─ Último peso en press = 24kg → Sugerir 24kg o 26kg
   
5. ENGRAM HEURISTICS (memoria operativa)
   └─ Heuristic: "post-turno = core mejor que legs" → Considerar, pero no imponer
   
6. VAULT CONTEXT (notas humanas)
   └─ Nota: "Me gusta hacer press los lunes" → Contexto, no acción
```

### 6.2 Reglas de Resolución de Conflicto

| Conflicto | Resolución | Ejemplo |
|-----------|-----------|---------|
| User input vs Todo lo demás | **Gana user input** | Usuario pide legs, Engram sugiere core → Hacer legs |
| System contract vs Cualquiera | **Gana contract** | User quiere 3 ejercicios en Block A, contract dice 4 → 4 ejercicios |
| User profile vs DB/Engram | **Gana profile** | Profile dice "no barra", DB tiene historial con barra → No usar barra |
| DB facts vs Engram | **Gana DB** | DB dice último peso fue 20kg, Engram sugiere 16kg → Considerar 20kg base |
| Engram vs Vault | **Gana Engram** | Engram tiene heuristic, Vault tiene nota informal → Usar heuristic |

### 6.3 Ejemplo de Resolución

**Escenario**: "Crear rutina para hoy, turno de noche, pero quiero trabajar legs"

**Fuentes**:
- User input: "quiero legs" (prioridad 1)
- System contract: Block A = 4 ejercicios (prioridad 2)
- User profile: equipment = ["kettlebells", "pullup_bar"] (prioridad 3)
- DB: últimos pesos 20/24/32 (prioridad 4)
- Engram: heurística "post-turno = core mejor" (prioridad 5)

**Resolución**:
1. ✓ Hacer legs (respeta user input)
2. ✓ Block A con 4 ejercicios (respeta contract)
3. ✓ Kettlebells only (respeta profile)
4. ✓ Peso legs: 20kg base, considerar 16kg por contexto (DB + Engram)
5. ✓ Reducir rondas a 4 (Engram como guía, no imposición)

**Guardar en Engram**:
```yaml
type: decision
content:
  context: "Turno de noche pero usuario explícitamente pidió legs"
  options_considered: ["core (heuristic)", "legs (user request)"]
  decision_made: "legs con ajustes conservadores"
  justification: "User input tiene prioridad máxima. Compensar con menos rondas y pesos moderados."
```

---

## 7. Qué NO va en Engram (Lista Exhaustiva)

### 7.1 Nunca en Engram: Product Rules

```
❌ "Block A debe tener 4 ejercicios" → Es código/validación
❌ "No duplicar ejercicios entre bloques" → Es lógica de generación
❌ "DayType enum: practice, strength..." → Es schema/types
❌ "Validación de pesos mínimos" → Es código de CLI (min=4, min=8, min=12)
```

**¿Dónde va?**: Código fuente, tests, schema de DB.

---

### 7.2 Nunca en Engram: User Profile

```
❌ "No tengo barra en casa" → user_profile.equipment_available
❌ "Prefiero vault siempre" → user_profile.preferred_formats
❌ "Mi horario es 18:00" → user_profile.training_schedule
❌ "Pesos default: 20/24/32" → user_profile.default_weights
❌ "Restricción médica: hombro" → user_profile.medical_restrictions
```

**¿Dónde va?**: Tabla `user_profile` en DB, o archivo de configuración.

---

### 7.3 Nunca en Engram: Datos Estructurales

```
❌ Workouts completos (sets/reps/pesos) → Tabla workouts
❌ Historial de sesiones → Tabla sessions
❌ Volumen acumulado → Calcular de DB
❌ Métricas de RPE → Tabla metrics
❌ Análisis estadísticos → Calcular de DB bajo demanda
```

**¿Dónde va?**: Base de datos SQLite estructural.

---

### 7.4 Nunca en Engram: Configuración del Sistema

```
❌ "Ruta del vault: /path/to/vault" → Environment variable o config file
❌ "TTL por defecto: 90 días" → Constante en código o config
❌ "Puerto del servidor: 7437" → Config del deployment
❌ "Versión del schema: 2.0" → Migration files
```

**¿Dónde va?**: Archivos de configuración (.env, config.yaml), variables de entorno.

---

### 7.5 Nunca en Engram: Código/Algoritmos

```
❌ "Función para calcular volumen" → Código fuente
❌ "Algoritmo de selección de énfasis" → Código fuente
❌ "Template de markdown" → Código fuente (templates/)
❌ "Lógica de validación" → Código fuente (validators/)
```

**¿Dónde va?**: Código fuente del sistema.

---

## 8. Tabla de Reclasificación de Seeds (v1 → v2)

| # | Seed v1 | Tipo v1 | Reclasificación v2 | Tipo v2 | Justificación |
|---|---------|---------|-------------------|---------|---------------|
| 1 | "Gramática ImportantDig1191" | constraint | **Product Rule** | - | Invariante del sistema, codificado en generadores |
| 2 | "Progresión conservadora post-turno" | programming_rule | **Heuristic** | heuristic | Patrón operativo aprendido, no regla de producto |
| 3 | "Límite de volumen en Practice" | pain_tolerance | **Pain Tolerance** | pain_tolerance | Umbral observado del usuario |
| 4 | "No barra en home gym" | constraint | **User Profile** | - | Preferencia persistente del usuario |
| 5 | "No duplicar ejercicios" | constraint | **Product Rule** | - | Lógica de generación, invariante |
| 6 | "Validación estructura antes de output" | constraint | **Product Rule** | - | Validación en código, no memoria |
| 7 | "Preferencia por formatos estructurados" | response_pattern | **Heuristic** | heuristic | Patrón de respuesta observado |
| 8 | "Diseño: DB vs Engram vs Vault" | decision | **Decision** | decision | Decisión arquitectónica documentada |
| 9 | "Pesos default según contexto" | heuristic | **User Profile** | - | Preferencia configurable del usuario |
| 10 | "CLI: --vault activa formato completo" | programming_rule | **Product Rule** | - | Comportamiento del CLI, código |
| 11 | "No workouts completos en Engram" | constraint | **Product Rule** | - | Regla de gobernanza, documentación |
| 12 | "Seguridad en títulos" | heuristic | **Product Rule** | - | Validación en código, no heurística |
| 13 | "Tiempo máximo de sesión" | pain_tolerance | **Pain Tolerance** | pain_tolerance | Umbral observado del usuario |
| 14 | "Skill-hub en cambios de fase" | programming_rule | **Heuristic** | heuristic | Patrón operativo del agente (no regla de producto) |
| 15 | "Selección de énfasis según disponibilidad" | programming_rule | **Product Rule** | - | Lógica de generación, invariante |

### Resumen de Reclasificación

- **Product Rules**: 6 seeds (invariantes del sistema)
- **User Profile**: 2 seeds (preferencias persistentes)
- **Engram (3 tipos)**: 7 seeds
  - decision: 1
  - heuristic: 3
  - pain_tolerance: 3

---

## 9. Guardrails Revisados

### 9.1 Guardrail 1: Validación Pre-escritura

```python
def validate_memory_before_save(memory):
    """Validar que la memoria es apropiada para Engram."""
    
    # Rechazar product rules
    if memory.type in ["constraint", "programming_rule", "system_rule"]:
        raise ValueError(
            f"Tipo {memory.type} no va en Engram. "
            "Es un Product Rule, debe ir en código fuente."
        )
    
    # Rechazar datos estructurales
    if contains_structured_workout_data(memory.content):
        raise ValueError(
            "Contenido tiene datos de workout estructurados. "
            "Usar DB en lugar de Engram."
        )
    
    # Validar tipo permitido
    if memory.type not in ["decision", "heuristic", "pain_tolerance"]:
        raise ValueError(
            f"Tipo {memory.type} no está en la lista permitida: "
            "decision, heuristic, pain_tolerance"
        )
    
    return True
```

### 9.2 Guardrail 2: Schema Enforcement

```yaml
required_fields:
  - id
  - type           # MUST BE: decision | heuristic | pain_tolerance
  - status         # MUST BE: raw | candidate | validated | deprecated
  - created_at
  - confidence_score    # MUST BE: 0.0 - 1.0
  - evidence_count      # MUST BE: >= 0
  - source
  - title
  - content

optional_fields:
  - last_validated_at   # REQUIRED if status in [candidate, validated]
  - topic_key
  - related_session_ids
```

### 9.3 Guardrail 3: Consultas Controladas

**Queries válidas a Engram**:
```sql
-- Buscar heurísticas sobre turno de noche
SELECT * FROM observations 
WHERE type = 'heuristic' 
  AND topic_key = 'turno-noche'
  AND status = 'validated'
ORDER BY confidence_score DESC;

-- Buscar últimas decisiones
SELECT * FROM observations 
WHERE type = 'decision'
  AND created_at > NOW() - INTERVAL 30 days
ORDER BY created_at DESC;
```

**Queries INVÁLIDAS (usar DB)**:
```sql
-- NUNCA: Análisis estadísticos
SELECT AVG(volume) FROM ...  # Usar DB, no Engram

-- NUNCA: Datos estructurales
SELECT * FROM observations WHERE type = 'workout'  # No existe
```

### 9.4 Guardrail 4: Precedencia en Código

```python
def resolve_priority(user_input, system_contract, user_profile, 
                     db_fact, engram_heuristic):
    """Resolución de conflicto según matriz de precedencia."""
    
    # 1. User input tiene máxima prioridad
    if user_input is not None:
        return user_input
    
    # 2. System contracts son inmutables
    if system_contract is not None:
        return system_contract
    
    # 3. User profile persistente
    if user_profile is not None:
        return user_profile
    
    # 4. DB facts (datos históricos)
    if db_fact is not None:
        return db_fact
    
    # 5. Engram heuristics (última opción)
    if engram_heuristic is not None:
        return engram_heuristic
    
    # 6. Default conservador
    return get_default_conservative()
```

### 9.5 Guardrail 5: TTL Enforcement

```python
def enforce_ttl():
    """Ejecutar diariamente para limpiar memorias expiradas."""
    
    ttl_map = {
        'decision': 90,
        'heuristic': 180,
        'pain_tolerance': 365
    }
    
    for memory in get_all_memories():
        ttl = ttl_map[memory.type]
        age = now() - memory.last_validated_at
        
        if age > ttl:
            if memory.status == 'deprecated':
                hard_delete(memory)  # Eliminar permanentemente
            elif memory.status == 'validated' and memory.evidence_count >= 3:
                renew(memory)  # Renovar con last_validated_at = now
            else:
                deprecate(memory)  # Marcar como deprecated
```

---

## 10. Diagrama de Arquitectura v2

```mermaid
graph TB
    subgraph "Capa de Producto (Código)"
        PR1[Block A = 4 ejercicios]
        PR2[No duplicar entre bloques]
        PR3[Validación de pesos mínimos]
    end
    
    subgraph "Capa de Usuario (DB)"
        UP1[equipment_available]
        UP2[preferred_formats]
        UP3[medical_restrictions]
        UP4[default_weights]
    end
    
    subgraph "Capa de Datos (DB)"
        DB1[workouts]
        DB2[sessions]
        DB3[metrics]
    end
    
    subgraph "Engram Operational Memory"
        EN1[decision]
        EN2[heuristic]
        EN3[pain_tolerance]
    end
    
    subgraph "Vault Humano"
        V1[Notas de sesión]
        V2[Reflexiones]
    end
    
    subgraph "Motor de Decisión"
        MD[Resolución de Conflicto]
    end
    
    PR1 --> MD
    PR2 --> MD
    PR3 --> MD
    
    UP1 --> MD
    UP2 --> MD
    UP3 --> MD
    UP4 --> MD
    
    DB1 --> MD
    DB2 --> MD
    DB3 --> MD
    
    EN1 --> MD
    EN2 --> MD
    EN3 --> MD
    
    V1 -.-> MD
    
    MD --> OUT[Output: Rutina generada]
    
    style PR1 fill:#ffcccc
    style PR2 fill:#ffcccc
    style PR3 fill:#ffcccc
    
    style UP1 fill:#ccffcc
    style UP2 fill:#ccffcc
    style UP3 fill:#ccffcc
    style UP4 fill:#ccffcc
    
    style EN1 fill:#ccccff
    style EN2 fill:#ccccff
    style EN3 fill:#ccccff
```

---

## 11. ADR-002: Refactorización a 3 Capas

**Estado**: Accepted

**Contexto**: La v1 de MEMORY_ARCHITECTURE mezclaba reglas de producto, configuración de usuario y memoria operativa en Engram, violando el principio de separación de concerns.

**Decision**: Dividir explícitamente en 3 capas:
1. **Product Rules**: Invariantes del sistema (código)
2. **User Profile**: Configuración persistente del usuario (DB)
3. **Engram**: Solo memoria operativa del agente (3 tipos)

**Consecuencias**:
- Positivo: Claridad de ownership, un solo SSOT por tipo
- Positivo: Reduce complejidad de Engram (solo 3 tipos)
- Positivo: TTL por tipo optimiza retención
- Negativo: Requiere migración de seeds reclasificadas
- Mitigación: Tabla de reclasificación proporcionada

---

## 12. Checklist de Implementación

- [ ] Crear tabla `user_profile` en DB para constraints persistentes
- [ ] Mover Product Rules de Engram a código fuente (6 items)
- [ ] Reducir tipos Engram a 3: decision, heuristic, pain_tolerance
- [ ] Implementar schema con campos uniformes
- [ ] Separar status de confidence_score
- [ ] Implementar TTL por tipo (90/180/365 días)
- [ ] Codificar matriz de precedencia en motor de decisión
- [ ] Implementar 5 guardrails en código
- [ ] Migrar 7 seeds válidas a Engram con nuevo schema
- [ ] Documentar "qué NO va en Engram" para developers

---

*Fin del documento v2*
