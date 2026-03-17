# Guía de Decisión de Granularidad

Marco conceptual para decidir cuándo registrar una unidad como sesión, bloque, subbloque, ejercicio individual o outcome/evento.

## Árbol de Decisión

```
¿Es entrenable?
├── NO → Descartar / non_training_tail
│   └── Daily Bread, comentarios devocionales, automoderator
│
└── SÍ → ¿Tiene estructura de sesión?
    ├── NO → Descartar / ambigua
    │
    └── SÍ → SESIÓN
        ├── Fecha detectable
        ├── Tipo de sesión
        └── Métricas globales (tiempo, HR)
        │
        └── ¿Tiene bloques identificables?
            ├── NO → Sesión simple / ambigua
            │
            └── SÍ → BLOQUE
                ├── Block A (main)
                ├── Accessory
                ├── Block B (finishers)
                └── Mixed/Conditioning
                │
                └── ¿Tiene sub-estructura interna?
                    ├── NO → Ejercicios directos
                    │
                    └── SÍ → SUBBLOQUE
                        ├── A: Practice
                        ├── B: Strength
                        ├── C: Legs
                        └── D: Shoulders
                        │
                        └── ¿Es ejercicio atómico?
                            ├── SÍ → EJERCICIO
                            │   ├── Nombre canónico o raw
                            │   ├── Carga
                            │   └── Conteo
                            │
                            └── NO → OUTCOME/EVENTO
                                ├── Fail
                                ├── PR
                                └── Técnica (1.5 reps, etc.)
```

## Reglas de Corte: Bloque vs Ejercicio

### Regla 1: Complejos Continuos
**Criterio**: Si los movimientos se ejecutan sin soltar la carga (complex continuo)

| Texto ejemplo | Decisión |
|--------------|----------|
| "Dead Cleans + Jerks + Overhead Squat + Windmills" en una sola unidad | Bloque compuesto K001-B3-E |
| "Clean & Press" como movimiento estándar | Ejercicio individual |

**Razón**: El estímulo es el complejo, no los movimientos aislados.

### Regla 2: Mezcla de Implementos
**Criterio**: Si un bloque usa múltiples implementos

| Texto ejemplo | Decisión |
|--------------|----------|
| "+60kg Barbell/+2x32kg & 40kg Kettlebells" en Block B | Bloque mixed con subbloques |
| "2x20kg" para todo Block A | Ejercicios individuales |

### Regla 3: Reps Fraccionales
**Criterio**: Si aparecen reps como "2.5 total reps"

| Texto ejemplo | Decisión |
|--------------|----------|
| "2.5 total reps" | Ejercicio con count_type='fractional_reps' |
| "1 Fail" | Outcome con performance_outcome_raw='Fail' |
| "1.5 Push Press" | Ejercicio con anotación técnica en notes_raw |

### Regla 4: Time vs Reps
**Criterio**: Si el bloque mezcla métricas temporales y de reps

| Texto ejemplo | Decisión |
|--------------|----------|
| "34 total reps + 7:32 minutes total" en Accessory | Bloque mixed con subbloques separados |
| "5 reps, 5 reps, 5 reps" | Ejercicios individuales o sets |

### Regla 5: Outcomes Explícitos
**Criterio**: Si hay indicadores de performance (PR, Fail, etc.)

| Texto ejemplo | Decisión |
|--------------|----------|
| "1 Fail" | Outcome registrado en performance_outcome_raw |
| "PR" | Outcome con marca de progreso |
| "last round +40kg" | Outcome con carga modificada |

## Criterios de Aceptación para Auditar Consistencia

### 1. Coherencia de IDs
- `session_id`: K001, K002... (secuencial)
- `block_id`: K001-B1, K001-B2... (secuencial dentro de sesión)
- `detail_id`: K001-B1-E1, K001-B1-E2... (secuencial dentro de bloque)

### 2. Obligatorios por nivel

**Sesión (extracted_sessions)**:
- ✅ session_id
- ✅ source_id
- ✅ session_date_raw
- ✅ session_type_raw
- ✅ title_raw
- ✅ session_status
- ✅ validation_notes

**Bloque (extracted_blocks)**:
- ✅ block_id
- ✅ session_id (FK)
- ✅ block_order
- ✅ block_label_raw
- ✅ block_type

**Ejercicio (extracted_exercises)**:
- ✅ detail_id
- ✅ session_id (FK)
- ✅ block_id (FK)
- ✅ exercise_order
- ✅ exercise_name_raw
- ✅ confidence
- ✅ count_type
- ✅ count_raw

### 3. Conservación del Raw
**REGLA INQUEBRANTABLE**: Siempre guardar campos `*_raw`. El canónico es capa encima.

| Campo | Raw | Canónico |
|-------|-----|----------|
| Nombre ejercicio | exercise_name_raw | exercise_name_canonical |
| Conteo | count_raw | count_parsed (si existe) |
| Carga | load_raw | load_kg (si parseable) |
| Fecha | session_date_raw | session_date_iso |

### 4. Confianza (confidence levels)

| Nivel | Cuándo usar | Acción |
|-------|-------------|--------|
| **high** | Nombre reconocido en diccionario, estructura clara | Normalizar a canónico |
| **medium** | Nombre parecido, contexto claro | Revisar manualmente después |
| **low** | Dudo, pero tengo que poner algo | Dejar raw, marcar para revisión |
| **unresolved** | No tengo idea qué es esto | Bloquear, no inventar |

## Ejemplos Positivos

### Ejemplo 1: Sesión completa bien extraída (17.03.26)

```
Sesión: K001
├── Bloque B1: Block A (main)
│   ├── E1: Gunslingers (confidence: medium)
│   ├── E2: Dead Cleans (confidence: high)
│   ├── E3: Strict Press (confidence: high)
│   └── E4: Tiptoe Squats (confidence: high)
├── Bloque B2: Accessory (mixed)
│   ├── E1: Ab Rollout (reps: 34)
│   └── E2: Assault Bike (time: 7:32)
└── Bloque B3: Block B (finisher)
    ├── A: Hang Clean & Press + Jerks
    ├── C: Bent Press
    └── E: Dead Cleans + Jerks + OHS + Windmills (complex)
```

**Veredicto**: ✅ Completa, estructura clara, granularidad correcta.

### Ejemplo 2: Reps fraccionales (16.03.26)

```
Ejercicio: X
├── count_raw: "2.5 total reps"
├── count_type: "fractional_reps"
├── performance_outcome_raw: "1 Fail"
└── notes_raw: "1.5 Push Press"
```

**Veredicto**: ✅ Capturado fielmente sin forzar a enteros.

## Ejemplos Negativos (Qué NO hacer)

### Error 1: Granularidad forzada

**NO hacer esto**:
```
Complejo "Dead Cleans + Jerks + OHS + Windmills"
├── Separar en 4 ejercicios
├── Inventar reps para cada uno
└── Perder que es un complejo continuo
```

**Hacer esto**:
```
Subbloque E (complex)
├── exercise_name_raw: "Dead Cleans + Jerks + OHS + Windmills"
├── count_raw: "8 total reps"
└── movement_pattern: "complex_mixed"
```

### Error 2: Canónico sobre raw

**NO hacer esto**:
```
Texto: "Gunslingers"
exercise_name_raw: NULL
exercise_name_canonical: "Gunslinger"  -- ¿De dónde salió esto?
```

**Hacer esto**:
```
Texto: "Gunslingers"
exercise_name_raw: "Gunslingers"
exercise_name_canonical: NULL  -- hasta verificar en diccionario
confidence: "medium"
```

### Error 3: Destruir estructura mixta

**NO hacer esto**:
```
Accessory: "34 total reps + 7:32 minutes total"
└── Forzar todo a "reps" o todo a "time"
```

**Hacer esto**:
```
Bloque B2: Accessory (block_type: 'mixed')
├── Subbloque 1: Ab Rollout (count_type: 'total_reps', 34)
└── Subbloque 2: Assault Bike (count_type: 'time_duration', 7:32)
```

## Checklist de Extracción

Antes de marcar una sesión como `completa`:

- [ ] ¿Corté la cola no entrenable (Daily Bread)?
- [ ] ¿Registré todos los campos obligatorios de sesión?
- [ ] ¿Identifiqué todos los bloques visibles?
- [ ] ¿No inventé ejercicios que no están en el texto?
- [ ] ¿Guardé el raw en todos los campos correspondientes?
- [ ] ¿Asigné confidence level honesto?
- [ ] ¿Marqué outcomes (Fail, PR) explícitamente?
- [ ] ¿No forzé granularidad donde no hay?

## Decisión de Granularidad: Matriz Rápida

| Situación | Nivel | Justificación |
|-----------|-------|---------------|
| Encabezado con fecha + tipo | Sesión | Punto de entrada |
| Block A / Accessory / Block B | Bloque | Unidad estructural |
| A: / B: / C: dentro de Block B | Subbloque | Organización interna |
| Movimiento único, nombre claro | Ejercicio | Atómico |
| Complejo continuo sin soltar carga | Subbloque/Bloque | Estímulo integrado |
| "2.5 reps", "1 Fail" | Outcome | Métrica de performance |
| Mezcla reps + tiempo | Bloque mixed | No forzar unificación |
| "Daily Bread" | non_training_tail | Fuera del dataset |
