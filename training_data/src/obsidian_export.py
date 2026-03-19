#!/usr/bin/env python3
"""
Obsidian Export - Exporta rutinas y sesiones al vault.

Usage:
    uv run python src/obsidian_export.py session --day 1 --week 1
    uv run python src/obsidian_export.py cycle "Fuerza Base" --weeks 4
    uv run python src/obsidian_export.py from-db 1  # Exporta sesión desde BD
"""

import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from rich.console import Console
import typer

app = typer.Typer(
    name="obsidian-export",
    help="Exporta rutinas al vault de Obsidian",
)
console = Console()

DB_PATH = Path(__file__).parent.parent / "data" / "training.db"
VAULT_PATH = Path(__file__).parent.parent / "rutinas"


def get_connection():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def sanitize_filename(name: str) -> str:
    """Sanitize filename for filesystem."""
    return "".join(c for c in name if c.isalnum() or c in (" ", "-", "_")).rstrip()


@app.command()
def session(
    day: int = typer.Option(..., "--day", "-d", help="Day number (1-7)"),
    week: int = typer.Option(1, "--week", "-w", help="Week number"),
    date_str: Optional[str] = typer.Option(
        None, "--date", help="Date (YYYY-MM-DD, default: today)"
    ),
    output: Optional[str] = typer.Option(
        None, "--output", "-o", help="Output filename"
    ),
):
    """Exporta una sesión de entrenamiento al vault."""

    today = date_str or date.today().isoformat()

    with get_connection() as conn:
        cursor = conn.cursor()

        # Get day info
        cursor.execute(
            """
            SELECT d.day_number, t.name as training_type, d.notes
            FROM day_templates d
            JOIN training_types t ON d.training_type_id = t.id
            WHERE d.week_template_id = 1 AND d.day_number = ?
        """,
            (day,),
        )

        day_info = cursor.fetchone()
        if not day_info:
            console.print(f"[red]Day {day} not found[/red]")
            raise typer.Exit(1)

        # Get Block A exercises
        cursor.execute(
            """
            SELECT e.name, bet.sets, bet.reps_per_set, bet.suggested_weight_kg,
                   bet.weight_is_per_kettlebell
            FROM block_exercise_templates bet
            JOIN exercises e ON bet.exercise_id = e.id
            JOIN day_block_templates dbt ON bet.day_block_template_id = dbt.id
            JOIN day_templates dt ON dbt.day_template_id = dt.id
            WHERE dt.day_number = ? AND dbt.block_type_id = 1
            ORDER BY bet.sequence_order
        """,
            (day,),
        )

        block_a = cursor.fetchall()

        # Get Accessory
        cursor.execute(
            """
            SELECT e.name, bet.sets, bet.reps_per_set
            FROM block_exercise_templates bet
            JOIN exercises e ON bet.exercise_id = e.id
            JOIN day_block_templates dbt ON bet.day_block_template_id = dbt.id
            JOIN day_templates dt ON dbt.day_template_id = dt.id
            WHERE dt.day_number = ? AND dbt.block_type_id = 2
        """,
            (day,),
        )

        accessory = cursor.fetchone()

        # Get Finishers
        cursor.execute(
            """
            SELECT ft.subsection_code, ft.emphasis, e.name, ft.weight_kg,
                   ft.reps_per_side, ft.total_reps
            FROM finisher_templates ft
            JOIN exercises e ON ft.exercise_id = e.id
            JOIN day_block_templates dbt ON ft.day_block_template_id = dbt.id
            JOIN day_templates dt ON dbt.day_template_id = dt.id
            WHERE dt.day_number = ? AND dbt.block_type_id = 3
            ORDER BY ft.sequence_order
        """,
            (day,),
        )

        finishers = cursor.fetchall()

    # Generate markdown
    filename = (
        output or f"{today} - Semana {week} Dia {day} - {day_info['training_type']}.md"
    )
    filepath = VAULT_PATH / "sessions" / filename

    # Ensure directory exists
    filepath.parent.mkdir(parents=True, exist_ok=True)

    content = f"""---
date: {today}
type: session
status: planned
week: {week}
day: {day}
goal: {day_info["training_type"]}
---

# {today} - Semana {week} Día {day} - {day_info["training_type"]}

## Información General
- **Fecha**: {today}
- **Tipo**: {day_info["training_type"]}
- **Semana**: {week}
- **Día**: {day}
- **Estado**: 🟡 Planificada

---

## 🔥 Bloque A (Circuito)
- **Descanso entre rondas**: 120 segundos
- **Rondas**: 5

| Ejercicio | Sets | Reps | Peso | Notas |
|-----------|------|------|------|-------|
"""

    for ex in block_a:
        weight = (
            f"2x{ex['suggested_weight_kg']:.0f}kg"
            if ex["weight_is_per_kettlebell"]
            else f"{ex['suggested_weight_kg']:.0f}kg"
        )
        content += (
            f"| {ex['name']} | {ex['sets']} | {ex['reps_per_set']} | {weight} | |\n"
        )

    total_reps = sum(ex["sets"] * ex["reps_per_set"] for ex in block_a)
    content += f"\n**Total reps**: {total_reps}\n\n"

    # Accessory
    content += "---\n\n## 💪 Accesorio\n\n| Ejercicio | Sets | Reps | Notas |\n|-----------|------|------|-------|\n"
    if accessory:
        total_acc = accessory["sets"] * accessory["reps_per_set"]
        content += f"| {accessory['name']} | {accessory['sets']} | {accessory['reps_per_set']} | |\n"
        content += f"\n**Total reps**: {total_acc}\n\n"
    else:
        content += "| - | - | - | - |\n\n"

    # Finishers
    content += "---\n\n## ⚡ Block B (Finishers)\n\n"
    for fin in finishers:
        letter = fin["subsection_code"]
        reps = (
            f"{fin['reps_per_side']}/lado ({fin['total_reps']})"
            if fin["reps_per_side"]
            else str(fin["total_reps"])
        )
        weight = f"{fin['weight_kg']:.0f}kg" if fin["weight_kg"] else ""

        content += f"### {letter}: {fin['name']} ({fin['emphasis']})\n"
        content += f"- **Peso**: {weight}\n"
        content += f"- **Reps**: {reps}\n"
        content += "- **Notas**: \n\n"

    content += """---

## 📊 Registro Post-Sesión

### Métricas
- **Tiempo total**: 
- **RPE promedio**: /10
- **Energía**: ⭐⭐⭐⭐⭐ (1-5)
- **Sueño (horas)**: 
- **Peso corporal**: kg

### Notas
<!-- Registra cómo te sentiste, qué pesos usaste, ajustes para la próxima vez -->


### Próxima Sesión
- [ ] Ajustar peso en 
- [ ] Aumentar reps en 
- [ ] Trabajar técnica en 

---

## Tags
#session #{goal} #week{week}

---

*Generado: {datetime}*
""".format(
        goal=day_info["training_type"].lower().replace(" ", "-"),
        week=week,
        datetime=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )

    # Write file
    filepath.write_text(content, encoding="utf-8")

    console.print(f"[green]✓ Session exported:[/green] {filepath}")
    console.print(f"[dim]  Type:[/dim] {day_info['training_type']}")
    console.print(
        f"[dim]  Total exercises:[/dim] {len(block_a) + (1 if accessory else 0) + len(finishers)}"
    )


@app.command()
def cycle(
    name: str = typer.Argument(..., help="Cycle name"),
    weeks: int = typer.Option(4, "--weeks", "-w", help="Number of weeks"),
    goal: str = typer.Option("strength", "--goal", "-g", help="Primary goal"),
    start_date: Optional[str] = typer.Option(
        None, "--start", help="Start date (YYYY-MM-DD)"
    ),
):
    """Exporta un ciclo de entrenamiento al vault."""

    today = start_date or date.today().isoformat()
    filename = f"{sanitize_filename(name)}.md"
    filepath = VAULT_PATH / "ciclos" / filename

    # Ensure directory exists
    filepath.parent.mkdir(parents=True, exist_ok=True)

    content = f"""---
cycle_name: {name}
start_date: {today}
duration_weeks: {weeks}
goal: {goal}
status: active
---

# {name}

## Información del Ciclo
- **Nombre**: {name}
- **Fecha inicio**: {today}
- **Duración**: {weeks} semanas
- **Objetivo**: {goal}
- **Progresión**: Linear
- **Estado**: 🟢 Activo

---

## 📅 Semanas

| Semana | Enfoque | Intensidad | Volumen | Notas |
|--------|---------|------------|---------|-------|
"""

    for i in range(1, weeks + 1):
        focus = "Técnica" if i == 1 else "Fuerza" if i == weeks - 1 else "Build"
        intensity = 7 if i == 1 else 8 if i == 2 else 9 if i == 3 else 6
        volume = "Alto" if i == 1 else "Medio" if i in [2, 3] else "Bajo"
        notes = (
            "Fundación"
            if i == 1
            else "Intensificación"
            if i == weeks - 1
            else "Recovery"
            if i == weeks
            else "Build"
        )

        content += f"| {i} | {focus} | {intensity}/10 | {volume} | {notes} |\n"

    content += f"""

---

## 🎯 Objetivos del Ciclo

### Primarios
- [ ] Mejorar {goal}
- [ ] Mantener técnica bajo fatiga
- [ ] Progresar carga en 5-10%

### Métricas a Trackear
- [ ] Volumen semanal total
- [ ] Carga promedio en ejercicios clave
- [ ] RPE promedio
- [ ] Adherencia al programa

---

## 📈 Progresión Planeada

**Estrategia**: Linear Periodization
- Semana 1: Técnica + Volumen (7/10)
- Semana 2: Build (8/10)
- Semanas 3-{weeks - 1}: Intensificación (9/10)
- Semana {weeks}: Deload (6/10)

---

## 🏋️ Ejercicios Clave

### Block A (Circuito Principal)
- Swing
- Clean
- Press
- Squat

### Variaciones por Semana
Consulta las [[rutinas/sessions/|sesiones individuales]] para detalles.

---

## 📊 Review Semanal

<!-- Actualizar al finalizar cada semana -->

### Semana 1
**Fecha**: 
**Volumen total**: 
**Peso promedio**: 
**Observaciones**:
- 

---

## 📝 Notas del Ciclo

<!-- Reflexiones, aprendizajes, ajustes -->


---

#cycle #{goal} #active

---

*Creado: {datetime.now().strftime("%Y-%m-%d %H:%M")}*
"""

    filepath.write_text(content, encoding="utf-8")

    console.print(f"[green]✓ Cycle exported:[/green] {filepath}")
    console.print(f"[dim]  Duration:[/dim] {weeks} weeks")
    console.print(f"[dim]  Goal:[/dim] {goal}")


@app.command()
def list(
    type: str = typer.Option("all", "--type", "-t", help="Type: all, session, cycle"),
):
    """Lista las notas exportadas en el vault."""

    sessions_dir = VAULT_PATH / "sessions"
    ciclos_dir = VAULT_PATH / "ciclos"

    console.print("\n[bold]📁 Vault Contents[/bold]\n")

    if type in ["all", "session"]:
        console.print("[cyan]Sessions:[/cyan]")
        if sessions_dir.exists():
            files = sorted(sessions_dir.glob("*.md"))
            for f in files[-10:]:  # Last 10
                console.print(f"  • {f.name}")
            if len(files) > 10:
                console.print(f"  ... and {len(files) - 10} more")
        else:
            console.print("  (empty)")
        console.print()

    if type in ["all", "cycle"]:
        console.print("[green]Ciclos:[/green]")
        if ciclos_dir.exists():
            files = sorted(ciclos_dir.glob("*.md"))
            for f in files:
                console.print(f"  • {f.name}")
        else:
            console.print("  (empty)")
        console.print()


@app.command()
def today(
    auto_fill: bool = typer.Option(
        True, "--auto-fill/--manual", help="Auto-fill from database"
    ),
):
    """Exporta la sesión de hoy (basado en día de la semana)."""

    day_of_week = date.today().weekday() + 1  # 1-7
    today_str = date.today().isoformat()

    if auto_fill:
        session(day=day_of_week, date_str=today_str)
    else:
        console.print(
            f"[yellow]Creating blank template for today ({today_str})...[/yellow]"
        )
        # Would create blank template


if __name__ == "__main__":
    app()
