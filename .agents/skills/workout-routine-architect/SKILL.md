---
name: workout-routine-architect
description: Use when working in the Workout/kettlebell repository to create, adapt, validate, export, compare, or periodize workout routines, training sessions, day splits, Day A / Day B templates, weekly plans, mesocycles, kettlebell programs, Block A + Accessory + Block B structures, finishers, exercise substitutions, or Obsidian-ready session files. Always use this skill for requests about rutinas, sesiones, programación, bloques, finishers, ejercicios, workout builder, workout generator, or training structure in this repo, and prefer the repo CLIs and data sources over manual drafting.
compatibility: Requires the Workout repository with `training_data/` and `kettlebell/` directories and the local CLIs documented there.
search_hints: rutina sesion workout program block a block b accessory finisher day a day b split mesociclo kettlebell obsidian generator cli exercise substitution training structure
metadata:
  triggers:
    - rutina
    - sesion
    - day a
    - day b
    - split
    - block a
    - block b
    - accessory
    - finisher
    - mesociclo
    - workout builder
    - workout generator
    - obsidian workout
    - exercise substitution
---

# Workout Routine Architect

Create routines using the repository's existing tools before inventing anything manually.

## First steps

Always do this first:
1. Read `training_data/config/user.json`.
2. Read `resources/repo-workflow.md`.
3. Classify the request:
   - single session
   - Day A / Day B split
   - week plan
   - cycle / mesocycle
   - exercise search or substitution
   - export to file

## Source-of-truth order

When sources disagree, use this order:
1. Current user request
2. `training_data/config/user.json`
3. `training_data` DB and CLIs
4. `docs/training_data/personal_routines/` and `docs/training_data/programs/`
5. `docs/training_data/exercises/` and design docs
6. `kettlebell/scripts/cli/`
7. `kettlebell/src/features/workout/data/mockProgram.ts` only as UI reference, never as programming authority

## Mandatory rules

- Respect available equipment from `training_data/config/user.json`
- Prefer `Block A + Accessory + Block B`
- Core is anti-movement first: anti-extension, anti-rotation, anti-lateral flexion
- Respect shift/recovery constraints
- Prefer repo-known exercises and naming
- Prefer CLI-generated output when the user wants a file
- If you introduce an exercise not represented in repo sources, mark it explicitly as ad-hoc

## Tool preference

Use the existing repo tools in this order of preference:

### 1. `training_data/src/generator.py`
Use for:
- exercises by muscle group
- exercises by movement pattern
- presets
- custom workout drafts
- cycle exploration

### 2. `training_data/src/cli.py`
Use for:
- inspecting week/day templates
- viewing DB-backed blocks
- checking warmups
- understanding existing program structure

### 3. `kettlebell/scripts/cli/main.py`
Use for:
- generating preview sessions
- creating Obsidian-ready markdown files
- listing generated sessions
- producing final files for the user

### 4. Direct file reads
Use for:
- mining personal routines and program notes
- extracting programming rules not yet encoded in the CLIs
- validating that generated output matches the repo's real training language

## Output expectations

When you finish, include:
- what was created or decided
- which repo tools/files were used
- why the routine fits the constraints
- files created or modified
- any assumptions or caveats

If the user asks for files, prefer generating them through the repo CLI instead of writing markdown from scratch.
