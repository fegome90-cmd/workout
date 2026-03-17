# Plan de correcciones para `training_data/src/generator.py`

## Resumen ejecutivo

Este documento detalla los problemas identificados en `generator.py` después de analizar:

1. El código fuente
2. Los outputs de los comandos ejecutados (`muscles`, `muscle shoulders`, `build --target shoulders`)
3. Mejores prácticas de Python, SQLite y testing del skill hub

---

## Estado actual

### ✅ Fixes ya implementados

| # | Problema | Solución |
|---|----------|---------|
| 1 | DB no existía sin mensaje claro | Añadido check `DB_PATH.exists()` |
| 2 | JSON parse sin error handling | Creado helper `_parse_json_field()` |
| 3 | Magic numbers hardcoded | Creadas constantes |
| 4 | Código duplicado en json.loads | Extraído a función reutilizable |

### 📊 Outputs verificados

```bash
python src/generator.py muscles        # ✅ OK - 16 muscle groups
python src/generator.py muscle shoulders  # ✅ OK - 8 exercises
python src/generator.py build --target shoulders  # ✅ OK - Generates workout
```

---

## Issues pendientes por categoría

### 🔴 CRÍTICO (Prioridad 1 - Implementar inmediatamente)

#### Issue #1: Falta validación de muscle groups en `build()` ✅IMPLEMENTADO

- **Ubicación:** Línea 268 (`target_muscles = [m.strip() for m in target.split(",")]`)
- **Problema:** No valida que los muscle groups ingresados existan en la DB
- **Riesgo:** SQL error poco claro si el usuario ingresa muscle inválido
- **Solución propuesta:**

```python
# Añadir después de línea 28 (constants)
VALID_MUSCLE_GROUPS = {
    'abs', 'calves', 'glutes', 'hamstrings', 'posterior_chain', 
    'quads', 'back', 'biceps', 'chest', 'grip', 'shoulders', 'triceps',
    'core', 'full_body', 'obliques'
}

def _validate_muscle_groups(muscles: list[str]) -> None:
    """Validate muscle groups against whitelist."""
    invalid = set(muscles) - VALID_MUSCLE_GROUPS
    if invalid:
        raise typer.BadParameter(
            f"Invalid muscle groups: {', '.join(invalid)}. "
            f"Valid: {', '.join(sorted(VALID_MUSCLE_GROUPS))}"
        )

# Llamar en build() después de línea 269
_validate_muscle_groups(target_muscles)
if avoid_muscles:
    _validate_muscle_groups(avoid_muscles)
```

- **Tests a crear:**
  - `test_validate_muscle_groups_valid()` - input válido no lanza error
  - `test_validate_muscle_groups_invalid()` - input inválido lanza `typer.BadParameter`

---

#### Issue #2: Sin transacciones en commands que escriben

- **Ubicación:** Línea 365-388 (`cycle()`)
- **Problema:** Si falla un insert en el loop, la DB queda en estado inconsistente
- **Riesgo:** Datos parciales si falla a mitad de creación de semanas
- **Solución propuesta:**

```python
@contextmanager
def get_transaction():
    """Get DB connection with transaction support."""
    _ensure_db_exists()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# Usar en cycle() en vez de get_connection()
with get_transaction() as conn:
    cursor.execute(...)
    # ... inserts ...
    # No need for manual commit
```

---

### 🟡 MEDIA PRIORIDAD (Prioridad 2 - Implementar esta semana)

#### Issue #3: N+1 queries en `cycle()`

- **Ubicación:** Líneas 379-386
- **Problema:** Un INSERT por cada semana (loop for)
- **Rendimiento:** O(n) queries donde n = número de semanas
- **Solución propuesta:**

```python
# Usar executemany para batch insert
weeks_data = [(cycle_id, i, goal) for i in range(1, weeks + 1)]
cursor.executemany(
    "INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id) VALUES (?, ?, ?, 1)",
    weeks_data
)
```

---

#### Issue #4: Sin type hints en funciones

- **Ubicación:** Funciones `muscles()`, `muscle()`, `pattern()`, etc.
- **Problema:** Código menos legible y propenso a errores
- **Solución:** Añadir type hints:

```python
@app.command()
def muscles() -> None:
    """List all muscle groups with categories."""
    ...

@app.command()
def muscle(
    muscle_group: str = typer.Argument(..., help="..."),
    emphasis: Optional[str] = typer.Option(None, ...),
) -> list[dict[str, str]]:
    """Find exercises targeting a specific muscle group."""
    ...
```

---

#### Issue #5: Sin tests para generator.py

- **Ubicación:** No existe `tests/test_generator.py`
- **Problema:** No hay cobertura de tests
- **Solución:** Crear archivo de tests

---

### 🟢 BAJA PRIORIDAD (Prioridad 3 - Technical debt)

#### Issue #6: Hardcoded `LIMIT 10` en query dinámico

- **Ubicación:** Línea 333
- **Problema:** El LIMIT se concatena fuera del array de params
- **Mejora:** Usar parameterized query consistentemente

#### Issue #7: Inconsistencia en manejo de "no resultados"

- **Ubicación:** Líneas 110-114, 161-163, 227-229, 312-314
- **Problema:** Algunos usan `return`, otros no
- **Mejora:** Estandarizar con `raise typer.Exit(0)` para "no error, sin datos"

#### Issue #8: Sin docstrings en comandos

- **Problema:** Comandos carecen de documentación detallada
- **Mejora:** Añadir docstrings con ejemplos de uso

---

## Orden de implementación recomendado

```
Sprint 1 (Crítico):
  1. ✅ Validación de muscle groups (Issue #1)
  2. ✅ get_transaction() (Issue #2)

Sprint 2 (Esta semana):
  3. Batch insert en cycle() (Issue #3)
  4. Type hints (Issue #4)
  5. Tests básicos (Issue #5)

Sprint 3 (Tech debt):
  6. Cleanup queries (Issue #6)
  7. Estandarizar retornos (Issue #7)
  8. Docstrings (Issue #8)
```

---

## Tests recomendados

### Unit Tests

```python
# tests/test_generator.py
import pytest
from unittest.mock import MagicMock, patch
import typer

# Test _parse_json_field
def test_parse_json_field_valid():
    assert _parse_json_field('["a", "b"]') == ["a", "b"]

def test_parse_json_field_invalid():
    assert _parse_json_field('invalid') == []

def test_parse_json_field_none():
    assert _parse_json_field(None) == []

# Test _validate_muscle_groups
def test_validate_muscle_groups_valid():
    _validate_muscle_groups(['shoulders', 'chest'])  # Should pass

def test_validate_muscle_groups_invalid():
    with pytest.raises(typer.BadParameter):
        _validate_muscle_groups(['invalid_muscle'])
```

### Integration Tests

```python
def test_build_generates_workout():
    """Test build command with valid input."""
    # Use in-memory DB for testing
    
def test_cycle_creates_weeks():
    """Test cycle creates correct number of weeks."""
```

---

## Referencias

- **Skills del hub usados:**
  - `python-cli-patterns` - Typer/Rich patterns
  - `python-testing` - pytest best practices  
  - `safe-input-patterns` - Input validation
