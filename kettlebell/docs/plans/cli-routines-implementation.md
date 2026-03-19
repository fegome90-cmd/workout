# Plan: CLI de Generación de Rutinas (ImportantDig1191 Style)

## Objetivo
Implementar CLI `kb routines` que genere sesiones válidas según gramática:
- Block A: circuito full-body (4 movimientos)
- Accessory: prioridad específica
- Block B: finishers por énfasis

## Estructura Target
```
scripts/cli/
├── __init__.py
├── main.py
├── commands/
│   ├── __init__.py
│   └── create_session.py
├── generators/
│   ├── __init__.py
│   ├── block_a.py
│   ├── accessory.py
│   ├── block_b.py
│   └── session_builder.py
├── models/
│   ├── __init__.py
│   ├── enums.py
│   └── session.py
└── templates/
    └── markdown.py
```

## Lotes de Implementación

### Lote 1: Estructura Base
- [ ] Crear directorios
- [ ] Definir enums (DayType, Emphasis)
- [ ] Dataclass Session con validación
- [ ] Entry point typer básico

### Lote 2: Generadores
- [ ] block_a.py - mapping por DayType
- [ ] accessory.py - lógica por emphasis
- [ ] block_b.py - finishers
- [ ] session_builder.py - orquestador

### Lote 3: Output y CLI
- [ ] templates/markdown.py
- [ ] commands/create_session.py
- [ ] Integración main.py

### Lote 4: Persistencia (Opcional)
- [ ] Guardar en DB SQLite
- [ ] Comando list-sessions

## Validaciones
- Block A SIEMPRE 4 ejercicios
- Pesos mínimos por tipo
- Estructura completa antes de output

## Comando Target
```bash
kb routines create "Semana A - Día 1" \
  --day-type strength \
  --emphasis legs \
  --pair-weight 20 \
  --single-weight 24 \
  --heavy-weight 32
```
