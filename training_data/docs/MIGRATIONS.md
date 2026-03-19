# Migration History

| Version | File | Description | Applied |
|---------|------|-------------|---------|
| 001 | 001_extraction_schema.sql | Reddit extraction tables | ✅ |
| 002 | 002_exercise_dictionary.sql | Exercise canonicalization | ✅ |
| 003 | 003_sample_extraction.sql | Sample data K001 | ✅ |
| 004 | 004_fixes_post_review.sql | Post-review fixes | ✅ |
| 005 | 005_timezone_docs.sql | Timezone documentation | ✅ |
| 006 | 006_fk_constraints.sql | FK ON DELETE constraints | ✅ |
| 007 | 007_data_quality.sql | Data quality triggers | ✅ |
| 008 | 008_training_data_seed.sql | Seed 69 exercises + 6 week templates | ✅ |
| 009 | 009_generator_tables.sql | Generator tables (muscle_groups, workout_presets) | ✅ |
| 010 | 010_canonicalization_disciplined.sql | Disciplined exercise canonicalization (3-bucket) | ✅ |
| 011 | 011_complete_exercise_muscles.sql | Complete 13 exercise_muscles mappings (262 total) | ✅ |
| 012 | 012_sync_exercise_dictionary.sql | Sync dictionary with exercises (97 entries) | ✅ |
| 013 | 013_seed_training_cycles.sql | Create 7 training cycles for all programs | ✅ |
| 014 | 014_link_cycle_weeks.sql | Link cycles to week templates (46 entries) | ✅ |

## Applying Migrations

```bash
for migration in infra/migrations/*.sql; do
    echo "Applying: $migration"
    sqlite3 data/training.db < "$migration" || exit 1
done
```

## Rollback

Para rollback (restaurar desde backup):
```bash
cp backups/training.db.backup.<timestamp> data/training.db
```

## Timezone Handling

All datetime fields store **UTC time**. Use `datetime('now', 'localtime')` in queries for local time conversion.

---

## Changelog

### 2026-03-19: Phase 3 Completion

**State:** Production-ready

| Metric | Count |
|--------|-------|
| Exercises | 92 |
| Exercise Dictionary | 97 |
| Week Templates | 7 |
| Day Templates | 29 |
| Muscle Groups | 15 |
| Exercise Muscles | 262 |
| Workout Presets | 4 |
| Training Cycles | 1 |

**Migrations Applied:**
- `011_complete_exercise_muscles.sql` - Mapped remaining 13 exercises to muscle groups
- `012_sync_exercise_dictionary.sql` - Added 14 missing dictionary entries

**Verification:**
- `PRAGMA integrity_check` → `ok`
- `PRAGMA foreign_key_check` → (empty, no violations)
- All CLI commands functional: `week`, `day`, `exercises`

### 2026-03-17: Initial Seed

- Extracted 92 exercises from PDF knowledge base
- Created 7 week templates (Week A, Strength Evolution, KBOMG V1/V2, 2D-1R, 88kg, IEE)
- Added generator tables: `muscle_groups`, `exercise_muscles`, `workout_presets`
- Established movement pattern vocabulary contract
