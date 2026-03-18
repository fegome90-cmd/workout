"""Obsidian vault template renderer with full frontmatter and structure."""

from datetime import date, datetime

from scripts.cli.models.enums import DayType, Emphasis
from scripts.cli.models.session import Session


def render_vault_session(
    session: Session,
    week: int = 1,
    day: int = 1,
    status: str = "planned"
) -> str:
    """Render session in full Obsidian Vault format."""
    # Ensure blocks exist (already validated in Session.validate but Mypy needs hint)
    assert session.block_a is not None
    assert session.accessory is not None
    assert session.block_b is not None

    block_a = session.block_a
    accessory = session.accessory
    block_b = session.block_b

    # Pre-calculate totals for the table
    reps_per_round = int(sum(ex.reps for ex in block_a.exercises))
    total_block_a_reps = reps_per_round * block_a.rounds

    # Status emoji
    status_emoji = {"planned": "🟡", "completed": "✅", "skipped": "⏭️"}.get(status, "🟡")

    # Goal based on day_type
    goal = _get_goal(session.day_type)

    # Block A table rows
    block_a_rows = "\n".join(
        f"| {ex.name} | {block_a.rounds} | {ex.reps} | 2x{ex.load_kg}kg | |"
        for ex in block_a.exercises
    )

    # Accessory table
    accessory_ex = accessory.exercises[0]
    acc_notes = accessory_ex.notes

    # Block B sections
    block_b_sections = "\n\n".join(
        _render_finisher(ex, idx) for idx, ex in enumerate(block_b.exercises, 1)
    )

    # Tags
    tags = _generate_tags(session.day_type, session.emphasis, week)

    return f"""---
date: {date.today().isoformat()}
type: session
status: {status}
week: {week}
day: {day}
goal: {goal}
total_reps: {session.total_volume()}
rpe_target: {_get_rpe_target(session.day_type)}
---

# {date.today().isoformat()} - {session.title}

## Información General
- **Fecha**: {date.today().isoformat()}
- **Tipo**: {session.day_type.value.title()}
- **Semana**: {week}
- **Día**: {day}
- **Estado**: {status_emoji} {status.title()}
- **Énfasis**: {session.emphasis.value.title()}
- **RPE Target**: {_get_rpe_target(session.day_type)}/10

---

## 🔥 Bloque A (Circuito)
- **Descanso entre rondas**: {block_a.rest_seconds} segundos
- **Rondas**: {block_a.rounds}
- **Peso**: 2x{session.pair_weight}kg

| Ejercicio | Sets | Reps | Peso | Notas |
|-----------|------|------|------|-------|
{block_a_rows}

**Total reps**: {total_block_a_reps}
**Volumen estimado**: {total_block_a_reps * session.pair_weight * 2:,} kg

---

## 💪 Accesorio

| Ejercicio | Esquema | Notas |
|-----------|---------|-------|
| {accessory_ex.name} | {acc_notes} | Prioridad del día |

---

## ⚡ Block B (Finishers)
{block_b_sections}

---

## 📊 Registro Post-Sesión

### Métricas
- **Tiempo total**: 
- **RPE promedio**: /10
- **Energía**: ⭐⭐⭐⭐⭐ (1-5)
- **Sueño (horas)**: 
- **Peso corporal**: kg
- **Recuperación**: 😫 🥱 😐 🙂 😄 (1-5)

### Notas
<!-- Registra cómo te sentiste, qué pesos usaste, ajustes para la próxima vez -->


### Próxima Sesión
- [ ] Ajustar peso en 
- [ ] Aumentar reps en 
- [ ] Trabajar técnica en 

---

## Tags
{tags}

---

*Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')} via kb-cli*
"""


def _render_finisher(exercise, index: int) -> str:
    """Render a single finisher exercise."""
    labels = ["A", "B", "C"]
    label = labels[index - 1] if index <= len(labels) else str(index)

    load_str = f"{exercise.load_kg}kg" if exercise.load_kg else "BW"

    return f"""### {label}: {exercise.name}
- **Peso**: {load_str}
- **Esquema**: {exercise.notes}
- **Notas post-sesión**:"""


def _estimate_accessory_reps(emphasis: Emphasis) -> int:
    """Estimate total reps for accessory based on emphasis."""
    estimates = {
        Emphasis.LEGS: 25,
        Emphasis.PULLUPS: 25,
        Emphasis.DIPS: 30,
        Emphasis.CORE: 36,
    }
    return estimates.get(emphasis, 25)


def _get_goal(day_type: DayType) -> str:
    """Get goal description for day type."""
    goals = {
        DayType.PRACTICE: "Técnica y calidad de movimiento",
        DayType.STRENGTH: "Fuerza con cargas moderadas",
        DayType.STRENGTH_ENDURANCE: "Resistencia de fuerza",
        DayType.WORK_CAPACITY: "Capacidad de trabajo y densidad",
        DayType.DAILY_WORK: "Trabajo diario consistente",
    }
    return goals.get(day_type, "Entrenamiento")


def _get_rpe_target(day_type: DayType) -> int:
    """Get target RPE for day type."""
    rpe_targets = {
        DayType.PRACTICE: 6,
        DayType.STRENGTH: 7,
        DayType.STRENGTH_ENDURANCE: 7,
        DayType.WORK_CAPACITY: 8,
        DayType.DAILY_WORK: 6,
    }
    return rpe_targets.get(day_type, 6)


def _generate_tags(day_type: DayType, emphasis: Emphasis, week: int) -> str:
    """Generate Obsidian tags."""
    base_tags = ["#session", f"#{day_type.value}", f"#{emphasis.value}", f"#week{week}"]

    # Add contextual tags
    if day_type in (DayType.PRACTICE, DayType.DAILY_WORK):
        base_tags.append("#recovery" if day_type == DayType.DAILY_WORK else "#technique")

    if emphasis == Emphasis.CORE:
        base_tags.append("#stability")
    elif emphasis == Emphasis.LEGS:
        base_tags.append("#squat")
    elif emphasis in (Emphasis.PULLUPS, Emphasis.DIPS):
        base_tags.append("#calisthenics")

    return " ".join(base_tags)
