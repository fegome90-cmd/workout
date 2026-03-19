# Aproximaciones para el CLI de Generación de Sesiones

**Fecha:** 2026-03-19
**Estado:** Análisis de arquitectura (sin implementación)

---

## Preguntas clave que cada approach resuelve diferente

| Pregunta | Impacto |
|----------|---------|
| ¿Dónde vive la lógica de selección de ejercicios? | Mantenibilidad, extensibilidad |
| ¿Cómo se ensambla la sesión? | Flexibilidad vs simplicidad |
| ¿Cómo se organiza el output? | Navegación, trazabilidad |
| ¿Cómo funciona la personalización diaria? | UX del usuario final |
| ¿Qué rol juega el LLM? | Autonomía vs control |

---

## APPROACH 1: Rule Engine (Código imperativo)

### Concepto

La lógica de selección vive en código Python. Reglas explícitas filtran ejercicios por foco + sección + objetivo. Determinístico, testeable, predecible.

### Arquitectura

```
scripts/cli/
├── catalog/
│   ├── exercises.py          # Catálogo de ejercicios (dataclasses)
│   ├── sections.py           # Reglas de sección (qué patrones van donde)
│   └── focus.py              # Reglas de foco (qué cadenas/patrones por foco)
├── engine/
│   ├── selector.py           # Motor de selección (filtra catálogo por reglas)
│   ├── assembler.py          # Ensambla sesión desde secciones
│   └── cycles.py             # Generador de micro/meso/macro ciclos
├── output/
│   ├── markdown.py           # Render markdown simple
│   ├── obsidian.py           # Render Obsidian vault
│   └── filesystem.py         # Organización de carpetas
└── main.py                   # Entry point Typer
```

### Flujo

```
kb session create --focus lower_posterior --objective strength --cycle 1

1. main.py parsea argumentos
2. selector.py filtra catálogo:
   - focus=lower_posterior → patterns={hinge, carry, rotation}, chains={SBL, SPL, LL}
   - section=warmup → fixed exercises + variable by focus
   - section=conditioning → patterns × objective (strength = high load, low reps)
   - section=target → highest load exercises matching focus
3. assembler.py construye sesión con 6 secciones
4. filesystem.py escribe:
   cycles/meso-1/micro-1/session-1-lower-posterior.md
5. markdown.py/obsidian.py renderiza contenido
```

### Ejemplo de regla

```python
# catalog/sections.py
SECTION_RULES = {
    "warmup": {
        "fixed": ["shoulder_rotation", "dead_hang", "mcgill_curl_up", "mcgill_side_plank", "mcgill_bird_dog"],
        "variable": lambda focus: WARMUP_VARIABLES[focus],
        "intensity": "rpe_2_3",
        "duration_min": (5, 10),
    },
    "conditioning": {
        "patterns": lambda focus: FOCUS_PATTERNS[focus],
        "count": (4, 5),
        "rounds": lambda obj: {"strength": 5, "endurance": 6, "cardio": 7}[obj],
        "intensity": lambda obj: CONDITIONING_INTENSITY[obj],
        "load_pct": lambda obj: CONDITIONING_LOAD[obj],
    },
    "target": {
        "patterns": lambda focus: FOCUS_PATTERNS[focus],
        "category": "grind",  # fuerza = grind
        "count": 2,
        "rounds": (4, 5),
        "intensity": "rpe_7_9",
    },
}

# catalog/focus.py
FOCUS_PATTERNS = {
    "lower_posterior": ["hinge", "carry", "rotation"],
    "lower_anterior": ["squat", "lunge", "push"],
    "upper_push": ["push", "press"],
    "upper_pull": ["pull", "row", "clean"],
    "full_body": ["hinge", "squat", "push", "pull", "carry", "rotation"],
}

FOCUS_CHAINS = {
    "lower_posterior": ["SBL", "SPL", "LL", "BFL"],
    "lower_anterior": ["SFL", "FFL"],
    "upper_push": ["SFL", "AL_front"],
    "upper_pull": ["SBL", "AL_back", "BFL"],
    "full_body": ["SBL", "SFL", "LL", "SPL", "DFL", "BFL", "FFL"],
}
```

### CLI

```bash
# Sesión individual
kb session create --focus lower_posterior --objective strength --weights 20/24/32

# Microciclo (semana)
kb week generate --macro "improve leg push" --meso practice

# Macrociclo completo
kb cycle generate --goal "overhead stability" --weeks 12 --output ~/training/

# Personalización diaria
kb session adjust --rpe 6 --swap "snatch→swing" --reduce-sets 1
```

### Output filesystem

```
~/training/
├── cycle-001-overhead-stability/
│   ├── macro-goal.md                    # Objetivo macro, duración, focos
│   ├── meso-01-practice/
│   │   ├── meso-plan.md                 # Semanas 1-2, RPE 6, volumen medio
│   │   ├── micro-01/
│   │   │   ├── day-01-lower-posterior.md
│   │   │   ├── day-02-upper-push.md
│   │   │   ├── day-03-lower-anterior.md
│   │   │   └── day-04-upper-pull.md
│   │   ├── micro-02/
│   │   │   └── ...
│   ├── meso-02-strength/
│   │   └── ...
│   └── meso-03-deload/
│       └── ...
```

### Pros
- ✅ Determinístico, testeable (pytest)
- ✅ Fácil de debuggear
- ✅ Rendimiento instantáneo
- ✅ No depende de servicios externos

### Contras
- ❌ Rigido — agregar ejercicios requiere código
- ❌ Reglas complejas = código complejo
- ❌ Personalización limitada a parámetros predefinidos
- ❌ No aprovecha el LLM para decisiones ambiguas

---

## APPROACH 2: Config-Driven (YAML/JSON)

### Concepto

Todo vive en archivos de configuración. El catálogo de ejercicios, las reglas de sección, los templates de sesión. El CLI lee configs y renderiza. Extender = agregar archivos, no código.

### Arquitectura

```
scripts/cli/
├── config/
│   ├── exercises.yaml         # Catálogo completo con triple clasificación
│   ├── focus.yaml             # Definición de focos (cadenas, patrones)
│   ├── sections.yaml          # Reglas de sección
│   ├── objectives.yaml        # Configuración por objetivo (fuerza, cardio, etc)
│   └── cycles.yaml            # Templates de ciclos
├── templates/
│   ├── session.md.j2          # Template Jinja2 para markdown
│   ├── session-obsidian.md.j2 # Template Obsidian vault
│   └── cycle.md.j2            # Template para ciclo completo
├── engine/
│   ├── loader.py              # Carga y valida configs
│   ├── resolver.py            # Resuelve referencias entre configs
│   └── renderer.py            # Renderiza templates con datos
└── main.py
```

### Ejemplo de config

```yaml
# config/exercises.yaml
exercises:
  double_swing:
    name: "Double Swing"
    plane: [sagittal]
    chains: [SBL]
    pattern: hinge
    category: ballistic
    implement: kb_double
    load_source: pair_weight
    tags: [posterior, power, conditioning]

  windmill:
    name: "Windmill"
    plane: [transverse, frontal]
    chains: [LL, SPL]
    pattern: rotation
    category: grind
    implement: kb_single
    load_source: single_weight
    tags: [lateral, mobility, stability]

  # ... 30+ ejercicios

# config/focus.yaml
focus:
  lower_posterior:
    label: "Tren inferior posterior"
    chains: [SBL, SPL, LL, BFL]
    patterns: [hinge, carry, rotation]
    planes: [sagittal, transverse, frontal]
    warmup_variable: [hip_hinge_drill, dead_stop_swing_light]

  lower_anterior:
    label: "Tren inferior anterior"
    chains: [SFL, FFL]
    patterns: [squat, lunge, push]
    planes: [sagittal, frontal]
    warmup_variable: [prying_goblet_squat, ankle_mobility]

# config/sections.yaml
sections:
  warmup:
    fixed:
      - shoulder_rotation
      - dead_hang
      - mcgill_curl_up
      - mcgill_side_plank
      - mcgill_bird_dog
    variable: "{{ focus.warmup_variable }}"
    duration: [5, 10]
    intensity: [2, 3]

  conditioning:
    filter: "pattern in {{ focus.patterns }} and chain in {{ focus.chains }}"
    count: [4, 5]
    rounds: "{{ objectives[objective].conditioning_rounds }}"
    load: "{{ objectives[objective].conditioning_load }}"

  target:
    filter: "pattern in {{ focus.patterns }} and category == 'grind'"
    count: 2
    rounds: [4, 5]
    intensity: [7, 9]

# config/objectives.yaml
objectives:
  strength:
    conditioning_rounds: 5
    conditioning_load: 0.75    # 75% del peso disponible
    conditioning_reps: [5, 8]
    target_reps: [3, 6]
    finisher_format: "ladder"

  endurance:
    conditioning_rounds: 6
    conditioning_load: 0.55
    conditioning_reps: [10, 15]
    target_reps: [8, 12]
    finisher_format: "emom"
```

### Flujo

```
kb session create --focus lower_posterior --objective strength

1. loader.py carga exercises.yaml, focus.yaml, sections.yaml, objectives.yaml
2. resolver.py resuelve referencias:
   - focus=lower_posterior → patterns=[hinge,carry,rotation], chains=[SBL,SPL,LL,BFL]
   - objective=strength → conditioning_rounds=5, load=0.75
3. Para cada sección, filtra exercises.yaml por las reglas
4. renderer.py pasa datos a Jinja2 template
5. Escribe archivo markdown
```

### CLI (igual que Approach 1)

```bash
kb session create --focus lower_posterior --objective strength
kb week generate --macro "improve leg push" --meso practice
kb cycle generate --goal "overhead stability" --weeks 12
kb config validate                    # Valida que configs sean consistentes
kb config exercises --focus lower_posterior  # Lista ejercicios válidos para un foco
```

### Pros
- ✅ Extender = agregar YAML, no código
- ✅ Separación clara: datos vs lógica
- ✅ Fácil de versionar (git diff legible)
- ✅ Usuarios avanzados pueden editar configs
- ✅ Templates Jinja2 flexibles para output

### Contras
- ❌ YAML verbose, propenso a errores de sintaxis
- ❌ Lógica compleja difícil de expresar en YAML
- ❌ Resolver referencias cruzadas puede ser frágil
- ❌ Testing más difícil (configs vs código)
- ❌ Sin lógica condicional rica (Jinja2 ayuda pero no resuelve todo)

---

## APPROACH 3: LLM-Orchestrated

### Concepto

El CLI proporciona contexto estructurado al LLM. El LLM selecciona ejercicios, decide intensidad, personaliza. El CLI valida el output y renderiza. El LLM tiene autonomía dentro de las reglas del framework.

### Arquitectura

```
scripts/cli/
├── context/
│   ├── catalog.py             # Prepara catálogo como contexto para LLM
│   ├── rules.py               # Prepara reglas como constraints
│   └── history.py             # Historial de sesiones previas
├── llm/
│   ├── prompt_builder.py      # Construye prompt con catálogo + reglas + request
│   ├── session_generator.py   # Invoca LLM, parsea response
│   └── validator.py           # Valida output del LLM contra reglas
├── output/
│   ├── markdown.py
│   ├── obsidian.py
│   └── filesystem.py
└── main.py
```

### Prompt template

```python
SESSION_GENERATION_PROMPT = """
Eres un generador de sesiones de kettlebell. Sigue ESTRICTAMENTE las reglas.

## CATÁLOGO DE EJERCICIOS
{exercise_catalog}

## REGLAS DE SECCIÓN
{section_rules}

## REGLAS DE FOCO
{focus_rules}

## SOLICITUD DEL USUARIO
- Foco: {focus}
- Objetivo: {objective}
- Pesos disponibles: pair={pair}kg, single={single}kg, heavy={heavy}kg
- Preferencias: {user_preferences}
- Estado de hoy: {daily_state}

## FORMATO DE RESPUESTA (JSON)
{{
  "warmup": {{
    "fixed": [...],  // SIEMPRE los 5 ejercicios fijos
    "variable": [...],  // 1-2 ejercicios según foco
    "notes": "..."
  }},
  "pre_conditioning": {{
    "exercises": [...],
    "rounds": N,
    "rest_seconds": N
  }},
  "conditioning": {{
    "exercises": [...],
    "rounds": N,
    "rest_seconds": N,
    "load_multiplier": 0.75  // porcentaje del peso disponible
  }},
  "target": {{
    "exercises": [...],
    "rounds": N,
    "rest_seconds": N
  }},
  "accessory": {{
    "exercises": [...],
    "rounds": N,
    "rest_seconds": N
  }},
  "finisher": {{
    "format": "emom|ladder|amrap",
    "exercises": [...],
    "duration_minutes": N
  }},
  "rationale": "Por qué elegí estos ejercicios y esta estructura"
}}

REGLAS CRÍTICAS:
1. Warmup SIEMPRE incluye: shoulder_rotation, dead_hang, mcgill_curl_up, mcgill_side_plank, mcgill_bird_dog
2. Todos los ejercicios deben existir en el catálogo
3. Conditioning y Target deben reflejar el foco ({focus})
4. La carga debe ser coherente con el objetivo ({objective})
5. Finisher SIEMPRE refuerza el tema del día
"""
```

### Flujo

```
kb session create --focus lower_posterior --objective strength --state "piernas cansadas"

1. catalog.py prepara exercises.json como contexto
2. rules.py prepara section_rules.json y focus_rules.json
3. history.py agrega sesiones previas (para no repetir)
4. prompt_builder.py construye prompt completo
5. session_generator.py invoca LLM (Claude/GPT/local)
6. LLM devuelve JSON con sesión completa
7. validator.py verifica:
   - Ejercicios existen en catálogo
   - Warmup tiene los 5 fijos
   - Patrones/cadenas coinciden con foco
   - Carga es coherente con objetivo
8. Si validación pasa → renderiza
9. Si validación falla → reintenta con feedback
```

### CLI

```bash
kb session create --focus lower_posterior --objective strength
kb session create --focus lower_posterior --state "poca energía, piernas cansadas"
kb session create --focus upper_push --objective endurance --prefer "no dips"
kb week generate --macro "improve leg push" --notes "lesión de rodilla derecha"
kb session explain  # Explica por qué el LLM eligió estos ejercicios
```

### Personalización

```bash
# El usuario describe su estado y el LLM adapta
kb session create --focus lower_posterior --state "me siento fuerte hoy, quiero intentar algo pesado"
# → LLM sube carga en target, agrega snatch pesado

kb session create --focus lower_posterior --state "dormí mal, hombro derecho tenso"
# → LLM baja carga, evita overhead, agrega movilidad de hombro en warmup
```

### Pros
- ✅ Máxima flexibilidad y personalización
- ✅ Maneja casos ambiguos ("lesión de rodilla", "poca energía")
- ✅ Genera explicaciones/rationale
- ✅ Puede innovar (combinaciones no predefinidas)
- ✅ Mejora con el tiempo (feedback loop)

### Contras
- ❌ Latencia (segundos por generación)
- ❌ Costo (tokens por sesión)
- ❌ No determinístico (misma input ≠ misma output)
- ❌ Requiere validación estricta del output
- ❌ Dependencia de servicio externo (API)
- ❌ Difícil de testear exhaustivamente

---

## APPROACH 4: Hybrid (Config + Rules + LLM)

### Concepto

Combina los 3 approaches. Config define el catálogo y las reglas base. Código implementa el motor de selección determinístico. LLM se invoca solo para personalización y casos edge.

### Arquitectura

```
scripts/cli/
├── config/
│   ├── exercises.yaml         # Catálogo (Approach 2)
│   ├── focus.yaml
│   ├── sections.yaml
│   └── objectives.yaml
├── engine/
│   ├── selector.py            # Motor determinístico (Approach 1)
│   ├── assembler.py
│   ├── cycles.py
│   └── personalizer.py        # LLM para personalización (Approach 3)
├── llm/
│   ├── prompt_builder.py
│   ├── session_adjuster.py    # Ajusta sesión existente con LLM
│   └── validator.py
├── output/
│   ├── markdown.py
│   ├── obsidian.py
│   └── filesystem.py
└── main.py
```

### Flujo

```
FASE 1 — Generación base (determinístico):
  selector.py genera sesión siguiendo reglas de configs
  → Sesión válida, predecible, testeable

FASE 2 — Personalización (LLM, opcional):
  Si el usuario provee --state o --prefer:
    personalizer.py envía sesión base + preferencias al LLM
    LLM sugiere ajustes (swap ejercicios, cambiar carga, etc)
    validator.py verifica que ajustes sean válidos
    → Sesión personalizada sobre base sólida

FASE 3 — Renderizado:
  markdown.py / obsidian.py renderiza
  filesystem.py organiza en carpetas
```

### CLI

```bash
# Generación base (sin LLM)
kb session create --focus lower_posterior --objective strength

# Con personalización (usa LLM)
kb session create --focus lower_posterior --objective strength --state "piernas cansadas"

# Ver qué cambiaría el LLM sin aplicar
kb session create --focus lower_posterior --objective strength --state "poca energía" --dry-run

# Ciclo completo (determinístico)
kb cycle generate --goal "overhead stability" --weeks 12

# Ajustar una sesión existente
kb session adjust --file session.md --state "hoy me siento mejor"
```

### Ejemplo de personalización

```python
# engine/personalizer.py
def personalize_session(base_session: dict, user_state: str) -> dict:
    """Ajusta una sesión generada según el estado del usuario."""
    
    prompt = f"""
    Tengo esta sesión generada por reglas:
    {json.dumps(base_session, indent=2)}
    
    El usuario dice: "{user_state}"
    
    Sugiere ajustes MÍNIMOS para adaptar la sesión.
    Solo puedes:
    1. Cambiar carga (subir/bajar peso)
    2. Cambiar reps (más/menos)
    3. Swappear ejercicios por alternativas del mismo patrón
    4. Cambiar formato del finisher
    5. Agregar/quitar sets
    
    NO puedes:
    - Cambiar la estructura de secciones
    - Eliminar warmup fijo
    - Cambiar el foco del día
    - Agregar ejercicios fuera del catálogo
    
    Responde en JSON con los ajustes.
    """
    
    adjustments = llm.generate(prompt)
    validated = validate_adjustments(base_session, adjustments)
    return apply_adjustments(base_session, validated)
```

### Pros
- ✅ Base determinística = testeable, predecible
- ✅ LLM solo para lo que hace bien (personalización)
- ✅ Sin LLM = funciona igual (degraded mode)
- ✅ Costo controlado (LLM solo cuando se pide)
- ✅ Config para extensibilidad, código para lógica compleja

### Contras
- ❌ Más complejo de implementar
- ❌ Dos sistemas que mantener (config + LLM)
- ❌ Transición entre modo determinístico y LLM puede ser confusa

---

## COMPARATIVA

| Criterio | 1. Rule Engine | 2. Config-Driven | 3. LLM-Orchestrated | 4. Hybrid |
|----------|---------------|------------------|--------------------|-----------| 
| **Determinismo** | ✅ Total | ✅ Total | ❌ No | ✅ Base + ⚠️ LLM opcional |
| **Extensibilidad** | ❌ Código | ✅ YAML | ✅ Catálogo | ✅ Config |
| **Personalización** | ⚠️ Parámetros | ⚠️ Parámetros | ✅ Máxima | ✅ Máxima |
| **Performance** | ✅ Instantáneo | ✅ Instantáneo | ❌ Latencia | ✅ Base / ⚠️ LLM |
| **Costo** | ✅ Gratis | ✅ Gratis | ❌ Tokens | ✅ Base / ⚠️ LLM |
| **Testeabilidad** | ✅ Fácil | ⚠️ Media | ❌ Difícil | ✅ Base / ⚠️ LLM |
| **Mantenimiento** | ⚠️ Código crece | ✅ Archivos | ⚠️ Prompts | ⚠️ Dual |
| **Offline** | ✅ Sí | ✅ Sí | ❌ No | ✅ Sin LLM |
| **Complejidad impl.** | 🟡 Media | 🟡 Media | 🔴 Alta | 🔴 Alta |

---

## RECOMENDACIÓN

**Approach 4: Hybrid** es el más equilibrado para este caso:

1. **Fase 1 (ahora):** Implementar Approach 2 (Config-Driven) como base
   - Catálogo en YAML con triple clasificación
   - Reglas de sección en YAML
   - Motor de selección determinístico en código
   - Genera sesiones válidas sin LLM

2. **Fase 2 (después):** Agregar LLM para personalización
   - El usuario describe su estado
   - LLM ajusta la sesión base
   - Validación estricta del output
   - Modo offline funciona sin LLM

3. **Fase 3 (futuro):** LLM genera ciclos completos
   - Macro objetivo → LLM sugiere meso/micro
   - Motor determinístico genera cada sesión
   - LLM revisa coherencia del ciclo

### Orden de implementación sugerido

```
1. Catálogo de ejercicios en YAML (exercises.yaml)
2. Definición de focos (focus.yaml)
3. Reglas de sección (sections.yaml)
4. Motor de selección (selector.py)
5. Ensamblador de sesión (assembler.py)
6. Organización de filesystem (filesystem.py)
7. Templates de output (markdown.j2)
8. Ciclos micro/meso/macro (cycles.py)
9. Integración LLM (personalizer.py) ← último
```

---

## PREGUNTAS PARA DECIDIR

1. ¿Quieres empezar por el catálogo YAML o por el motor de reglas?
2. ¿El output debe ser markdown simple, Obsidian, o ambos?
3. ¿Quieres soporte para LLM desde el día 1 o lo agregamos después?
4. ¿El filesystem debe ser local (~/training/) o dentro del repo?
