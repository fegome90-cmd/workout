# Plan de Arquitectura: CLI Kettlebell - Ciclo de Mejoras

## Estado Actual

El CLI actual en [`kettlebell/scripts/cli/`](kettlebell/scripts/cli/) tiene:

- ✅ Estructura modular con generadores (block_a, block_b, accessory, session_builder)
- ✅ Modelos bien definidos con dataclasses frozen
- ✅ Templates para Markdown y Obsidian vault
- ✅ Manejo básico de errores con typer
- ⚠️ Sin tests unitarios
- ⚠️ Sin subcomandos organizados
- ⚠️ Salida básica con typer.secho()
- ⚠️ Manejo de excepciones genérico

---

## DOD (Definition of Done)

**Objetivo: 0 warnings, 0 errors**

```mermaid
graph LR
    A[Write Code] --> B[ruff check]
    B --> C[mypy check]
    C --> D[pytest]
    D --> E{0 W / 0 E?}
    E -->|Yes| F[Commit]
    E -->|No| G[Fix Issues]
    G --> A
```

### Tools de Validación

| Herramienta | Config | Objetivo |
|-------------|--------|----------|
| ruff | [`kettlebell/pyproject.toml:17-23`](kettlebell/pyproject.toml:17) | 0 lint errors |
| mypy | [`kettlebell/pyproject.toml:25-32`](kettlebell/pyproject.toml:25) | 0 type errors |
| pytest | [`kettlebell/pyproject.toml:12-15`](kettlebell/pyproject.toml:12) | 100% pass |

---

## Ciclo de Arquitectura (3 Fases)

### Fase 1: Testing Foundation (Crítica)

**Objetivo:** Establecer base de tests antes de cualquier cambio

```mermaid
graph TD
    A[Create tests/cli/] --> B[test_block_a.py]
    A --> C[test_block_b.py]
    A --> D[test_session_builder.py]
    A --> E[test_create_session_cmd.py]
    B --> F[Fixtures: SessionFactory]
    C --> F
    D --> F
    E --> G[CliRunner integration]
    F --> G
```

#### Tareas

- [ ] **1.1** Crear [`kettlebell/scripts/tests/`](kettlebell/scripts/tests/) (fuera de cli/)
- [ ] **1.2** Crear fixtures para Session con factory pattern
- [ ] **1.3** Tests para [`generators/block_a.py`](kettlebell/scripts/cli/generators/block_a.py):
  - `test_block_a_always_has_4_exercises()`
  - `test_block_a_respects_day_type()`
  - `test_block_a_uses_correct_weights()`
- [ ] **1.4** Tests para [`generators/block_b.py`](kettlebell/scripts/cli/generators/block_b.py):
  - `test_block_b_has_3_finishers()`
  - `test_block_b_respects_emphasis()`
- [ ] **1.5** Tests para [`generators/session_builder.py`](kettlebell/scripts/cli/generators/session_builder.py):
  - `test_build_session_returns_valid_session()`
  - `test_build_session_validates_weights()`
- [ ] **1.6** Test de integración con CliRunner para [`commands/create_session.py`](kettlebell/scripts/cli/commands/create_session.py)

#### Dependencias a agregar en [`pyproject.toml`](kettlebell/pyproject.toml)

```toml
[project.optional-dependencies]
test = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "pytest-mock>=3.10.0",
]
```

---

### Fase 2: Rich Output & Error Handling

**Objetivo:** Mejorar UX sin cambiar funcionalidad core

```mermaid
graph TD
    A[Refactor main.py] --> B[Add Rich console]
    B --> C[Create subcommands]
    C --> D[session group]
    C --> E[plan group]
    C --> F[config group]
    D --> G[session create]
    D --> H[session list]
    D --> I[session history]
    E --> J[plan week]
    F --> K[config init]
    F --> L[config show]
```

#### Tareas

- [ ] **2.1** Agregar Rich a dependencias:

  ```toml
  rich = ">=13.0.0"
  typer = {extras = ["rich"], version = ">=0.9.0"}
  ```

- [ ] **2.2** Crear [`kettlebell/scripts/cli/console.py`](kettlebell/scripts/cli/console.py):

  ```python
  from rich.console import Console
  from rich.table import Table
  from rich.panel import Panel
  from rich.progress import track
  
  console = Console()
  ```

- [ ] **2.3** Reemplazar `typer.secho()` con `console.print()` en [`commands/create_session.py`](kettlebell/scripts/cli/commands/create_session.py)

- [ ] **2.4** Crear preview table:

  ```python
  def preview_session_table(session: Session) -> Table:
      table = Table(title=f"📋 {session.title}")
      table.add_column("Block", style="cyan")
      table.add_column("Ejercicio", style="white")
      table.add_column("Reps", justify="right")
      table.add_column("Peso", justify="right")
      # ...
      return table
  ```

- [ ] **2.5** Implementar subcomandos en [`main.py`](kettlebell/scripts/cli/main.py):

  ```python
  app = typer.Typer()
  
  session_app = typer.Typer(help="Gestión de sesiones")
  app.add_typer(session_app, name="session")
  
  @session_app.command("create")
  def create_session(...): ...
  
  @session_app.command("list")
  def list_sessions(...): ...
  ```

- [ ] **2.6** Crear excepción específica [`exceptions.py`](kettlebell/scripts/cli/exceptions.py):

  ```python
  class SessionGenerationError(Exception):
      """Error específico para fallos en generación de sesión."""
      pass
  
  class WeightValidationError(ValueError):
      """Error cuando pesos no cumplen orden lógico."""
      pass
  ```

- [ ] **2.7** Validar pesos en [`session_builder.py`](kettlebell/scripts/cli/generators/session_builder.py):

  ```python
  def _validate_weights(pair: int, single: int, heavy: int) -> None:
      if not (pair <= single <= heavy):
          raise WeightValidationError(
              f"Pesos deben estar en orden: pair({pair}) <= single({single}) <= heavy({heavy})"
          )
  ```

---

### Fase 3: Configuration & Features

**Objetivo:** Agregar features faltantes con tests

```mermaid
graph TD
    A[Config System] --> B[~/.kb/config.yaml]
    A --> C[Default weights]
    A --> D[Vault path]
    
    E[New Commands] --> F[kb session list]
    E --> G[kb plan week]
    E --> H[kb history]
    
    B --> I[CLI reads config]
    C --> I
    D --> I
    F --> J[Parse sessions from vault]
    G --> K[Generate 4-8 sessions]
    H --> J
```

#### Tareas

- [ ] **3.1** Crear sistema de configuración:
  - [`kettlebell/scripts/cli/config.py`](kettlebell/scripts/cli/config.py): load/save config
  - [`kettlebell/scripts/cli/commands/config.py`](kettlebell/scripts/cli/commands/config.py): subcomandos

- [ ] **3.2** Implementar `kb session list`:
  - Listar sesiones en vault
  - Filtrar por fecha/status
  - Tabla Rich con sessions

- [ ] **3.3** Implementar `kb plan week`:
  - Generar 4-8 sesiones automáticamente
  - Variar DayType apropiadamente
  - Guardar en vault con week/day metadata

- [ ] **3.4** Agregar dry-run y confirm flags:

  ```python
  @app.command()
  def create(
      ...
      dry_run: bool = typer.Option(False, "--dry-run", help="Mostrar sin guardar"),
      yes: bool = typer.Option(False, "--yes", help="Saltar confirmación"),
  ):
  ```

---

## Validación por Fase

### Fase 1 Checkpoint

```bash
cd kettlebell
ruff check scripts/cli/           # 0 errors
mypy scripts/cli/                # 0 errors
pytest scripts/tests/ -v         # 100% pass
```

### Fase 2 Checkpoint

```bash
ruff check scripts/cli/
mypy scripts/cli/
pytest scripts/tests/ -v
# + manual test: kb session create "Test" --day-type practice
```

### Fase 3 Checkpoint

```bash
ruff check scripts/cli/
mypy scripts/cli/
pytest scripts/tests/ -v --cov=scripts/cli/
# Coverage > 80%
```

---

## Dependencias Finales

```toml
[project]
dependencies = [
    "python-dotenv>=1.0.0",
    "tenacity>=8.2.0",
    "pydantic>=2.0.0",
    "rich>=13.0.0",
    "typer[rich]>=0.9.0",
    "pyyaml>=6.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-cov>=4.0.0",
    "pytest-mock>=3.10.0",
]
```

---

## Riesgo y Mitigación

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Tests rompen con refactor | Alta | Medio | Tests first, luego refactor |
| Rich rompe output existente | Baja | Bajo | Mantener backward compatibility |
| Config rompe en CI | Media | Alto | Usar environment variables fallback |

---

## Orden de Implementación Sugerido

1. **Semana 1:** Fase 1 (Testing Foundation)
2. **Semana 2:** Fase 2 parte 1 (Rich output)
3. **Semana 3:** Fase 2 parte 2 (Subcomandos + errores)
4. **Semana 4:** Fase 3 (Config + features)

**Total estimado: 4 sprints de 1 semana**
