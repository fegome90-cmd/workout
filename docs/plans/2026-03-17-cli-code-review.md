# Code Review: CLI Kettlebell - Estado Actual

## Overview

| Métrica | Valor |
|---------|-------|
| Archivos Python | 12 |
| Líneas de código | ~800 |
| Cobertura de tests | 0% |
| Type checking | No configurado |

---

## Issues por Severidad

### 🔴 Crítico (Bloquea producción)

#### 1. Sin tests unitarios

- **Ubicación:** [`kettlebell/scripts/cli/`](kettlebell/scripts/cli/)
- **Problema:** No existe directorio de tests para el CLI
- **Impacto:** No es posible hacer refactor con confianza
- **Fix:** Crear [`kettlebell/scripts/tests/`](kettlebell/scripts/tests/) con pytest

#### 2. Sin validación de pesos

- **Ubicación:** [`kettlebell/scripts/cli/generators/session_builder.py`](kettlebell/scripts/cli/generators/session_builder.py)
- **Problema:** No valida que `pair_weight <= single_weight <= heavy_weight`
- **Impacto:** Puede generar sesiones con pesos ilógicos
- **Fix:** Agregar `_validate_weights()` con `WeightValidationError`

---

### 🟡 Medio

#### 3. Manejo de excepciones genérico

- **Ubicación:** [`kettlebell/scripts/cli/commands/create_session.py:111-113`](kettlebell/scripts/cli/commands/create_session.py:111)
- **Problema:** `except Exception as e` enmascara bugs reales
- **Problema:** No hay excepción específica para errores de generación
- **Fix:** Crear `SessionGenerationError` en exceptions module

#### 4. Parámetros vault dependientes

- **Ubicación:** [`kettlebell/scripts/cli/commands/create_session.py:76-83`](kettlebell/scripts/cli/commands/create_session.py:76)
- **Problema:** `--week` y `--day` solo funcionan con `--vault`, pero no hay validación
- **Fix:** Usar typer.Callback o validar en runtime

#### 5. Rutas hardcodeadas

- **Ubicación:** [`kettlebell/scripts/cli/templates/obsidian_vault.py`](kettlebell/scripts/cli/templates/obsidian_vault.py)
- **Problema:** Path del vault no es configurable
- **Fix:** Agregar `--vault-path` o usar config

---

### 🔵 Bajo

#### 6. Sin Rich output

- **Ubicación:** Todo el CLI
- **Problema:** Usa `typer.secho()` en lugar de Rich tables/panels
- **Impacto:** UX básica, sin preview de sesión
- **Fix:** Agregar Rich y crear preview tables

#### 7. Sin subcomandos

- **Ubicación:** [`kettlebell/scripts/cli/main.py`](kettlebell/scripts/cli/main.py)
- **Problema:** Solo un comando plano, no hay `kb session list` o `kb plan week`
- **Fix:** Usar `typer.Typer()` con subcomandos

#### 8. Sin configuración persistente

- **Ubicación:** Global
- **Problema:** No hay `~/.kb/config.yaml`
- **Fix:** Crear config module con load/save

---

## Análisis de Código

### ✅ Lo que está bien

1. **Modelos bien definidos:**
   - [`models/session.py`](kettlebell/scripts/cli/models/session.py): Usa dataclasses frozen
   - [`models/enums.py`](kettlebell/scripts/cli/models/enums.py): Enums claros (DayType, Emphasis)

2. **Generadores modulares:**
   - [`generators/block_a.py`](kettlebell/scripts/cli/generators/block_a.py): Template-based
   - [`generators/block_b.py`](kettlebell/scripts/cli/generators/block_b.py): Emphasis-based
   - [`generators/session_builder.py`](kettlebell/scripts/cli/generators/session_builder.py): Orchestrator

3. **Validación de sesión:**
   - [`session.py:49-64`](kettlebell/scripts/cli/models/session.py:49): `validate()` method
   - Verifica blocks requeridos y longitudes

4. **Seguridad:**
   - [`create_session.py:18-28`](kettlebell/scripts/cli/commands/create_session.py:18): `_validate_title()`
   - Previene path traversal

---

### ⚠️ Áreas de Mejora

#### Legibilidad

```python
# Actual: difícil de seguir
def _validate_title(title: str) -> str:
    if len(title) > MAX_TITLE_LENGTH:
        raise ValueError(f"Title too long: max {MAX_TITLE_LENGTH} characters")
    if ".." in title or "/" in title or "\\" in title:
        raise ValueError("Title cannot contain path separators")
    return title
```

```python
# Mejor: con type hints completos y docstring
def _validate_title(title: str) -> str:
    """Validate title for security concerns.
    
    Args:
        title: User-provided session title.
        
    Raises:
        ValueError: If title contains path traversal or exceeds length.
        
    Returns:
        Validated title string.
    """
    # ... implementation
```

#### Testing

```python
# Falta: fixture para Session factory
# Necesario: tests/conftest.py con:

import pytest
from scripts.cli.models.session import Session
from scripts.cli.models.enums import DayType, Emphasis

@pytest.fixture
def sample_session() -> Session:
    """Create a valid sample session for testing."""
    return Session(
        title="Test Session",
        day_type=DayType.PRACTICE,
        emphasis=Emphasis.LEGS,
        pair_weight=20,
        single_weight=24,
        heavy_weight=32,
        # ... blocks
    )
```

---

## Recomendaciones de Prioridad

### Inmediato (Esta semana)

1. **Agregar tests básicos** para generadores
   - Coverage objetivo: 70%+

2. **Corregir validación de pesos**
   - Prevents invalid sessions

3. **Agregar excepciones específicas**
   - SessionGenerationError
   - WeightValidationError

### Corto plazo (2-3 semanas)

1. **Implementar Rich output**
2. **Crear subcomandos**
3. **Agregar configuración**

### Largo plazo (1 mes)

1. **Completar features** (session list, plan week, history)
2. **Integración con vault** más robusta

---

## Métricas Objetivo post-mejoras

| Métrica | Actual | Objetivo |
|---------|--------|----------|
| Cobertura tests | 0% | 80%+ |
| ruff errors | N/A | 0 |
| mypy errors | N/A | 0 |
| CLI commands | 1 | 8+ |
| Rich output | No | Sí |
| Config file | No | Sí |

---

## Archivos a Modificar

| Archivo | Acción | Prioridad |
|---------|--------|----------|
| [`pyproject.toml`](kettlebell/pyproject.toml) | Agregar dependencias (rich, pyyaml) | Alta |
| [`scripts/cli/main.py`](kettlebell/scripts/cli/main.py) | Agregar subcomandos | Media |
| [`scripts/cli/exceptions.py`](kettlebell/scripts/cli/exceptions.py) | **NUEVO** - Excepciones | Alta |
| [`scripts/cli/console.py`](kettlebell/scripts/cli/console.py) | **NUEVO** - Rich console | Media |
| [`scripts/cli/config.py`](kettlebell/scripts/cli/config.py) | **NUEVO** - Config system | Baja |
| [`scripts/cli/generators/session_builder.py`](kettlebell/scripts/cli/generators/session_builder.py) | Agregar validación pesos | Alta |
| [`scripts/cli/commands/create_session.py`](kettlebell/scripts/cli/commands/create_session.py) | Usar Rich + excepciones | Media |
| [`scripts/tests/`](kettlebell/scripts/tests/) | **NUEVO** - Test suite | Crítica |

---

*Review generado: 2026-03-17*
