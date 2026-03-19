# AGENTS.md - Training Data Knowledge Base

**Proyecto:** Workout - Kettlebell Training Data Index
**Generado:** 2026-03-19
**Fuente:** Extracción de 13 PDFs de `raw_noindex/kettlebell/`
**Destino:** `/Users/felipe_gonzalez/Developer/workout/training_data/training.db`

---

## 1. Propósito

Este directorio contiene **todo el material fuente** procesado desde PDFs de kettlebell training, organizado como knowledge base para indexar en la base de datos SQLite del proyecto `training_data/`.

Un agente que trabaje aquí DEBE:
1. Leer los archivos MD de este directorio
2. Mapear datos a las tablas correspondientes en `training_data/training.db`
3. Respetar el esquema existente (constraints, CHECKs, FKs)
4. Canonicalizar nombres de ejercicios contra `exercise_dictionary`

---

## 2. Estructura del Knowledge Base

```
docs/training_data/
├── AGENTS.md                              ← ESTE ARCHIVO
├── theory/                                # Teoría de referencia
│   ├── 01-ikff-course-manual.md           # Manual IKFF (Ken Blackburn)
│   ├── 02-hartle-ch01-training-with-kettlebells.md
│   ├── 02-hartle-ch02-deadlift.md
│   ├── 02-hartle-ch03-swing.md
│   ├── 02-hartle-ch04-clean-and-press.md
│   ├── 02-hartle-ch05-get-up.md
│   ├── 02-hartle-ch06-squat.md
│   ├── 02-hartle-ch07-snatch.md
│   ├── 02-hartle-ch08-row-and-pull-up.md
│   ├── 02-hartle-ch09-carry.md
│   └── 02-hartle-ch10-mobility.md
├── exercises/                             # Base de datos de ejercicios
│   ├── EXERCISE_INDEX.md                  # ~110 ejercicios únicos, categorizados
│   └── EXERCISES_BY_MOVEMENT_PATTERN.md   # Índice cruzado por patrón motor
├── programs/                              # Programas estructurados
│   ├── 01-strength-movement-evolution-10wk.md  # I.A.H. Training (10 sem, 5d/sem)
│   ├── 02-kbomg-8-week.md                # Joe Daniels Vol 1 (8 sem, 4d/sem)
│   └── 03-kbomg2-sample-week.md          # Joe Daniels Vol 2 (muestra)
└── personal_routines/                     # Rutinas personales
    ├── 01-rutina-2d1r-sistema-puntaje.md  # 2 días on / 1 off con scoring
    ├── 02-volumen-iee-control.md          # Control de volumen con EMOM/ladders
    └── 03-rutina-88kg-178cm.md            # Rutina personalizada 88kg/178cm
```

---

## 3. Mapeo Archivos → Tablas BD

### 3.1 exercises (tabla principal)

| Fuente | Qué extraer | Notes |
|--------|-------------|-------|
| `exercises/EXERCISE_INDEX.md` | Cada `### Exercise Name` → INSERT en `exercises` | Mapear categoría: Ballistic→`ballistic`, Grind→`grind`, Accessory→`accessory`, Squat/Hinge/Pull/Carry/Core/Warmup→`conditioning` o según contexto |
| `theory/02-hartle-ch*.md` | Ejercicios mencionados con técnica | Completar campo `description` |

**Categorías en BD (CHECK constraint):**
```sql
category IN ('ballistic', 'grind', 'accessory', 'conditioning')
```

**Mapeo de categorías del knowledge base → BD:**

| Categoría EXERCISE_INDEX | Categoría BD | Criterio |
|--------------------------|-------------|----------|
| Ballistic | `ballistic` | Movimiento explosivo, hip-snap driven |
| Grind (Slow Lifts) | `grind` | Controlado, tempo lento |
| Squat Pattern | `grind` | Lento, controlado |
| Hinge Pattern (non-ballistic) | `grind` | Lento, controlado |
| Pull Pattern | `accessory` | Accesorio de tracción |
| Carry Pattern | `conditioning` | Trabajo de acondicionamiento |
| Core/Stability | `accessory` | Trabajo de soporte |
| Accessory/Isolation | `accessory` | Aislamiento |
| Warm-up/Mobility | `conditioning` | Preparación |
| Complexes/Protocols | `ballistic` o `conditioning` | Según intensidad |

### 3.2 exercise_dictionary (canonicalización)

| Fuente | Qué extraer | Notes |
|--------|-------------|-------|
| `exercises/EXERCISE_INDEX.md` | `canonical_name` = nombre, `aliases` = variantes encontradas | Formato JSON para aliases |
| `exercises/EXERCISES_BY_MOVEMENT_PATTERN.md` | `movement_pattern` para cada ejercicio | Mapear a valores del CHECK |

**Movement patterns válidos en BD:**
```sql
movement_pattern IN (
    'hinge', 'press_vertical', 'press_horizontal', 'squat', 'pull',
    'carry', 'rotation', 'core_stability', 'conditioning',
    'odd_object', 'complex_mixed', 'unknown'
)
```

**Mapeo de patrones:**

| Patrón en EXERCISES_BY_MOVEMENT_PATTERN | movement_pattern BD |
|-----------------------------------------|---------------------|
| HIP HINGE | `hinge` |
| SQUAT | `squat` |
| VERTICAL PUSH | `press_vertical` |
| HORIZONTAL PUSH | `press_horizontal` |
| VERTICAL PULL | `pull` |
| HORIZONTAL PULL | `pull` |
| LOADED CARRY | `carry` |
| CORE / ANTI-ROTATION | `core_stability` |
| FULL BODY COMPLEXES | `complex_mixed` |
| ACCESSORY / ISOLATION | según ejercicio |

**Equipment types válidos:**
```
'kettlebell_single', 'kettlebell_double', 'barbell', 'dumbbell',
'sandbag', 'bodyweight', 'rings', 'mixed', 'unknown'
```

### 3.3 training_types

| Fuente | Qué extraer | Estado actual |
|--------|-------------|---------------|
| `theory/01-ikff-course-manual.md` | Tipos de sesión de la sección Program Design | ✅ 4 tipos existentes |
| `personal_routines/02-volumen-iee-control.md` | Formatos EMOM, Ladders, Gym-style | Puede enriquecer |

**Tipos existentes en BD:**
```
1|Practice        | Focus on technique      | 120s rest
2|Strength        | Heavier weights          | 120s rest
3|Work Capacity   | Higher volume            | 90s rest
4|Daily Work      | Balanced mix             | 120s rest
```

**Tipos adicionales sugeridos por el knowledge base:**
| Nombre sugerido | Fuente | Descripción |
|----------------|--------|-------------|
| Power/Speed | Strength Evolution | Ballistic focus, medium weight |
| Active Recovery | Strength Evolution | Mobility + light movement |
| Testing | IKFF Course Manual | Test day, max effort |

### 3.4 week_templates / day_templates

| Fuente | Qué extraer | Estado |
|--------|-------------|--------|
| `programs/01-strength-movement-evolution-10wk.md` | 10 semanas × 5 días | Falta indexar |
| `programs/02-kbomg-8-week.md` | 8 semanas × 4 días | Falta indexar |
| `personal_routines/01-rutina-2d1r-sistema-puntaje.md` | Ciclo 2D-1R rotativo | Falta indexar |
| `personal_routines/03-rutina-88kg-178cm.md` | Split 2 días | Falta indexar |

**Estructura existente:**
```
week_templates: 1 entry ("Week A")
day_templates: 7 entries (1 work + 1 work + 1 rest + ... per week)
```

### 3.5 block_types / day_block_templates / block_exercise_templates

| Fuente | Qué extraer | Estado |
|--------|-------------|--------|
| `programs/01-strength-movement-evolution-10wk.md` | Mobility → Movement Prep → Strength blocks | Falta mapear |
| `programs/02-kbomg-8-week.md` | Heavy KB → Main KB → Finishers | Falta mapear |
| `personal_routines/01-rutina-2d1r-sistema-puntaje.md` | WOD1 (AMRAP) → WOD2 (EMOM) → WOD3 (Escalera) | Falta mapear |

**Block types existentes:**
```
1|A          | Block A   | Main circuit       | seq 1
2|accessory  | Accessory | Hypertrophy/support| seq 2
3|B          | Block B   | Finishers          | seq 3
```

**Block types adicionales sugeridos:**
| Code | Name | Fuente | Sequence |
|------|------|--------|----------|
| mobility | Mobility/Warm-up | All programs | 0 (primero) |
| movement_prep | Movement Prep | Strength Evolution | 0.5 |
| strength_primary | Strength Primary | Personal routines | 1.5 |
| strength_secondary | Strength Secondary | Personal routines | 2 |

### 3.6 finisher_templates

| Fuente | Qué extraer |
|--------|-------------|
| `programs/02-kbomg-8-week.md` | Finishers por día (The Extinguisher, Pump Ladder, etc.) |
| `programs/03-kbomg2-sample-week.md` | Everest Complex, Leg Lava, Tyler's W |
| `exercises/EXERCISE_INDEX.md` | Sección "Complexes / Combinations" |

---

## 4. Ejercicios Existentes vs Pendientes

### 4.1 Ya en exercises (23)

```
Swing, Half Snatch, Strict Press, Clean, Snatch, Front Squat,
Dead Clean, Push Press, Ring Dip, Ring Push-up, Ring Tricep Extension,
Ring Row, Pull-up, Chin-up, Clean & Push Press, Kneeling Press,
Goblet Squat, Clean & Press, Front Rack Reverse Lunge, Suitcase March,
Bottom-up Hold, Front Rack March, Kneeling Clean & Press
```

### 4.2 En exercise_dictionary (34 con aliases)

```
Ab Rollout, Assault Bike, Barbell Complex, Bent Press, Bottom-up Hold,
Chin-up, Clean, Clean & Press, Clean & Push Press, Front Rack March,
Front Rack Reverse Lunge, Front Squat, Goblet Squat, Gunslinger,
Half Snatch, Hang Clean & Press, Jerk, Kneeling Clean & Press,
Kneeling Press, Overhead Squat, Pull-up, Push Press, Ring Dip,
Ring Push-up, Ring Row, Ring Tricep Extension, Sandbag Carry, Snatch,
Strict Press, Suitcase March, Swing, Tiptoe Squat, Turkish Get-up, Windmill
```

### 4.3 Pendientes de indexar (~76 ejercicios nuevos)

Del `EXERCISE_INDEX.md`, estos ejercicios NO están en la BD:

**Ballistic:**
```
Alternating Hand Swings, American Swing, Dead Stop Swing,
Double KB Snatch, Double KB Swing, Half Snatch (Double) [variant],
Hike to Swing, Hike to Clean March, KB Thruster, Lightning Complex,
Somersault Squat, Staggered Stance Deadlift
```

**Grind:**
```
KB Deadlift, KB Romanian Deadlift, Single Leg RDL (Assisted),
Crossbody Deadlift, Sumo Deadlift, Dual Split Step Deadlift,
Half Kneeling Press, Sots Press, Floor Press, Bridge Floor Press,
Seated Wall Z Press, Split Squat Strict Press, KB Halo,
KB Pullover, Tate Press, KB Windmill [ya en dictionary],
Turkish Get-Up [ya en dictionary]
```

**Squat:**
```
Cossack Squat, Bulgarian Split Squat, Kang Squat,
Hack Squat (Double KB), Heels Elevated Rack Squat,
Double KB Rack Squat, Overhead Squat [ya en dictionary]
```

**Hinge:**
```
Kickstand Deadlift, Dual Reverse Lunge, KB Hip Thruster,
Front Rack Reverse Lunge Iso
```

**Pull:**
```
KB Row, KB Reverse Grip Row, Split Stance Row, Renegade Row,
Double Bent Over Row, Strict Pull-Up [ya como Pull-up],
Ring Row [ya existe], Ring Face Pull, Kneeling Upright Row
```

**Carry:**
```
Farmer's Carry, Rack Carry, Overhead Carry, Bottom-Up Carry [ya existe],
Loaded Marching, Single Arm Front Rack Marching [ya existe parcial], KB Drags
```

**Core:**
```
Plank, Side Plank, Ring Plank Hold, Ring Hollow Hold,
Ring Ab Rollout, Ab Wheel Roll-Out [ya como Ab Rollout],
Hanging Leg Raise, KB Adductor Hold, Adductor Windmill,
Push-Up [variaciones KB], Depth Pushup, Sit-Up Press
```

**Accessory:**
```
KB Bicep Curl, Lateral Raise, Chest Fly, 6 Inch Pullover,
KB Curl to Press, Half Kneeling Tricep Extension,
Hammer Curls, Rear Delt Flyes, Kneeling KB Lift, Push Through
```

---

## 5. Canonicidad y Aliases

### 5.1 Reglas de Canonicalización

1. **Nombre canónico en inglés** siempre (estándar de la BD)
2. **Formato:** Title Case, sin prefijo "KB" salvo que sea necesario para distinguir
3. **Aliases incluyen:** nombre en español, abreviaciones comunes, variantes de nombres encontradas en fuentes

### 5.2 Tabla de Aliases Conocidos

| Canonical Name | Aliases (JSON array) |
|---------------|---------------------|
| Swing | `["KB Swing", "Russian Swing", "KB Russian Swings", "Russian KB Swing"]` |
| Snatch | `["KB Snatch", "Kettlebell Snatch", "Snatch (c/arm)"]` |
| Clean | `["KB Clean", "Kettlebell Clean", "Two Hand Clean", "Dead Clean"]` |
| Strict Press | `["KB Strict Press", "Kettlebell Press", "Press"]` |
| Push Press | `["Clean to Push Press", "KB Push Press"]` |
| Deadlift | `["KB Deadlift", "Kettlebell Deadlift", "Peso Muerto"]` |
| Romanian Deadlift | `["KB Romanian Deadlift", "RDL", "KB RDL"]` |
| Goblet Squat | `["KB Goblet Squat", "Sentadilla Goblet", "Goblet"]` |
| Front Squat | `["Front Rack Squat", "KB Front Squat", "Sentadilla Delantera"]` |
| Turkish Get-Up | `["TGU", "Get-Up", "KB Get-Up"]` |
| Windmill | `["KB Windmill", "Kettlebell Windmill"]` |
| Farmer's Carry | `["Farmer's Walk", "Farmers Carry", "Farmer Walk"]` |
| Plank | `["Front Plank", "Plank frontal", "Ring Plank Hold"]` |
| Pull-Up | `["Strict Pull-Up", "Pull up"]` |
| Row | `["KB Row", "One Arm Row", "Single Arm Row", "Fila Curva"]` |
| Halo | `["KB Halo", "Kettlebell Halo"]` |
| Cossack Squat | `["Cossack", "Cossack / Assisted"]` |
| Renegade Row | `["Renegade Rows"]` |

### 5.3 Ejercicios de la Guía de Ejercicios (ES → EN)

| Español | English Canonical |
|---------|-------------------|
| Pasar Alrededor del cuerpo | Around the Body Pass |
| Fila Curva | Bent Over Row |
| Peso Muerto | Deadlift |
| Figura 8 | Figure 8 |
| Sentadillas Delanteras | Front Squat |
| Columpio | Swing |
| Medio Levantarse | Half Get-Up |

---

## 6. Mapeo de Programas a week_templates

### 6.1 Strength & Movement Evolution (I.A.H. Training)

```
week_template: "Strength Evolution - Week X" (X = 1..10)
frequency: 5 days/week
phases:
  - Weeks 1-2: Learn (3x12*, 2x10* rep ranges)
  - Weeks 3-6: Build (4x10*, 4x12* rep ranges)
  - Weeks 7-10: Peak (4x12*, 4x15* rep ranges)

Day structure:
  Day 1: Lower body hinge/squat + posterior chain
  Day 2: Swings/presses/rows + upper push-pull
  Day 3: Snatch/front rack/unilateral legs
  Day 4: Deadlift variations/split squats/strict press
  Day 5: American swings/chest/walking lunges

Each day has:
  - Mobility block (2-3 drills, 1 set each)
  - Movement Prep block (2-3 drills, 2 sets each)
  - Strength/Power block (supersets 1A, 1B, 2A...)
```

### 6.2 KBOMG 8-Week (Joe Daniels)

```
week_template: "KBOMG Week X" (X = 1..8)
frequency: 4 days/week + recommended rest days
emphasis: muscle size, recomp, strength

Day structure:
  Day A: TORSO/OVERHEAD - Snatch+TGU complex, Somersault Squats
  Day B: HIP/LC - Double KB Swings, Long Cycle EMOM, Leg Lava
  Day C: LEGS/Press - Rack Squats, Swing+Press, The Extinguisher
  Day D: BACK/Snatch/Accessories - Row Ladders, EMOM Pullovers+Snatch
```

### 6.3 KBOMG 2 Sample Week (Joe Daniels)

```
week_template: "KBOMG2 Sample"
frequency: 4 days/week
emphasis: muscle density, recomp, strength

Day structure:
  Day 1 (Workout A): Everest Complex + Snatch/TGU + Inverse Ladder
  Day 2 (Workout B): Outside Legs Swings + DBL Long Cycle EMOM + Leg Lava
  Day 3 (Workout C): Rack Squats + Tyler's W + Press Dropset + Extinguisher
  Day 4 (Workout D): Row Ladders + EMOM Pullovers/Half Snatch + OH Hold
```

### 6.4 Rutina Personal 2D-1R

```
week_template: "2D-1R Rotativo" (no fixed week, continuous rotation)
cycle: A-B-rest-A-B-rest-A (repeat)
monthly: 10 Day A + 10 Day B

Day A:
  WOD1: AMRAP 10' (Pull-Ups, Deadlifts, Step-Ups, Plank, Windmills)
  WOD2: EMOM 10' (Swings, Ring Rows, Staggered DL, Ab Rollout, Goblet)
  WOD3: Escalera Descendente (Thrusters, Windmills)

Day B:
  WOD1: AMRAP 10' (RDL, Ring Rows, Bulgarian SS, Hollow Hold, Face-Pulls)
  WOD2: EMOM 10' (Swings, Lunges, Hip Thrusters, Plank+Rows, Goblet)
  WOD3: Escalera Descendente (Snatch, Goblet Squats)
```

### 6.5 Rutina 88kg/178cm

```
week_template: "88kg Optimized" (2-day split rotation)
cycle: S1-S2-rest-S1-S2-rest (repeat)

Session 1: Piernas/Cadena Posterior + Core + Balísticos
  Warm-up: Hip/ankle/shoulder mobility, bridges
  Primary: Front Squat 5×5 @80-85% 1RM
  Secondary: KB Deadlift 4×4 (32-40kg)
  Power: Snatch 4×4/side, Windmill 3×5/side, Plank, HLR, Ab Wheel

Session 2: Empuje Vertical/Tracción + Core + Balísticos
  Warm-up: Shoulder/torso/wrist mobility
  Primary: Strict Press 5×5 @75-80% 1RM
  Secondary: Pull-Up 4×5
  Power: Clean 4×4/side, Windmill 3×5/side, Side Plank, HLR, Ab Wheel, Farmer's Carry
```

---

## 7. Instrucciones para el Agente

### 7.1 Flujo de indexación

```
1. LEER exercises/EXERCISE_INDEX.md
   └→ Para cada ejercicio:
       ├→ INSERT INTO exercises (name, category, equipment, weight_type)
       └→ INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, ...)

2. LEER programs/*.md
   └→ Para cada programa:
       ├→ INSERT INTO week_templates (name, description)
       └→ Para cada día:
           ├→ INSERT INTO day_templates (week_template_id, day_number, day_type, training_type_id)
           └→ Para cada bloque:
               ├→ INSERT INTO day_block_templates (day_template_id, block_type_id)
               └→ Para cada ejercicio:
                   └→ INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps, ...)

3. LEER personal_routines/*.md
   └→ Mismo flujo que programas

4. LEER exercises/EXERCISES_BY_MOVEMENT_PATTERN.md
   └→ UPDATE exercise_dictionary SET movement_pattern = ... WHERE ...
```

### 7.2 Reglas de inserción

1. **SIEMPRE verificar existencia** antes de INSERT (name UNIQUE constraint)
2. **SIEMPRE PRAGMA foreign_keys=ON** antes de escribir
3. **SIEMPRE usar transacciones** (BEGIN/COMMIT/ROLLBACK)
4. **NO modificar** datos existentes sin backup previo
5. **Canonicalizar nombres** contra la tabla de aliases de este archivo (Sección 5.2)
6. **Equipment mapping:**
   - "KB" / "Kettlebell" sin especificar → `kettlebell_single`
   - "Double KB" / "DBL KB" / "2x KB" → `kettlebell_double`
   - "Ring" / "Rings" → `rings`
   - "Bar" / "Barbell" → `barbell`
   - "Bodyweight" / "BW" → `bodyweight`
   - "Band" → `mixed`

### 7.3 Validaciones post-inserción

```bash
# Integridad
sqlite3 training_data/training.db "PRAGMA integrity_check;"
# Expected: ok

# Foreign keys
sqlite3 training_data/training.db "PRAGMA foreign_key_check;"
# Expected: (empty)

# Conteos esperados
sqlite3 training_data/training.db "SELECT COUNT(*) FROM exercises;"
# Antes: 23 → Después: ~110

sqlite3 training_data/training.db "SELECT COUNT(*) FROM exercise_dictionary;"
# Antes: 34 → Después: ~110

sqlite3 training_data/training.db "SELECT COUNT(*) FROM week_templates;"
# Antes: 1 → Después: ~6

sqlite3 training_data/training.db "SELECT COUNT(*) FROM day_templates;"
# Antes: 7 → Después: ~50+
```

### 7.4 Backup antes de mutaciones

```bash
cp training_data/training.db training_data/backups/training.db.pre_index_$(date +%Y%m%d_%H%M%S)
```

---

## 8. Datos de Referencia Rápida

### 8.1 Peso recomendado por perfil (de rutina 88kg)

| Ejercicio | Peso | Contexto |
|-----------|------|----------|
| Front Squat | 80-85% 1RM | Fuerza principal |
| Strict Press | 75-80% 1RM | Fuerza principal |
| KB Deadlift | 32-40 kg | Fuerza secundaria |
| KB Snatch | 16-24 kg | Potencia |
| KB Clean | 16-24 kg | Potencia |
| KB Windmill | 12-16 kg | Estabilidad |

### 8.2 Descansos estándar

| Tipo de bloque | Descanso | Fuente |
|----------------|----------|--------|
| Fuerza principal (5×5) | 3 minutos | Todas las rutinas |
| Fuerza secundaria (4×4) | 3 minutos | Todas las rutinas |
| EMOM | 1 min entre estaciones | Volumen IEE |
| Escalera | 1 min entre series | Volumen IEE |
| Accesorio/Core | 1 min | Todas las rutinas |
| Finisher | As needed (HR based) | KBOMG |

### 8.3 Formatos de entrenamiento encontrados

| Formato | Descripción | Ejemplo |
|---------|-------------|---------|
| AMRAP | As Many Reps As Possible in time | AMRAP 10' |
| EMOM | Every Minute On the Minute | 5 estaciones × 3 reps × 3 rondas |
| Ladder (desc) | Reps descendentes | 10-8-6-4 |
| Ladder (asc) | Reps ascendentes | 2-4-6-8 |
| Drop set | Pesado → ligero sin descanso | Push Press ×2 → Strict Press ×8 |
| Superset | 2 ejercicios alternados | 1A. Deadlift + 2A. RDL |
| Complex | Varios ejercicios sin soltar la campana | Everest: DL→Clean→Squat→Jerk→OH Squat |
| Tabata-like | 30s work / 30s rest | Tyler's "W" |
| Time-based | Trabajar X minutos acumulando | 8 min OH Hold clock |

---

## 9. Historial de Extracción

| Fecha | Fuente | Archivos generados | Ejercicios nuevos |
|-------|--------|-------------------|-------------------|
| 2026-03-19 | IKFF Course Manual | `theory/01-ikff-course-manual.md` | 7 (los básicos) |
| 2026-03-19 | Hartle Anatomy (217p) | `theory/02-hartle-ch*.md` (×10) | ~30 variaciones |
| 2026-03-19 | Guía Ejercicios ES | Consumido en EXERCISE_INDEX | 6 |
| 2026-03-19 | Strength Evolution 10wk | `programs/01-*.md` | ~45 |
| 2026-03-19 | KBOMG 8-Week | `programs/02-*.md` | ~20 |
| 2026-03-19 | KBOMG2 Sample | `programs/03-*.md` | ~10 |
| 2026-03-19 | Rutina 2D-1R | `personal_routines/01-*.md` | ~15 (ring-focused) |
| 2026-03-19 | Volumen IEE | `personal_routines/02-*.md` | ~5 |
| 2026-03-19 | Rutina 88kg | `personal_routines/03-*.md` | ~8 |

---

## 10. Referencias

| Documento | Ubicación | Propósito |
|-----------|-----------|-----------|
| Schema BD | `training_data/infra/schema/core.sql` | Definición de tablas |
| Migraciones | `training_data/infra/migrations/*.sql` | Evolución del schema |
| CLI | `training_data/src/cli.py` | Interface de consulta |
| Config usuario | `training_data/config/user.json` | Perfil del usuario |
| AGENTS.md (proyecto) | `training_data/AGENTS.md` | Gobernanza del proyecto |
| Seeds | `training_data/infra/seeds/week_a.sql` | Datos iniciales |

---

*Este documento es el puente entre el material fuente (PDFs procesados) y la base de datos operativa. Todo agente que indexe datos DEBE leer este archivo primero.*
