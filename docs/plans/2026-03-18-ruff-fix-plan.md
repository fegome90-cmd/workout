# Plan de Corrección: 45 Errores Ruff en kettlebell/scripts/

## Resumen Ejecutivo

Se identificaron **45 errores** de Ruff en el proyecto kettlebell (fuera de los 18 archivos no committed). Los errores se categorizan en:

| Categoría | Código | Cantidad | Severidad |
|-----------|--------|----------|-----------|
| Imports no utilizados | F401 | 12 | Alta |
| Imports desordenados | I001 | 10 | Media |
| Import a nivel de módulo no al inicio | E402 | 9 | Media |
| Línea muy larga | E501 | 7 | Baja |
| Excepción ciega en test | B017 | 1 | Alta |
| Variable sin usar | F841 | 1 | Baja |
| Argumento innecesario | UP015 | 1 | Baja |

---

## Análisis por Módulo

### 1. Módulo `scripts/parser/` (5 errores)

| Archivo | Línea | Código | Descripción | Causa Raíz |
|---------|-------|--------|-------------|-------------|
| `load_parser.py` | 3 | F401 | `typing.Any` sin usar | Import innecesario |
| `post_parser.py` | 4 | F401 | `typing.Any` sin usar | Import innecesario |
| `post_parser.py` | 6 | F401 | `normalize_kg` sin usar | No se usa en el módulo |
| `volume_calculator.py` | 2 | F401 | `normalize_kg` sin usar | No se usa en el módulo |
| `__init__.py` | 1 | I001 | Imports desordenados | Falta isort |

**Fix**: Eliminar imports no utilizados y ordenar con `ruff check --fix`.

---

### 2. Módulo `scripts/db/` (6 errores)

| Archivo | Línea | Código | Descripción | Causa Raíz |
|---------|-------|--------|-------------|-------------|
| `connection.py` | 1 | I001 | Imports desordenados | Falta isort |
| `crud.py` | 1 | I001 | Imports desordenados | Falta isort |
| `schema.py` | 20 | E501 | Línea 133 chars (>100) | CHECK constraint larga |
| `schema.py` | 21 | E501 | Línea 113 chars | CHECK constraint larga |
| `schema.py` | 22 | E501 | Línea 155 chars | CHECK constraint larga |
| `schema.py` | 31 | E501 | Línea 114 chars | CHECK constraint larga |

**Fix**:

- I001: `ruff check --fix`
- E501: Usar variables para las listas de valores permitidos

---

### 3. Módulo `scripts/tests/` (20 errores)

| Archivo | Línea(s) | Código | Descripción |
|---------|----------|--------|-------------|
| `test_block_a.py` | 3, 13 | F401, I001 | pytest sin usar, imports desordenados |
| `test_block_a.py` | 13, 20, 21 | E402 | Imports después de sys.path.insert |
| `test_block_b.py` | 10, 11, 12, 13 | F401, I001, E402 | Mismos problemas |
| `test_crud.py` | 1 | I001 | Imports desordenados |
| `test_crud.py` | 242 | B017 | `pytest.raises(Exception)` ciego |
| `test_parser.py` | 1 | F401, I001 | pytest sin usar, imports desordenados |
| `test_reddit_parser_v2.py` | 7 | F401, I001 | json sin usar, imports desordenados |
| `test_reddit_parser_v2.py` | 15, 20, 25 | E501 | Líneas de test muy largas |
| `test_schema.py` | 1, 2 | F401 | pytest y get_connection sin usar |
| `test_session_builder.py` | 10, 11, 12, 13 | E402 | Imports después de sys.path |
| `test_session_builder.py` | 168 | F841 | Variable `session` sin usar |

**Causa Raíz**: Los tests usan `sys.path.insert()` para agregar el directorio padre al path, lo cual fuerza a los imports a estar después de esta línea, violando E402.

**Fix**:

- E402: Agregar `noqa: E402` al import o reorganizar estructura
- F401: pytest se usa en fixtures implícitas, pero no explícitamente - agregar `noqa` o verificar uso real
- B017: Cambiar `Exception` por `ValueError` o `IntegrityError` específicos
- F841: Eliminar la variable `session` o usarla en el test

---

### 4. Módulo `scripts/pipeline.py` (4 errores)

| Archivo | Línea | Código | Descripción |
|---------|-------|--------|-------------|
| `pipeline.py` | 7 | F401 | `datetime` sin usar |
| `pipeline.py` | 15 | I001 | Imports desordenados |
| `pipeline.py` | 16 | F401 | `generate_block_id` sin usar |
| `pipeline.py` | 37 | UP015 | Modo "r" innecesario en open() |

**Fix**: Eliminar imports no usados y dejar que Ruff ordene los imports.

---

## Plan de Corrección Priorizado

### Fase 1: Fixes Automáticos ( ruff check --fix )

**Archivos**: Todos los I001 y F401 que Ruff puedeFix autográficamente

```bash
cd kettlebell && uv run ruff check scripts/parser/ --fix
cd kettlebell && uv run ruff check scripts/db/ --fix  
cd kettlebell && uv run ruff check scripts/pipeline.py --fix
```

**Errores restantes**: ~20 (E402, E501, B017, F841, UP015)

---

### Fase 2: Fixes Manuales - Parser y Pipeline

#### 2.1 Eliminar imports no usados (F401 leftover)

- `scripts/parser/post_parser.py`: Eliminar `normalize_kg` del import
- `scripts/parser/volume_calculator.py`: Eliminar `normalize_kg` del import  
- `scripts/pipeline.py`: Eliminar `datetime` y `generate_block_id`

#### 2.2 Fix UP015

- `scripts/pipeline.py:37`: Cambiar `open(file_path, "r")` → `open(file_path)`

---

### Fase 3: Fixes Manuales - Tests

#### 3.1 E402 - Imports después de sys.path

**Patrón actual** (test_block_a.py):

```python
import sys
from pathlib import Path

scripts_path = Path(__file__).parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.generators.block_a import ...  # E402!
```

**Fix**: Agregar `noqa: E402` al import block:

```python
from scripts.cli.generators.block_a import (  # noqa: E402
    generate_block_a,
    ...
)
```

#### 3.2 B017 - Excepción ciega

- `scripts/tests/test_crud.py:242`: Cambiar `pytest.raises(Exception)` por `pytest.raises((ValueError, sqlite3.IntegrityError))` o el tipo específico de excepción esperada.

#### 3.3 F841 - Variable sin usar

- `scripts/tests/test_session_builder.py:168`: Eliminar la variable o usarla:

```python
# Opción 1: Eliminar
def test_session_validate_block_a_exact_4_exercises(self):
    """Session with wrong Block A exercise count should fail."""
    # Crear sesión directamente sin asignar a variable
    Session(
        title="Test",
        ...
    )
    # El test debería verificar que lanza excepción
```

---

### Fase 4: Fixes Manuales - Schema (E501)

#### Opción A: Usar variables predefinidas (RECOMENDADO)

```python
# Al inicio del archivo o en constantes
MOVEMENT_PATTERNS = (
    'hinge', 'press', 'squat', 'pull', 'push', 'carry', 'core', 'cardio', 'mixed'
)

ROLE_IN_SESSION = (
    'main_circuit', 'accessory', 'finisher', 'prep', 'mobility'
)

# Luego en el CHECK:
movement_pattern TEXT CHECK(movement_pattern IN {MOVEMENT_PATTERNS}),
```

#### Opción B: Usar noqa

```python
movement_pattern TEXT CHECK(movement_pattern IN (...)),  # noqa: E501
```

---

### Fase 5: Fixes Manuales - Test line lengths (E501)

Las líneas muy largas en los tests de reddit_parser_v2.py son datos de prueba. Opciones:

1. **Dividir en múltiples líneas** (más trabajo pero mejor legibilidad)
2. **Agregar noqa** (quick fix)

---

## Orden de Ejecución Recomendado

1. **Ejecutar ruff --fix** en parser/ y db/
2. **Corregir pipeline.py** (eliminar imports + UP015)
3. **Corregir schema.py E501** (usar constantes)
4. **Corregir tests** (E402 con noqa, B017, F841)
5. **Tests de reddit** (E501 con noqa - datos de prueba)
6. **Validar** con `ruff check scripts/` y `pytest scripts/tests/`

---

## Validación

Después de cada fix, ejecutar:

```bash
# Verificar errores restantes
cd kettlebell && uv run ruff check scripts/

# Verificar tests siguen pasando
cd kettlebell && uv run pytest scripts/tests/ -v

# Meta: 0 errores, 100 tests pasando
```

---

## Notas de Estrategia (basado en main.py)

El patrón usado en [`scripts/cli/main.py`](scripts/cli/main.py) para validation:

- **Try/except con tipos específicos**: `except ValueError:` en lugar de `Exception`
- **Enum conversion**: `DayType(day_type.lower())` con mensaje de error claro
- **Excepciones encadenadas**: `raise typer.Exit(code=1) from None`

Este patrón debe replicarse en:

- `scripts/tests/test_crud.py` (B017): usar tipos específicos
- Generación de sesiones (validación de pesos, días, etc.)
