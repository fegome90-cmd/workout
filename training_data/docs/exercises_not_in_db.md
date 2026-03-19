# Ejercicios fuera de la base de datos

Ejercicios usados en sesiones que aún no están registrados en `training.db`.
Este archivo sirve como índice para su posterior inserción en la tabla `exercises`.

> **Propósito**: Trazar ejercicios ad-hoc usados en rutinas para que no se pierdan.
> Cuando se confirme su uso recurrente, migrar a la DB con un INSERT apropiado.

---

## Pendientes de migrar

### 1. Abs Wheel (Ab Wheel Rollout)
- **Categoría**: accessory
- **Equipo**: ab_wheel
- **Weight type**: bodyweight
- **Patrón de movimiento**: anti-extension
- **Músculos primarios**: recto abdominal, oblicuos, serrato
- **Plano**: sagittal (anti-extensión)
- **Descripción**: Rollout con rueda abdominal desde posición de rodillas. Extender controladamente, mantener columna neutra, volver con fuerza del core.
- **Variaciones**: desde rodillas (standard), desde pies (avanzado), rollout lateral
- **Primera aparición**: `2026-03-17 - Turno Noche - Practice Core.md`
- **Usado como**: Block B Finisher A — 4x8 BW

```sql
-- INSERT pendiente:
INSERT INTO exercises (name, category, equipment, weight_type, description)
VALUES ('Abs Wheel', 'accessory', 'ab_wheel', 'bodyweight',
        'Rollout con rueda abdominal. Anti-extensión lumbar bajo carga.');
```

### 2. Banana Boat (Banana Hold)
- **Categoría**: conditioning
- **Equipo**: bodyweight
- **Weight type**: bodyweight
- **Patrón de movimiento**: anti-extension isométrico
- **Músculos primarios**: recto abdominal, flexores de cadera, erectores espinales
- **Plano**: sagittal (anti-extensión isométrica)
- **Descripción**: Posición de "banana" — cuerpo recto boca arriba con lumbar pegada al suelo, hombros y pies elevados. Hold isométrico. Activa cadena anterior abdominal sin compresión lumbar.
- **Variaciones**: hold estático, rockers (balanceo lateral), arms overhead
- **Primera aparición**: `2026-03-17 - Turno Noche - Practice Core.md`
- **Usado como**: Block B Finisher B — 4x10s hold
- **Notas**: Excelente para usuarios con dolor lumbar — fortalece la cadena anterior sin carga axial

```sql
-- INSERT pendiente:
INSERT INTO exercises (name, category, equipment, weight_type, description)
VALUES ('Banana Boat', 'conditioning', 'bodyweight', 'bodyweight',
        'Hold isométrico en banana. Anti-extensión sin carga lumbar. Prioriza cadena anterior abdominal.');
```

### 3. Windmill
- **Categoría**: grind
- **Equipo**: kettlebell
- **Weight type**: single
- **Patrón de movimiento**: hip hinge + lateral flexión controlada
- **Músculos primarios**: oblicuos, glúteo medio, erectores espinales, hombro (estabilizador)
- **Plano**: frontal (lateral) con componente transversal
- **Descripción**: KB overhead en una mano, hinge de cadera lateral mientras se toca el pie opuesto con la mano libre. Movimiento de movilidad + fuerza rotacional del core.
- **Variaciones**: windmill sin peso, windmill con KB, windmill con pausa abajo
- **Primera aparición**: `2026-03-17 - Turno Noche - Practice Core.md`
- **Usado como**: Block B Finisher C — 10kg, 6 reps x 4 sets
- **Notas**: Excelente para core transversal/rotacional. Con dolor lumbar, mantener peso moderado y enfocarse en el hinge de cadera (no flexión lumbar)

```sql
-- INSERT pendiente:
INSERT INTO exercises (name, category, equipment, weight_type, description)
VALUES ('Windmill', 'grind', 'kettlebell', 'single',
        'Hinge lateral con KB overhead. Trabajo rotacional y de estabilidad del core en plano frontal.');
```

---

## Estado de migración

| Ejercicio | En DB | Último uso | Migrado |
|-----------|-------|------------|---------|
| Abs Wheel | ❌ | 2026-03-17 | ❌ |
| Banana Boat | ❌ | 2026-03-17 | ❌ |
| Windmill | ❌ | 2026-03-17 | ❌ |

---

## Cómo migrar

Cuando un ejercicio se use en 2+ sesiones o se confirme como recurrente:

```bash
cd /Users/felipe_gonzalez/Developer/workout/training_data
sqlite3 training.db "INSERT INTO exercises (name, category, equipment, weight_type, description) VALUES (...);"
```

Luego actualizar este archivo marcando como ✅ Migrado.

---

*Última actualización: 2026-03-19*
