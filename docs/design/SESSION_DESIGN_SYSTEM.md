# Sistema de Diseño de Sesiones — Kettlebell

**Fecha:** 2026-03-19
**Estado:** Scope & Exploration (sin cambios de código)
**Propósito:** Definir la arquitectura completa para generar sesiones personalizadas basadas en movimiento, cadenas fasciales y ciclos macro→micro.

---

## 1. CLASIFICACIÓN TRIPLE DE EJERCICIO

Cada ejercicio se clasifica por 3 dimensiones independientes:

### 1.1 Plano de Movimiento (Movement Plane)

Fuente: Kinesiología estándar, NSCA Essentials 4th ed.

| Plano | Eje | Dirección | Ejemplos KB |
|-------|-----|-----------|-------------|
| **Sagital** | Frontal (mediolateral) | Flexión/Extensión, adelante/atrás | Swing, Press, Goblet Squat, Clean, Snatch, Deadlift |
| **Frontal** | Sagital (anteroposterior) | Abducción/Aducción, lateral | Lateral Lunge, Side Press, Suitcase Carry, Cossack |
| **Transverso** | Vertical (longitudinal) | Rotación, interno/externo | Halo, Windmill, Russian Twist, Rotational Swing, T-Spine Rotation, Around-the-World |

**Nota sobre rotación (plano transverso):** Es el plano más subentrenado y más relevante para funcionalidad atlética. Donde ocurren lanzar, cortar, reaccionar. Los kettlebells son ideales aquí por su centro de masa desplazado que genera torque rotacional.

**Regiones donde la rotación es crítica:**
- **Core:** Oblicuos, transverso abdominal, multifidos
- **Torax/T-spine:** Movilidad rotacional torácica (limitada en sedentarios)
- **Cadera:** Rotación interna/externa bajo carga

### 1.2 Cadena Fascial (Myofascial Chain)

Fuente: Thomas Myers, Anatomy Trains (evidencia: Wilke et al., 2016, Arch Phys Med Rehabil)

| Cadena | Estructuras principales | Función | Ejemplos KB |
|--------|------------------------|---------|-------------|
| **SBL** (Superficial Back Line) | Fascia plantar → gemelos → isquios → erectores | Soporte posterior, extensión | Swing, Deadlift, Snatch |
| **SFL** (Superficial Front Line) | Tibial anterior → cuádriceps → abdominales → esternón | Soporte anterior, flexión | Front Squat, Push Press |
| **LL** (Lateral Line) | Peroneos → banda IT → oblicuos → intercostales | Estabilidad lateral | Side Press, Suitcase Carry, Windmill |
| **SPL** (Spiral Line) | Romboides → serrato → oblicuos → TFL → tibial anterior | Rotación, estabilidad oblicua | Halo, Rotational Press |
| **DFL** (Deep Front Line) | Tibial posterior → piso pélvico → psoas → diafragma | Estabilidad profunda, respiración | Get-Up, core stability |
| **BFL** (Back Functional Line) | Lat contralateral → fascia toracolumbar → glúteo contralateral | Potencia posterior cruzada | Single-arm Swing, Renegade Row |
| **FFL** (Front Functional Line) | Pectoral → oblicuos contralaterales → aductores | Potencia anterior cruzada | Clean, Push Press |

**Modelo alternativo (Vleeming/Lee) — Slings miofasciales:**

| Sling | Componentes | Función |
|-------|------------|---------|
| Posterior Oblique (POS) | Lat → fascia TL → glúteo contralateral | Caminar, correr, potencia rotacional |
| Anterior Oblique (AOS) | Oblicuo externo → oblicuo interno → aductores | Rotación, flexión de tronco |
| Lateral | Glúteo medio → TFL → cuadrado lumbar contralateral | Estabilidad unipodal |
| Deep Longitudinal | Bíceps femoral → ligamento sacrotuberoso → fascia TL → erectores | Transmisión de fuerza posterior |

### 1.3 Patrón de Movimiento (Movement Pattern)

Fuente: Big 6 (Rusin/Dan John) + NSCA 8 (Tumminello) + StrongFirst (Pavel)

| Patrón | Subcategorías | Ejemplos KB | Categoría StrongFirst |
|--------|--------------|-------------|----------------------|
| **Squat** | Bilateral, unilateral | Goblet Squat, Front Squat, Lunge, Cossack | Grind |
| **Hinge** | Bilateral, unilateral | Swing, Deadlift, Snatch, RDL | Ballistic (swing/snatch), Grind (deadlift/RDL) |
| **Push** | Horizontal, vertical | Floor Press, Strict Press, Push Press | Grind (press), Ballistic (push press) |
| **Pull** | Horizontal, vertical | Row, High Pull, Pull-up | Grind (row), Ballistic (high pull) |
| **Carry** | Farmer, rack, overhead, suitcase | Farmer Carry, Rack Carry, OH Carry | Grind |
| **Rotación** | Rotacional, anti-rotacional | Halo, Windmill, Russian Twist, Rotational Swing | Grind (windmill), Ballistic (rotational swing) |

**Nota:** StrongFirst clasifica en 2 categorías (Ballistics vs Grinds) que se superponen con los patrones. Un Swing es Ballistic + Hinge. Un Press es Grind + Push.

### 1.4 Etiqueta completa de ejercicio

```
Ejercicio: Windmill
  Plano:    transverso + frontal
  Cadena:   LL + SPL (lateral + espiral)
  Patrón:   rotación + hinge
  Categoría: Grind
  Implemento: KB single (overhead)
```

```
Ejercicio: Double Swing
  Plano:    sagital
  Cadena:   SBL (superficial back)
  Patrón:   hinge
  Categoría: Ballistic
  Implemento: KB double
```

---

## 2. SECCIONES UNIVERSALES DE SESIÓN

Toda sesión tiene 5 secciones. Cada sección tiene identidad fija, contenido variable según foco.

### 2.1 WARMUP — Movilidad y Activación Articular

**Identidad:** Preparación del sistema. Movilidad articular, activación neural, sin fatiga significativa.

**Duración:** 5-10 minutos
**Intensidad:** RPE 2-3
**Objetivo:** Rango articular completo, activación de estabilizadores, preparación mental

**Ejercicios fijos (siempre presentes):**

| Ejercicio | Orden | Propósito | Cadena/Plano |
|-----------|-------|-----------|--------------|
| **Shoulder Rotation** (pass-through, band, o KB halo ligero) | 1 | Movilidad escapular y glenohumeral | AL (arm lines) / transverso |
| **Dead Hang** (barra) | 2 | Descompresión espinal, activación de grip y dorsal | SBL / sagital |
| **McGill Curl-Up** | 3 | Activación anterior core sin flexión espinal | SFL / sagital |
| **McGill Side Plank** | 4 | Activación lateral core (oblicuos, QL) | LL / frontal |
| **McGill Bird Dog** | 5 | Activación posterior core + control motor | SBL + BFL / sagital |

**Ejercicios variables (según foco del día):**

| Foco | Ejercicio adicional | Cadena |
|------|-------------------|--------|
| lower_anterior | Prying Goblet Squat ligero (16kg) | SFL + SBL |
| lower_posterior | Hip hinge drill BW + dead-stop swing 16kg | SBL |
| upper_push | Band pull-apart + wall slide | SBL + AL |
| upper_pull | Scap pull-up + thoracic extension | SBL |
| full_body | 90/90 hip flow + t-spine rotation | SPL + LL |

**Reglas:**
- NUNCA fatigar en warmup
- Activar, no fatigar
- El dead hang y McGill Big 3 son inamovibles
- El ejercicio variable prepara la cadena dominante del día

### 2.2 PRE-CONDITIONING — Aumento de FR (Frecuencia Respiratoria)

**Identidad:** Transición entre warmup y conditioning. Aumentar temperatura corporal y FR con carga menor.

**Duración:** 3-5 minutos
**Intensidad:** RPE 4-5
**Carga:** 50-60% del conditioning
**Patrón:** Mismo patrón que conditioning pero más ligero

**Ejemplo (día de fuerza, lower_posterior):**
```
3 rondas, descanso 60s:
  - 8 Swings 2x16kg (ligero vs 2x24kg del conditioning)
  - 6 Goblet Squat 16kg
```

**Reglas:**
- Misma estructura que conditioning pero con peso menor
- Sirve para calibrar técnica antes de cargar
- Aumenta FR sin generar fatiga metabólica significativa

### 2.3 CONDITIONING — Volumen Base

**Identidad:** Circuito de compuestos que genera el volumen de trabajo principal. Alta reps, patrones dominantes del día.

**Duración:** 10-15 minutos
**Intensidad:** Variable según objetivo de sesión

| Objetivo de sesión | Intensidad conditioning | Reps | Carga |
|-------------------|------------------------|------|-------|
| **Fuerza** | RPE 5-6 (submáximo) | 5-8 | 70-80% 1RM |
| **Resistencia fuerza** | RPE 6-7 | 8-12 | 60-70% |
| **Capacidad trabajo** | RPE 7-8 | 10-15 | 50-65% |
| **Cardiovascular** | RPE 8-9 | 15-20+ | 40-55% |

**Estructura:** 4-5 ejercicios × rondas (típicamente 5 rondas)

**Ejemplo (lower_posterior, fuerza):**
```
5 rondas, descanso 90s:
  - 5 Double Swing 2x24kg        [hinge / sagital / SBL]
  - 5 Double Clean 2x24kg        [hinge-pull / sagital / SBL+BFL]
  - 20m Suitcase Carry 32kg      [carry / frontal / LL]
```

**Reglas:**
- Todos los ejercicios del conditioning refuerzan la cadena del día
- La carga varía según el objetivo de la sesión (fuerza = más carga, conditioning = más reps)
- Patrones compuestos, no aislamiento
- El volumen total se calcula: reps × sets × peso

### 2.4 TARGET — Estímulo Principal

**Identidad:** El trabajo más intenso de la sesión. Carga pesada, patrón dominante, RPE más alto.

**Duración:** 10-15 minutos
**Intensidad:** RPE 7-9 (segundo más alto después del finisher)
**Carga:** 80-100% del trabajo pesado del día
**Reps:** 3-6 (fuerza) o 6-10 (hipertrofia)

**Estructura:** 2 ejercicios principales × 4-5 rondas

**Ejemplo (lower_posterior, fuerza):**
```
4-5 rondas, descanso 120s:
  - 5 Double Snatch 2x24kg       [hinge / sagital / SBL]
  - 5 Single-leg RDL 24kg        [hinge / sagital+frontal / SBL+LL]
```

**Reglas:**
- Ejercicios con mayor demanda neural van aquí
- Carga más pesada de la sesión
- Más descanso entre rondas
- Técnica impecable — si la técnica falla, bajar carga

### 2.5 ACCESSORY — Complementario

**Identidad:** Trabajo que complementa el target, refuerza cadena opuesta o trabaja puntos débiles.

**Duración:** 5-8 minutos
**Intensidad:** RPE 5-7
**Carga:** 50-70% del target
**Reps:** 8-12 o esquemas variables

**Estructura:** 1-2 ejercicios × 2-3 rondas

**Lógica de selección:**
- Si el target es push → accessory es pull
- Si el target es hinge → accessory trabaja estabilidad unipodal o rotación
- Si el target es bilateral → accessory es unilateral
- Siempre incluir algo de la cadena lateral o rotación

**Ejemplo (lower_posterior):**
```
3 rondas, descanso 60s:
  - 8 Ring Row                      [pull / sagital / SBL]
  - 6/side Windmill 16kg            [rotación / transverso+frontal / LL+SPL]
```

### 2.6 FINISHER — Cierre Metabólico

**Identidad:** Alta densidad, poco descanso, intensidad máxima relativa. Refuerza el tema del día.

**Duración:** 4-6 minutos
**Intensidad:** RPE 8-9 (máxima de la sesión)
**Formato:** EMOM, AMRAP, ladders, complexes

**Ejemplo (lower_posterior):**
```
EMOM 6 min:
  - min impar: 15 Double Swing 2x24kg
  - min par: 8 Goblet Squat 32kg
```

**Reglas:**
- SIEMPRE refuerza la cadena del día (nunca aleatorio)
- Formato de densidad, no de carga máxima
- Si la técnica falla por fatiga → parar
- Duración fija, no por rondas

---

## 3. MACRO → MICRO: DE OBJETIVO A SESIÓN

### 3.1 Jerarquía

```
MACRO (objetivo global, 12-16 semanas)
  │  Ejemplo: "Mejorar empuje de piernas"
  │
  ├── MESO (bloque de adaptación, 3-4 semanas)
  │     Sem 1-2: Practice (técnica, RPE 6)
  │     Sem 3:   Strength (carga, RPE 7-8)
  │     Sem 4:   Deload (recuperación, RPE 5)
  │
  └── MICRO (semana, 4 sesiones)
        Día 1: lower_anterior (squat focus)
        Día 2: upper_push (press focus)
        Día 3: lower_posterior (hinge focus)
        Día 4: upper_pull (pull focus)
```

### 3.2 Del Macro al Micro: 4 Ejes de Decisión

Cada micro-sesión se define por 4 ejes:

| Eje | Opciones | Pregunta que responde |
|-----|----------|----------------------|
| **Cadena** | anterior / posterior / lateral / integrada | ¿Qué línea corporal se sesga? |
| **Contracción** | fuerza absoluta / fuerza-velocidad / velocidad-fuerza / hipertrofia / resistencia | ¿Qué cualidad se desarrolla? |
| **Rango articular** | corto / medio / largo / extremo | ¿En qué rango se trabaja? |
| **TUT** (Time Under Tension) | explosivo / estándar / tempo / isométrico | ¿A qué velocidad? |

**Ejemplo de descomposición:**

Macro: "Mejorar empuje de piernas"

Micro 1 (Día 1):
- Cadena: anterior
- Contracción: fuerza absoluta
- Rango: medio
- TUT: estándar
→ Front Squat pesado, Push Press, Goblet Squat tempo

Micro 2 (Día 3):
- Cadena: posterior
- Contracción: fuerza-velocidad
- Rango: largo
- TUT: explosivo
→ Double Snatch, Swing pesado, Single-leg RDL

### 3.3 Personalización Diaria vs Plan Semanal

**Fijo por el plan semanal:**
- Patrón de movimiento del día (squat/hinge/push/pull)
- Cadena de énfasis
- Tipo de contracción
- Estructura de sesión (warmup → conditioning → target → accessory → finisher)

**Personalizable por el usuario cada día:**
- Selección de ejercicios (dentro del patrón)
- Carga (vía RPE)
- Sets (vía RPE stop — parar cuando RPE supere objetivo + 1)
- Reps (dentro del rango del RPE)
- Descansos
- Elección de accessory

**El LLM sigue la pauta completa:**
```
Usuario: "Hoy me siento con poca energía, piernas cansadas"

LLM: "Entendido. Mantengo el plan de lower_posterior (hinge focus)
      pero ajusto:
      - Conditioning: bajo carga a 2x20kg, mantengo reps
      - Target: elimino Snatch, mantengo RDL con tempo lento
      - Finisher: cambio EMOM por ladders de Swing más cortas
      - RPE objetivo: baja de 7-8 a 6-7"
```

---

## 4. FOCO POR CADENA CORPORAL

### 4.1 Definición de Focos

| Foco | Cadena dominante | Patrones principales | Plano dominante | Cadenas fasciales |
|------|-----------------|---------------------|----------------|-------------------|
| **lower_anterior** | Anterior (cuádriceps, empuje) | squat, lunge, push | sagital | SFL + FFL |
| **lower_posterior** | Posterior (isquios, glúteos, rotación) | hinge, carry, rotation | sagital + transverso | SBL + SPL + BFL |
| **upper_push** | Anterior (empuje vertical/horizontal) | press, push, dip | sagital + frontal | SFL + AL (front) |
| **upper_pull** | Posterior (tracción) | pull, row, clean | sagital | SBL + AL (back) + BFL |
| **full_body** | Integrada | snatch, C&P, complexes | todos | todas |

### 4.2 Mapeo de Ejercicios por Foco y Sección

#### lower_posterior (ejemplo completo)

| Sección | Ejercicios válidos | Cadena | Plano |
|---------|-------------------|--------|-------|
| Warmup (fijo) | Shoulder rotation, Dead hang, McGill Big 3 | todas | todos |
| Warmup (variable) | Hip hinge drill BW, Dead-stop swing 16kg | SBL | sagital |
| Pre-conditioning | Swings 2x16kg, Goblet Squat 16kg | SBL + SFL | sagital |
| Conditioning | Double Swing, Double Clean, Suitcase Carry | SBL + LL | sagital + frontal |
| Target | Double Snatch, Single-leg RDL, Heavy Swing | SBL + LL | sagital + frontal |
| Accessory | Ring Row, Windmill | SBL + LL + SPL | sagital + transverso |
| Finisher | Swing ladder, Goblet Squat EMOM | SBL + SFL | sagital |

#### lower_anterior

| Sección | Ejercicios válidos | Cadena | Plano |
|---------|-------------------|--------|-------|
| Warmup (variable) | Prying Goblet Squat, Ankle mobility | SFL | sagital |
| Pre-conditioning | Goblet Squat 16kg, Reverse Lunge 16kg | SFL | sagital |
| Conditioning | Double Front Squat, Double Clean, Lateral Lunge | SFL + SBL | sagital + frontal |
| Target | Heavy Front Squat, Heavy Goblet Squat, Cossack | SFL | sagital + frontal |
| Accessory | Single-leg RDL (para equilibrio posterior), T-Spine Rotation | SBL + SPL | sagital + transverso |
| Finisher | Goblet Squat AMRAP, Reverse Lunge ladders | SFL | sagital |

#### upper_push

| Sección | Ejercicios válidos | Cadena | Plano |
|---------|-------------------|--------|-------|
| Warmup (variable) | Band pull-apart, Wall slide, Scap push-up | SBL + AL | sagital |
| Pre-conditioning | Strict Press 16kg, Push-up BW | SFL + AL | sagital |
| Conditioning | Double Press, Push Press, Floor Press | SFL + AL | sagital |
| Target | Heavy Strict Press, Kneeling Press, Weighted Dip | SFL + AL | sagital + frontal |
| Accessory | Ring Row (para equilibrio pull), Halo | SBL + SPL | sagital + transverso |
| Finisher | Press ladders, Push-up EMOM | SFL + AL | sagital |

#### upper_pull

| Sección | Ejercicios válidos | Cadena | Plano |
|---------|-------------------|--------|-------|
| Warmup (variable) | Scap pull-up, Thoracic extension, Band face pull | SBL + AL | sagital |
| Pre-conditioning | Ring Row BW, High Pull 16kg | SBL + AL | sagital |
| Conditioning | Double Clean, High Pull, Renegade Row | SBL + BFL | sagital |
| Target | Weighted Pull-up, Heavy Row, Double Clean pesado | SBL + AL | sagital |
| Accessory | Strict Press (para equilibrio push), Windmill | SFL + LL | sagital + transverso |
| Finisher | Row ladders, Clean EMOM | SBL + BFL | sagital |

---

## 5. MOTOR DE SELECCIÓN

### 5.1 Reglas de Selección

Dado un foco + sección, el motor selecciona ejercicios válidos:

```
INPUT:
  foco: lower_posterior
  sección: target
  objetivo_sesión: fuerza
  pesos: {pair: 24, single: 24, heavy: 32}

FILTER:
  1. Patrón ∈ {hinge, carry, rotation}  (patrones del foco)
  2. Cadena contiene SBL o SPL o LL     (cadenas del foco)
  3. Categoría = Grind                   (target es fuerza)
  4. Implemento disponible               (KB double o single)

OUTPUT:
  [
    {name: "Double Snatch", load: 2x24kg, reps: 5, pattern: "hinge"},
    {name: "Single-leg RDL", load: 1x24kg, reps: 5/side, pattern: "hinge"},
    {name: "Heavy Swing", load: 1x32kg, reps: 10, pattern: "hinge"},
    {name: "Windmill", load: 1x24kg, reps: 4/side, pattern: "rotation"}
  ]
```

### 5.2 Tabla de Ejercicios (Catálogo Base)

| Ejercicio | Plano | Cadena | Patrón | Categoría | Implemento | Carga típica |
|-----------|-------|--------|--------|-----------|------------|-------------|
| Double Swing | sagital | SBL | hinge | Ballistic | KB double | pair_weight |
| Double Clean | sagital | SBL+BFL | hinge-pull | Ballistic | KB double | pair_weight |
| Double Snatch | sagital | SBL | hinge | Ballistic | KB double | pair_weight |
| Double Press | sagital | SFL+AL | push | Grind | KB double | pair_weight |
| Push Press | sagital | SFL+AL | push | Ballistic | KB double | pair_weight |
| Front Squat | sagital | SFL | squat | Grind | KB double | pair_weight |
| Goblet Squat | sagital | SFL+SBL | squat | Grind | KB single | single/heavy |
| Single-leg RDL | sagital+frontal | SBL+LL | hinge | Grind | KB single | single_weight |
| Suitcase Carry | frontal | LL | carry | Grind | KB single | heavy_weight |
| Windmill | transverso+frontal | LL+SPL | rotation | Grind | KB single | single_weight |
| Halo | transverso | SPL | rotation | Grind | KB single | single_weight |
| Strict Press | sagital | SFL+AL | push | Grind | KB single | single_weight |
| Row | sagital | SBL+AL | pull | Grind | KB single | single_weight |
| High Pull | sagital | SBL+AL | pull | Ballistic | KB double | pair_weight |
| Lateral Lunge | frontal | SFL+LL | squat | Grind | KB single | single_weight |
| Cossack | frontal | SFL+LL | squat | Grind | KB single | single_weight |
| Ring Row | sagital | SBL+AL | pull | Grind | BW | BW |
| Pull-up | sagital | SBL+AL | pull | Grind | BW | BW |
| Russian Twist | transverso | SPL+LL | rotation | Grind | KB single | single_weight |
| Dead-stop Swing | sagital | SBL | hinge | Ballistic | KB single | single_weight |
| Kneeling Press | sagital | SFL+AL | push | Grind | KB single | single_weight |
| Renegade Row | sagital | SBL+BFL | pull | Grind | KB double | pair_weight |
| Reverse Lunge | sagital | SFL+SBL | squat | Grind | KB single | single_weight |
| T-Spine Rotation | transverso | SPL | rotation | Grind | KB single | light |

---

## 6. CICLOS (MICRO → MESO → MACRO)

### 6.1 Microciclo (semana)

```
Día 1: lower_posterior  (hinge focus)
Día 2: upper_push       (press focus)
Día 3: lower_anterior   (squat focus)
Día 4: upper_pull       (pull focus)
```

### 6.2 Mesociclo (3-4 semanas)

| Semana | Tipo | RPE | Volumen | Carga | Objetivo |
|--------|------|-----|---------|-------|----------|
| 1-2 | Practice | 6 | Medio | Media | Técnica, movimientos nuevos |
| 3 | Strength | 7-8 | Bajo | Alta | Carga progresiva |
| 4 | Deload | 5 | Bajo | Baja | Recuperación |

### 6.3 Macrociclo (12-16 semanas)

```
Meso 1 (sem 1-4):   Base         → movimientos simples, práctica
Meso 2 (sem 5-8):   Strength     → carga progresiva
Meso 3 (sem 9-12):  Work Capacity → densidad, finishers más largos
Meso 4 (sem 13-16): Peak + Deload → máximo rendimiento + recuperación
```

### 6.4 Ejemplo de Macro → Micro completo

**Macro:** "Mejorar overhead stability y empuje"

```
SEMANA 1 (Practice, Meso 1):
  Día 1: lower_posterior
    Target: Double Swing 2x20kg, Single-leg RDL 20kg
    RPE: 6
  Día 2: upper_push
    Target: Strict Press 20kg, Kneeling Press 20kg
    RPE: 6
  Día 3: lower_anterior
    Target: Goblet Squat 20kg, Reverse Lunge 20kg
    RPE: 6
  Día 4: upper_pull
    Target: Ring Row, High Pull 2x20kg
    RPE: 6

SEMANA 7 (Strength, Meso 2):
  Día 1: lower_posterior
    Target: Double Snatch 2x24kg, Heavy Swing 32kg
    RPE: 7-8
  Día 2: upper_push
    Target: Strict Press 24kg, Push Press 2x24kg
    RPE: 7-8
  Día 3: lower_anterior
    Target: Double Front Squat 2x24kg, Cossack 24kg
    RPE: 7-8
  Día 4: upper_pull
    Target: Weighted Pull-up, Double Clean 2x24kg
    RPE: 7-8
```

---

## 7. RESUMEN EJECUTIVO

### Lo que este sistema resuelve

1. **Elimina ejercicios hardcodeados** → Selección dinámica por reglas
2. **Cada sección tiene identidad** → Warmup, conditioning, target, accessory, finisher
3. **Movimiento por planos y cadenas** → No por músculo aislado
4. **Macro → Micro coherente** → Objetivos globales descomponen en sesiones diarias
5. **Personalización diaria** → El usuario ajusta el plan sin romper la estructura
6. **LLM como orquestador** → Sigue la pauta, permite autoregulación

### Datos de referencia

| Framework | Autoridad | Evidencia |
|-----------|-----------|-----------|
| Planos de movimiento | NSCA Essentials 4th ed | Estándar kinesiológico |
| Cadenas fasciales | Thomas Myers (Anatomy Trains) | Wilke et al., 2016 (systematic review) |
| Patrones de movimiento | Big 6 (Rusin/John) + NSCA 8 (Tumminello) | Práctica clínica ampliamente aceptada |
| McGill Big 3 | Stuart McGill | Ghorbanpour et al., 2018 (RCT) |
| Ballistics vs Grinds | Pavel Tsatsouline (StrongFirst) | Sistema de certificación SFG |
| Periodización | Block periodization (Issurin) + Conjugate (Westside) | Literatura de periodización deportiva |

---

## PRÓXIMOS PASOS

1. **Catálogo de ejercicios:** Expandir la tabla base con todos los ejercicios del repositorio + nuevos
2. **Reglas de sección:** Formalizar qué patrones/cadenas van en cada sección
3. **Motor de selección:** Implementar el algoritmo de filtrado
4. **Generador de sesión:** Orquestar las secciones con las reglas
5. **Ciclos:** Implementar micro/meso/macro sobre el generador
6. **LLM integration:** Conectar el motor con el LLM para personalización diaria
