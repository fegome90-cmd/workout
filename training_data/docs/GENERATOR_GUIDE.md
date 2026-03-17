# Guía del Generador de Rutinas

El sistema incluye un generador inteligente de rutinas (`src/generator.py`) que permite:

- Buscar ejercicios por grupo muscular
- Filtrar por patrones de movimiento
- Usar presets de entrenamiento
- Generar workouts personalizados
- Crear ciclos de entrenamiento (mesociclos)

## Comandos Disponibles

### 1. Listar Grupos Musculares

```bash
uv run python src/generator.py muscles
```

Muestra todos los grupos musculares organizados por categoría:
- **Upper**: shoulders, triceps, biceps, chest, back, grip
- **Lower**: quads, glutes, hamstrings, calves, posterior_chain
- **Core**: abs, obliques, core
- **Full Body**: full_body

### 2. Buscar Ejercicios por Músculo

```bash
# Buscar ejercicios para shoulders
uv run python src/generator.py muscle shoulders

# Solo ejercicios primarios
uv run python src/generator.py muscle shoulders --emphasis primary
```

### 3. Buscar por Patrón de Movimiento

Patrones disponibles:
- `hinge` - Swings, deadlifts
- `squat` - Squats, lunges
- `press_vertical` - Presses, jerks
- `press_horizontal` - Push-ups
- `pull` - Cleans, rows
- `carry` - Marches, carries
- `rotation` - Windmills
- `core_stability` - Holds, anti-rotation

```bash
uv run python src/generator.py pattern hinge
uv run python src/generator.py pattern press_vertical
```

### 4. Ver Presets de Entrenamiento

```bash
# Listar todos
uv run python src/generator.py presets

# Filtrar por objetivo
uv run python src/generator.py presets --goal strength
```

Presets incluidos:
- **Shoulder Focus** - Énfasis en press vertical
- **Leg Day** - Fuerza de piernas
- **Technique Practice** - Técnica con peso ligero
- **Grip & Core** - Agarre y estabilidad
- **Posterior Chain** - Cadena posterior
- **Recovery / Mobility** - Recuperación activa

### 5. Ver Detalle de un Preset

```bash
uv run python src/generator.py preset "Leg Day"
```

### 6. Generar Workout Personalizado

```bash
# Workout de fuerza para piernas
uv run python src/generator.py build \
  --goal strength \
  --target quads,glutes,hamstrings \
  --intensity high

# Evitar ciertos músculos (ej: grip fatigado)
uv run python src/generator.py build \
  --goal endurance \
  --target shoulders,legs \
  --avoid grip \
  --intensity medium
```

Parámetros:
- `--goal`: strength, hypertrophy, endurance, technique, fat_loss
- `--target`: músculos objetivo (separados por coma)
- `--avoid`: músculos a evitar (separados por coma)
- `--intensity`: low, medium, high

### 7. Crear Ciclos de Entrenamiento

```bash
# Crear un mesociclo de 4 semanas
uv run python src/generator.py cycle "Fuerza Base" \
  --weeks 4 \
  --goal strength

# Listar ciclos
uv run python src/generator.py cycles

# Filtrar por estado
uv run python src/generator.py cycles --status active
```

## Ejemplos de Uso

### Ejemplo 1: Rutina de Empuje (Push)

```bash
# Buscar ejercicios de press
uv run python src/generator.py pattern press_vertical

# Generar workout
uv run python src/generator.py build \
  --goal strength \
  --target shoulders,triceps,chest \
  --intensity high
```

### Ejemplo 2: Día de Piernas sin Grip

```bash
# Si el grip está fatigado
uv run python src/generator.py build \
  --goal hypertrophy \
  --target quads,glutes,hamstrings \
  --avoid grip \
  --intensity medium
```

### Ejemplo 3: Recuperación Activa

```bash
uv run python src/generator.py preset "Recovery / Mobility"

# O generar uno personalizado
uv run python src/generator.py build \
  --goal technique \
  --target full_body \
  --intensity low
```

### Ejemplo 4: Programar un Mesociclo

```bash
# Crear ciclo de 6 semanas
uv run python src/generator.py cycle "Hipotrofia 1" --weeks 6 --goal hypertrophy

# Luego puedes generar workouts para cada semana
# (funcionalidad futura: asignar presets a semanas)
```

## Base de Datos

Las siguientes tablas soportan el generador:

- `muscle_groups` - Grupos musculares disponibles
- `exercise_muscles` - Relación ejercicio-músculo (many-to-many)
- `workout_presets` - Plantillas de entrenamiento
- `training_cycles` - Ciclos de entrenamiento
- `cycle_weeks` - Semanas dentro de un ciclo
- `generated_workouts` - Workouts generados (output)

### Views Útiles

```sql
-- Ejercicios por grupo muscular
SELECT * FROM v_exercises_by_muscle WHERE muscle_group = 'shoulders';

-- Opciones para constructor de rutinas
SELECT * FROM v_routine_builder_options;
```

## Extensión

Para agregar nuevos presets o ejercicios:

1. **Agregar ejercicio**: Insertar en `exercises` y `exercise_dictionary`
2. **Mapear músculos**: Insertar en `exercise_muscles`
3. **Crear preset**: Insertar en `workout_presets`

Ejemplo:

```sql
-- Agregar nuevo preset
INSERT INTO workout_presets (
    name, description, goal, duration_minutes,
    target_muscles, intensity_level
) VALUES (
    'Power Focus',
    'Énfasis en potencia y explosividad',
    'strength',
    45,
    '["posterior_chain", "full_body"]',
    'high'
);
```

## Integración con CLI Principal

Los workouts generados pueden usarse con el CLI principal:

```bash
# Generar workout
generator build --target shoulders --intensity medium

# Luego ejecutar con el CLI principal
cli day 1
cli log 1 --energy 4
```

## Roadmap

Funcionalidades futuras:
- [ ] Asignar presets a semanas de ciclo
- [ ] Progresión automática de carga
- [ ] Exportar a calendario
- [ ] Historial de workouts completados
- [ ] Estadísticas por músculo (volumen semanal)
- [ ] Detección de desequilibrios
