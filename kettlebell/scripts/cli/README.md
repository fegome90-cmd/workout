# CLI de Generación de Rutinas

CLI para generar sesiones de entrenamiento con estructura estilo ImportantDig1191.

## Instalación

```bash
# Instalar dependencias
pip install -r requirements.txt

# O con uv
uv pip install -e .
```

## Uso Rápido

### Crear una sesión

```bash
# Sesión simple
python -m scripts.cli.main session create "Mi Sesión" \
  --day-type practice \
  --emphasis legs \
  --pair-weight 20 \
  --single-weight 24 \
  --heavy-weight 32

# Con formato Obsidian vault
python -m scripts.cli.main session create "Semana 1 Día 1" \
  --vault \
  --vault-pos "1:1" \
  --output ~/training_data/rutinas/

# Solo vista previa (no guarda)
python -m scripts.cli.main session create "Test" \
  --preview
```

### Listar sesiones guardadas

```bash
# Listar en directorio actual
python -m scripts.cli.main session list

# Listar en directorio específico
python -m scripts.cli.main session list --path ~/training_data/rutinas/
```

### Planificar una semana

```bash
# Generar 4 sesiones para una semana
python -m scripts.cli.main plan week 1 \
  --pair-weight 20 \
  --single-weight 24 \
  --heavy-weight 32 \
  --output ~/training_data/rutinas/

# Vista previa sin guardar
python -m scripts.cli.main plan week 1 --preview
```

## Comandos

### `session create`

Crea una nueva sesión de entrenamiento.

**Argumentos:**
- `TITLE`: Título de la sesión (requerido)

**Opciones:**
- `--day-type, -d`: Tipo de sesión (practice, strength, strength-endurance, work-capacity, daily-work) [default: practice]
- `--emphasis, -e`: Énfasis principal (legs, pullups, dips, core) [default: legs]
- `--pair-weight`: Peso para trabajo con par de kettlebells [default: 20]
- `--single-weight`: Peso para trabajo con una kettlebell [default: 24]
- `--heavy-weight`: Peso para squats/marches pesados [default: 32]
- `--rounds`: Sobrescribe rondas por defecto
- `--rest-seconds`: Sobrescribe descanso entre rondas
- `--output, -o`: Archivo de salida (default: slugify(title).md)
- `--overwrite`: Sobrescribe si el archivo ya existe
- `--vault, -v`: Usar formato Obsidian vault con frontmatter
- `--vault-pos`: Posición en formato "semana:dia" (ej: "1:1")
- `--preview, -p`: Muestra vista previa sin guardar

**Ejemplos:**

```bash
# Sesión para turno de noche (conservadora)
python -m scripts.cli.main session create "Turno Noche" \
  --day-type practice \
  --emphasis core \
  --pair-weight 16 \
  --rounds 4

# Sesión de fuerza con vault
python -m scripts.cli.main session create "Fuerza - Piernas" \
  --day-type strength \
  --emphasis legs \
  --vault \
  --vault-pos "2:3" \
  --output ~/vault/sessions/
```

### `session list`

Lista las sesiones guardadas en un directorio.

**Opciones:**
- `--path, -p`: Directorio a buscar [default: .]
- `--limit, -n`: Número máximo de sesiones a mostrar [default: 10]

**Ejemplo:**

```bash
python -m scripts.cli.main session list --path ~/training_data/rutinas/ --limit 20
```

### `plan week`

Genera una semana completa de sesiones (4 días).

**Argumentos:**
- `WEEK_NUMBER`: Número de semana [default: 1]

**Opciones:**
- `--pair-weight`: Peso para trabajo con par [default: 20]
- `--single-weight`: Peso para trabajo single [default: 24]
- `--heavy-weight`: Peso para trabajo pesado [default: 32]
- `--output, -o`: Directorio de salida [default: .]
- `--preview, -p`: Muestra vista previa sin guardar

**Ejemplo:**

```bash
python -m scripts.cli.main plan week 3 \
  --pair-weight 24 \
  --output ~/training_data/semana3/
```

## Estructura de la Sesión

Todas las sesiones siguen la gramática de ImportantDig1191:

### Block A (Circuito Principal)

- 4 ejercicios full-body
- Varias rondas (5 por defecto)
- Sin descanso entre ejercicios
- Descanso fijo entre rondas (90-120s)

### Accessory

- 1 ejercicio simple
- Prioridad diferente al énfasis del día

### Block B (Finishers)

- 3 ejercicios según énfasis
- Trabajo complementario

## Validaciones

El CLI valida automáticamente:

- **Títulos**: No permiten path traversal (`../`, `/`)
- **Pesos**: Deben estar en orden ascendente `pair <= single <= heavy`
- **Directorios**: Deben existir y ser válidos
- **Vault position**: Formato correcto `"semana:dia"`

## Tests

```bash
# Todos los tests del CLI
python -m pytest scripts/tests/cli/ -v

# Con cobertura
python -m pytest scripts/tests/cli/ --cov=scripts.cli --cov-report=term

# Tests específicos
python -m pytest scripts/tests/cli/test_create_session.py -v
python -m pytest scripts/tests/cli/test_integration.py -v
```

## Estructura del Módulo

```
scripts/cli/
├── __init__.py
├── main.py              # Entry point y comandos
├── console.py           # Utilidades Rich para output
├── exceptions.py        # Excepciones custom
├── commands/
│   ├── __init__.py
│   └── create_session.py
├── generators/
│   ├── __init__.py
│   ├── block_a.py       # Generador de Block A
│   ├── accessory.py     # Generador de Accessory
│   ├── block_b.py       # Generador de Block B
│   └── session_builder.py
├── models/
│   ├── __init__.py
│   ├── enums.py         # DayType, Emphasis
│   └── session.py       # Dataclasses Exercise, Block, Session
├── templates/
│   ├── __init__.py
│   ├── markdown.py      # Template simple markdown
│   └── obsidian_vault.py # Template con frontmatter
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_create_session.py
    ├── test_console.py
    ├── test_exceptions.py
    └── test_integration.py
```

## Dependencias

- `typer`: Framework CLI
- `rich`: Output con colores y tablas
- `pydantic`: Validación de datos (indirecto)

## Troubleshooting

**Error: "Ruta inválida"**
- Verificar que el directorio existe
- Verificar permisos de lectura/escritura

**Error: "Pesos deben estar en orden ascendente"**
- Asegurar que `pair_weight <= single_weight <= heavy_weight`
- Ejemplo válido: 16, 20, 24

**Error: "Formato de --vault-pos inválido"**
- Usar formato `"semana:dia"` (ej: `"1:1"`, `"2:3"`)
- No usar más de dos partes separadas por `:`

## Changelog

### v0.2.0 (2026-03-17)

- ✨ Nuevos comandos: `session list`, `plan week`
- ✨ Soporte para formato Obsidian vault con frontmatter
- ✨ Vista previa con `--preview`
- ✨ Validación de pesos (pair <= single <= heavy)
- ✨ Validación de directorios
- ✨ Mejor manejo de errores con mensajes claros
- ✅ 27 tests (89% coverage)

### v0.1.0 (2026-03-09)

- 🎉 Versión inicial
- Comando básico `create`
- Generación de sesiones ImportantDig1191
