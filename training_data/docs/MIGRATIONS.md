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
| 009 | 009_generator_tables.sql | Generator tables (muscle_groups, workout_presets) | ✅ |
| 010 | 010_canonicalization_disciplined.sql | Disciplined exercise canonicalization (3-bucket) | ✅ |

## Applying Migrations

```bash
for migration in infra/migrations/*.sql; do
    echo "Applying: $migration"
    sqlite3 training.db < "$migration" || exit 1
done
```

## Rollback

Para rollback de migration 006 (recrea tabla):
```bash
cp training.db.backup.<timestamp> training.db
```

## Timezone Handling

All datetime fields store **UTC time**. Use `datetime('now', 'localtime')` in queries for local time conversion.
