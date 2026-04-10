# Repo Workflow for Workout Routine Architect

## Primary tools

### A. Session generation CLI
Path: `kettlebell/scripts/cli/main.py`

Use when you need preview or final markdown session files.

Examples:
```bash
cd kettlebell
uv run python -m scripts.cli.main session create "Mi Sesión" \
  --day-type practice \
  --emphasis legs \
  --pair-weight 16 \
  --single-weight 20 \
  --heavy-weight 24 \
  --vault \
  --vault-pos 1:1 \
  --preview
```

```bash
cd kettlebell
uv run python -m scripts.cli.main plan week 1 --preview
```

### B. Training DB CLI
Path: `training_data/src/cli.py`

Use when you need to inspect existing week/day templates and DB-backed blocks.

Examples:
```bash
cd training_data
uv run python src/cli.py week --week 1
uv run python src/cli.py day 1 --week 1 --warmup
uv run python src/cli.py exercises
```

### C. Smart routine generator CLI
Path: `training_data/src/generator.py`

Use when you need to search the exercise catalog or build a draft from goals and targets.

Examples:
```bash
cd training_data
uv run python src/generator.py muscles
uv run python src/generator.py muscle shoulders
uv run python src/generator.py pattern hinge
uv run python src/generator.py presets --goal strength
uv run python src/generator.py build --goal strength --target quads,glutes,hamstrings --intensity high
```

### D. Optional export helper
Path: `training_data/src/obsidian_export.py`

Use when the user specifically wants export flows tied to the vault.

## Primary profile file

Read first:
- `training_data/config/user.json`

Use it for:
- equipment
- shift schedule
- recovery constraints
- injury constraints
- preferred structure
- default weights
- output conventions

## Programming authority docs

### Personal routines
- `docs/training_data/personal_routines/01-rutina-2d1r-sistema-puntaje.md`
- `docs/training_data/personal_routines/02-volumen-iee-control.md`
- `docs/training_data/personal_routines/03-rutina-88kg-178cm.md`

Use for:
- Day A / Day B logic
- AMRAP / EMOM / ladder patterns
- real finishers already used in this repo

### Program docs
- `docs/training_data/programs/01-strength-movement-evolution-10wk.md`
- `docs/training_data/programs/02-kbomg-8-week.md`
- `docs/training_data/programs/03-kbomg2-sample-week.md`

Use for:
- progression and sequencing
- block composition
- complexes and finishers

### Exercise references
- `docs/training_data/exercises/EXERCISE_INDEX.md`
- `docs/training_data/exercises/EXERCISES_BY_MOVEMENT_PATTERN.md`

Use for:
- existence checks
- substitutions
- pattern coverage

### Supporting docs
- `training_data/docs/GENERATOR_GUIDE.md`
- `docs/design/SESSION_DESIGN_SYSTEM.md`
- `kettlebell/scripts/cli/README.md`

## Practical defaults

From `training_data/config/user.json`:
- preferred structure: `block_a + accessory + block_b`
- pair weight default: 16kg
- single weight default: 20kg
- heavy weight default: 24kg
- output target: Obsidian markdown
- core philosophy: anti-extension, anti-rotation, anti-lateral flexion

## Standard flows

### Single session
1. Read profile
2. Check matching docs/examples if needed
3. Use `generator.py` for option discovery
4. Use `kettlebell/scripts/cli/main.py` for preview/final output

### Day A / Day B split
1. Read the 2D-1R routine first
2. Preserve across both days:
   - upper push
   - upper pull
   - lower pattern coverage
   - anterior/posterior chain coverage
   - core plane coverage
3. Reuse repo-known ladders and metcons when possible

### Exercise substitution
1. Identify the original exercise role and movement pattern
2. Use `generator.py pattern <pattern>` or `muscle <group>`
3. Keep the same session role: Block A, accessory, or finisher

## Direct DB fallback

If the CLIs are insufficient:
```bash
sqlite3 training_data/data/training.db ".tables"
sqlite3 training_data/data/training.db "SELECT name FROM exercises ORDER BY name LIMIT 20;"
```

## Output target

Session markdown usually belongs in:
- `training_data/rutinas/sessions/`

Note: this directory is gitignored in this repository.

## Do not do this

- Do not use `mockProgram.ts` as programming authority
- Do not invent unsupported equipment or loads
- Do not skip the shift/recovery logic from the profile
- Do not handwrite markdown first if the repo CLI can generate it
