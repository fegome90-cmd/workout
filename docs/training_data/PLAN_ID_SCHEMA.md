# SUB-PLAN: Esquema de Códigos de Ejercicios (exercise_code)

**Fecha:** 2026-03-19
**Depende de:** PLAN.md
**Migration:** `008_add_exercise_codes.sql` (primera en ejecutar)

---

## Problema

Los IDs actuales de `exercises` son INTEGER autoincrement con gaps arbitrarios (1-8, 10-15, 20-28). No dicen nada sobre el ejercicio. Necesitamos un código humano-legible que:
- Indique de qué equipo viene (kettlebell, rings, barra, bodyweight...)
- Indique qué tipo de movimiento es (hinge, squat, press, pull...)
- Sea único, ordenable y descriptivo

## Constraint

NO se puede cambiar `exercises.id` de INTEGER a TEXT porque 6 tablas lo referencian como FK:
- `block_exercise_templates.exercise_id`
- `finisher_templates.exercise_id`
- `session_sets.exercise_id`
- `session_finisher_sets.exercise_id`
- `weight_recommendations.exercise_id`
- `extracted_exercises.exercise_id`
- `exercise_dictionary` (match por nombre, no por FK)

**Solución:** Agregar columna `code TEXT UNIQUE` al lado del `id` existente.

---

## Formato del código

```
XX Y ZZZ
│  │ │
│  │ └── Secuencial (001-999) dentro de equipo+patrón
│  └──── Patrón de movimiento (0-7)
└─────── Equipo (2 letras)
```

**Total: 6 caracteres** - legible, ordenable, grep-friendly

### Letras: Equipo (2 caracteres)

| Código | Equipo | Ejemplos existentes |
|--------|--------|-------------------|
| `KB` | Kettlebell | Swing, Snatch, Clean, Press, Squat |
| `RG` | Rings | Ring Dip, Ring Row, Ring Push-up |
| `BR` | Bar/Barra | Pull-up, Chin-up |
| `BB` | Barbell | Barbell Complex, Hang Clean & Press |
| `BW` | Bodyweight | Push-up, Plank, Hollow Hold |
| `SB` | Sandbag | Sandbag Carry |
| `BN` | Bike/Assault | Assault Bike |
| `MX` | Mixed/Multiple | Ejercicios con múltiples equipos |

### Número 1: Patrón de movimiento (1 dígito)

| Dígito | Patrón | Qué cubre |
|--------|--------|-----------|
| `0` | Mobility/Warm-up | CARs, halos, hip mobility, band work |
| `1` | Hinge | Deadlift, swing, snatch, clean, RDL, TGU |
| `2` | Squat | Goblet, front rack, cossack, lunge, hack |
| `3` | Press (vertical) | Strict press, push press, jerk, kneeling press |
| `4` | Pull | Row, pull-up, renegade, face pull |
| `5` | Carry/Conditioning | Farmer's carry, march, loaded walks |
| `6` | Core/Stability | Plank, ab rollout, hanging leg raise, windmill |
| `7` | Accessory/Isolation | Curl, lateral raise, fly, pullover, tate press |

### Números 2-4: Secuencial (001-999)

Numeración consecutiva dentro de equipo + patrón. Primero en llegar, primero en número.

---

## Ejemplos con ejercicios existentes

| Ejercicio actual (id) | Equipo | Patrón | Código propuesto |
|----------------------|--------|--------|-----------------|
| Swing (1) | KB | Hinge (1) | `KB1001` |
| Half Snatch (2) | KB | Hinge (1) | `KB1002` |
| Strict Press (3) | KB | Press (3) | `KB3001` |
| Clean (4) | KB | Hinge (1) | `KB1003` |
| Snatch (5) | KB | Hinge (1) | `KB1004` |
| Front Squat (6) | KB | Squat (2) | `KB2001` |
| Dead Clean (7) | KB | Hinge (1) | `KB1005` |
| Push Press (8) | KB | Press (3) | `KB3002` |
| Ring Dip (10) | RG | Press (3) | `RG3001` |
| Ring Push-up (11) | RG | Press (3) | `RG3002` |
| Ring Tricep Extension (12) | RG | Accessory (7) | `RG7001` |
| Ring Row (13) | RG | Pull (4) | `RG4001` |
| Pull-up (14) | BR | Pull (4) | `BR4001` |
| Chin-up (15) | BR | Pull (4) | `BR4002` |
| Clean & Push Press (20) | KB | Press (3) | `KB3003` |
| Kneeling Press (21) | KB | Press (3) | `KB3004` |
| Goblet Squat (22) | KB | Squat (2) | `KB2002` |
| Clean & Press (23) | KB | Press (3) | `KB3005` |
| Front Rack Rev Lunge (24) | KB | Squat (2) | `KB2003` |
| Suitcase March (25) | KB | Carry (5) | `KB5001` |
| Bottom-up Hold (26) | KB | Core (6) | `KB6001` |
| Front Rack March (27) | KB | Carry (5) | `KB5002` |
| Kneeling C&P (28) | KB | Press (3) | `KB3006` |

## Ejemplos con ejercicios nuevos (del EXERCISE_INDEX)

| Ejercicio nuevo | Equipo | Patrón | Código |
|----------------|--------|--------|--------|
| KB Deadlift | KB | Hinge (1) | `KB1006` |
| KB Romanian Deadlift | KB | Hinge (1) | `KB1007` |
| KB Windmill | KB | Core (6) | `KB6002` |
| Turkish Get-Up | KB | Hinge (1) | `KB1008` |
| KB Halo | KB | Mobility (0) | `KB0001` |
| Double KB Rack Squat | KB | Squat (2) | `KB2004` |
| Cossack Squat | KB | Squat (2) | `KB2005` |
| Renegade Row | KB | Pull (4) | `KB4001` |
| Farmer's Carry | KB | Carry (5) | `KB5003` |
| Ab Wheel Roll-Out | BW | Core (6) | `BW6001` |
| Plank | BW | Core (6) | `BW6002` |
| Strict Pull-Up | BR | Pull (4) | `BR4003` |
| Hanging Leg Raise | BR | Core (6) | `BR6001` |

---

## Migration SQL

```sql
-- 008_add_exercise_codes.sql
-- Add exercise code column with format: XX Y ZZZ (equipment + pattern + sequence)

PRAGMA foreign_keys = ON;

ALTER TABLE exercises ADD COLUMN code TEXT;

-- Existing exercises: assign codes
UPDATE exercises SET code = 'KB1001' WHERE id = 1;   -- Swing
UPDATE exercises SET code = 'KB1002' WHERE id = 2;   -- Half Snatch
UPDATE exercises SET code = 'KB3001' WHERE id = 3;   -- Strict Press
UPDATE exercises SET code = 'KB1003' WHERE id = 4;   -- Clean
UPDATE exercises SET code = 'KB1004' WHERE id = 5;   -- Snatch
UPDATE exercises SET code = 'KB2001' WHERE id = 6;   -- Front Squat
UPDATE exercises SET code = 'KB1005' WHERE id = 7;   -- Dead Clean
UPDATE exercises SET code = 'KB3002' WHERE id = 8;   -- Push Press
UPDATE exercises SET code = 'RG3001' WHERE id = 10;  -- Ring Dip
UPDATE exercises SET code = 'RG3002' WHERE id = 11;  -- Ring Push-up
UPDATE exercises SET code = 'RG7001' WHERE id = 12;  -- Ring Tricep Extension
UPDATE exercises SET code = 'RG4001' WHERE id = 13;  -- Ring Row
UPDATE exercises SET code = 'BR4001' WHERE id = 14;  -- Pull-up
UPDATE exercises SET code = 'BR4002' WHERE id = 15;  -- Chin-up
UPDATE exercises SET code = 'KB3003' WHERE id = 20;  -- Clean & Push Press
UPDATE exercises SET code = 'KB3004' WHERE id = 21;  -- Kneeling Press
UPDATE exercises SET code = 'KB2002' WHERE id = 22;  -- Goblet Squat
UPDATE exercises SET code = 'KB3005' WHERE id = 23;  -- Clean & Press
UPDATE exercises SET code = 'KB2003' WHERE id = 24;  -- Front Rack Rev Lunge
UPDATE exercises SET code = 'KB5001' WHERE id = 25;  -- Suitcase March
UPDATE exercises SET code = 'KB6001' WHERE id = 26;  -- Bottom-up Hold
UPDATE exercises SET code = 'KB5002' WHERE id = 27;  -- Front Rack March
UPDATE exercises SET code = 'KB3006' WHERE id = 28;  -- Kneeling C&P

-- Add unique constraint after populating
CREATE UNIQUE INDEX idx_exercises_code ON exercises(code);

-- Verification
SELECT code, name, category, equipment FROM exercises ORDER BY code;
```

---

## Impacto en CLI y Generator

### cli.py - Sin cambios necesarios

El CLI consulta por `exercise_id` (INTEGER), no por `code`. Sigue funcionando.

**Futuro (opcional):** Mostrar el código en las tablas:
```python
# exercises command - agregar columna Code
table.add_column("Code", style="dim")
table.add_row(row["code"], row["name"], ...)
```

### generator.py - Sin cambios necesarios

El generator hace JOIN por `exercises.name = exercise_dictionary.canonical_name`. El `code` es adicional.

**Futuro (opcional):** Usar `code` para queries más rápidas:
```python
cursor.execute("SELECT * FROM exercises WHERE code = ?", ("KB1001",))
```

### exercise_dictionary - Se mantiene por nombre

No necesita `code` porque mapea por `canonical_name`. El `code` vive solo en `exercises`.

---

## Reglas de asignación

### ¿Cuándo crear un código nuevo?

1. Ejercicio nuevo que no existe en `exercises` → nuevo código con siguiente secuencial
2. Ejercicio que existe pero con nombre diferente (alias) → NO crear código nuevo, agregar alias a `exercise_dictionary.aliases`

### ¿Qué pasa con variantes?

| Variante | Tratamiento | Ejemplo |
|----------|-------------|---------|
| Single vs Double KB | Mismo código base, diferencia por `weight_type` | Swing (single) y Swing (double) = ambos `KB1001`, weight_type los diferencia |
| Con peso vs sin peso | Mismo código, `suggested_weight_kg` en template | Goblet Squat siempre `KB2002` |
| Diferentes nombres para lo mismo | Un solo código, aliases en dictionary | "Russian Swing" = alias de `KB1001` |
| Diferente equipo = diferente ejercicio | Código diferente | Ring Row (`RG4001`) ≠ KB Row (`KB4001`) |

### Patrones dudosos

| Ejercicio | Dilema | Decisión |
|-----------|--------|----------|
| Turkish Get-Up | ¿Hinge o Complex? | Hinge (1) - es un hinge pattern dominante |
| Windmill | ¿Core o Hinge? | Core (6) - el componente dominante es estabilidad lateral |
| Clean & Press | ¿Hinge o Press? | Press (3) - el objetivo del ejercicio es press |
| Snatch | ¿Hinge o Complex? | Hinge (1) - hip snap es el motor |
| Thruster | ¿Squat o Press? | Squat (2) - la sentadilla es el movimiento primario |
| Renegade Row | ¿Pull o Core? | Pull (4) - el objetivo es el remo |

**Regla general:** Clasificar por el PATRÓN OBJETIVO del ejercicio, no por el patrón de setup.

---

## Proyección de rangos

Estimación de capacidad por equipo+patrón:

| Código | Equipo+Patrón | Existentes | Nuevos (estimado) | Total | Capacidad |
|--------|--------------|-----------|-------------------|-------|-----------|
| KB0xxx | KB Mobility | 0 | 8 | 8 | 999 |
| KB1xxx | KB Hinge | 5 | 12 | 17 | 999 |
| KB2xxx | KB Squat | 3 | 8 | 11 | 999 |
| KB3xxx | KB Press | 6 | 5 | 11 | 999 |
| KB4xxx | KB Pull | 0 | 5 | 5 | 999 |
| KB5xxx | KB Carry | 2 | 4 | 6 | 999 |
| KB6xxx | KB Core | 1 | 6 | 7 | 999 |
| KB7xxx | KB Accessory | 0 | 8 | 8 | 999 |
| RG3xxx | RG Press | 2 | 0 | 2 | 999 |
| RG4xxx | RG Pull | 1 | 1 | 2 | 999 |
| RG7xxx | RG Accessory | 1 | 0 | 1 | 999 |
| BR4xxx | BR Pull | 2 | 1 | 3 | 999 |
| BR6xxx | BR Core | 0 | 1 | 1 | 999 |
| BW6xxx | BW Core | 0 | 6 | 6 | 999 |
| BW7xxx | BW Accessory | 0 | 3 | 3 | 999 |
| **Total** | | **23** | **~68** | **~91** | |

Con 999 slots por equipo+patrón, este esquema tiene capacidad para ~63,000 ejercicios antes de necesitar extensión.
