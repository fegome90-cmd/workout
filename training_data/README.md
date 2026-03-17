# Training Data - Kettlebell Workout Tracker

SQLite database for tracking kettlebell training based on the redditor's Block A + Accessory + Block B structure.

**Features**:
- ✅ Core schema for workout templates
- ✅ Reddit data extraction schema with audit trail
- ✅ Granularity decision framework
- ✅ Python CLI with Typer + Rich
- ✅ Security reviewed and hardened
- ✅ Comprehensive indexes for performance

**Status**: Production-ready after comprehensive review (see `REVIEW_REPORT.md`)

## Structure

```
training_data/
├── training.db              # SQLite database (WAL mode)
├── schema.sql               # Core schema (templates + sessions)
├── seed_data.sql            # Week A program data
├── training_cli.py          # CLI with Typer + Rich
├── pyproject.toml           # Python dependencies
├── migrations/
│   ├── 001_extraction_schema.sql      # Reddit extraction tables
│   ├── 002_exercise_dictionary.sql    # Canonical exercise names
│   └── 003_sample_extraction.sql      # Example: K001 (17.03.26)
├── docs/
│   └── granularity_decision_guide.md  # Extraction decision framework
└── README.md                # This file
```

## Schema Overview

### Core Schema (Templates)

| Table | Purpose |
|-------|---------|
| `exercises` | Exercise catalog (swings, snatches, presses, etc.) |
| `training_types` | Training phases (Practice, Strength, Endurance, Daily Work) |
| `block_types` | Block types (A, Accessory, B) |
| `week_templates` | Week definitions (Week A, Week B, etc.) |
| `day_templates` | Day definitions within a week |

### Extraction Schema (Reddit Data)

| Table | Purpose | Granularity |
|-------|---------|-------------|
| `reddit_sources` | Raw Reddit posts/comments | Source |
| `extracted_sessions` | Parsed training sessions | Session |
| `extracted_blocks` | Blocks (A, Accessory, B, mixed) | Block |
| `extracted_exercises` | Exercises/subblocks | Exercise/Subblock |
| `extraction_decisions` | Audit trail for decisions | Meta |
| `exercise_dictionary` | Canonical names & aliases | Reference |

### Template Tables (Program Structure)

| Table | Purpose |
|-------|---------|
| `week_templates` | Week definitions (Week A, Week B, etc.) |
| `day_templates` | Day definitions within a week (work/rest) |
| `day_block_templates` | Block definitions for each day |
| `block_exercise_templates` | Exercises within Block A and Accessory |
| `finisher_templates` | Block B finisher exercises (A, B, C, D subsections) |

### Session Tables (Training Logs)

| Table | Purpose |
|-------|---------|
| `training_sessions` | Actual workout sessions |
| `session_sets` | Sets performed during a session |
| `session_finisher_sets` | Finisher sets (Block B) |

### Progression Tables

| Table | Purpose |
|-------|---------|
| `weight_recommendations` | Suggested weights by exercise and training type |

## Week A Program Summary

| Day | Type | Block A | Accessory | Block B |
|-----|------|---------|-----------|---------|
| 1 | Practice | 5x5 (100 reps) | Ring Dips 5x8 | A: Practice, B: Shoulders, C: Legs |
| 2 | Rest | — | — | Mobility |
| 3 | Strength | 5x5 (100 reps) | Tricep Ext 5x10 | A: Strength, B: Practice, C: Grip/Core |
| 4 | Rest | — | — | Recovery |
| 5 | Endurance | 5x10 (200 reps) | Ring Rows 5x10 | A: Practice, B: Shoulders, C: Legs |
| 6 | Rest | — | — | Mobility |
| 7 | Daily Work | 5x5 (100 reps) | Pull-ups 5x6 | A: Practice, B: Shoulders, C: Legs, D: Conditioning |

## Weight Guidelines

| Weight | Use For |
|--------|---------|
| 2x14-16 kg | Endurance, practice, beginners |
| 2x20 kg | Strength, solid technique |
| 24 kg | Unilateral practice, snatch, press, holds |
| 28 kg | Clean & Press, lunges, heavier unilateral |
| 32 kg | Goblet squat, carries, marches, heavy swings |

## Progression Rules

| Block | Rule |
|-------|------|
| Block A | Technique → Reps → Load |
| Accessory | Clean reps before difficulty |
| Block B | Quality over fatigue |

## Extraction System

### Master Extraction Template (3 Levels)

Based on Reddit analysis, the schema supports:

1. **Session Card** (`extracted_sessions`)
   - Date, type, duration, HR
   - Source metadata (URL, author, layer)
   - Status: `completa`, `parcial`, `ambigua`, `descartada`
   - Non-training tail (Daily Bread, etc.)

2. **Block Row** (`extracted_blocks`)
   - Block types: `main`, `accessory`, `finisher`, `mixed`
   - Implements: `kettlebell_double`, `barbell`, `mixed`
   - Count types: `total_reps`, `time_duration`, `fractional_reps`, `mixed`
   - Performance outcomes: `PR`, `Fail`, etc.

3. **Exercise/Subblock Row** (`extracted_exercises`)
   - Subblock codes: `A:`, `B:`, `C:` (for Block B)
   - Confidence levels: `high`, `medium`, `low`, `unresolved`
   - Movement patterns: `hinge`, `press_vertical`, `squat`, etc.
   - **Always preserves raw text** alongside canonical names

### Example Extraction: K001 (17.03.26)

```sql
-- View complete extraction
SELECT 
    es.session_id,
    es.session_date_raw,
    es.session_type_raw,
    es.duration_total_raw,
    es.non_training_tail
FROM extracted_sessions es
WHERE es.session_id = 'K001';

-- View blocks
SELECT block_id, block_label_raw, block_type, count_raw
FROM extracted_blocks eb
JOIN extracted_sessions es ON eb.session_id = es.id
WHERE es.session_id = 'K001';

-- View exercises with confidence
SELECT detail_id, exercise_name_raw, confidence, count_raw
FROM extracted_exercises ee
JOIN extracted_sessions es ON ee.session_id = es.id
WHERE es.session_id = 'K001';
```

### Granularity Decision Guide

See `docs/granularity_decision_guide.md` for:
- Decision tree (Session → Block → Subblock → Exercise → Outcome)
- Rules for cutting between block vs exercise
- Examples: complex continuous, mixed implements, fractional reps
- Checklist for extraction validation

## Quick Queries

### View Week A Schedule
```sql
SELECT d.day_number, d.day_type, COALESCE(t.name, 'Rest') as training_type, d.notes
FROM day_templates d
LEFT JOIN training_types t ON d.training_type_id = t.id
WHERE d.week_template_id = 1
ORDER BY d.day_number;
```

### View Day 1 Block A Exercises
```sql
SELECT e.name, bet.sets, bet.reps_per_set, bet.suggested_weight_kg
FROM block_exercise_templates bet
JOIN exercises e ON bet.exercise_id = e.id
JOIN day_block_templates dbt ON bet.day_block_template_id = dbt.id
JOIN day_templates d ON dbt.day_template_id = d.id
WHERE d.day_number = 1 AND dbt.block_type_id = 1;
```

### View Finishers for a Day
```sql
SELECT ft.subsection_code, ft.emphasis, e.name, ft.weight_kg, ft.reps_per_side, ft.total_reps
FROM finisher_templates ft
JOIN exercises e ON ft.exercise_id = e.id
JOIN day_block_templates dbt ON ft.day_block_template_id = dbt.id
WHERE dbt.day_template_id = 1
ORDER BY ft.sequence_order;
```

### Log a Training Session
```sql
INSERT INTO training_sessions (date, day_template_id, week_template_id, energy_level, notes)
VALUES ('2026-03-17', 1, 1, 4, 'Good session, felt strong');
```

### Log a Set
```sql
INSERT INTO session_sets (session_id, block_type_id, exercise_id, set_number, reps, weight_kg, rpe)
VALUES (1, 1, 1, 1, 5, 16.0, 6);
```

## CLI Usage

```bash
# Open database
sqlite3 training.db

# Show tables
.tables

# Show schema
.schema exercises

# Export to CSV
.headers on
.mode csv
.output week_a_schedule.csv
SELECT * FROM day_templates WHERE week_template_id = 1;
.output stdout
```

## Reddit Data Integration

### Status: COMPLETE ✅

Successfully integrated 3 training sessions from Reddit (ImportantDig1191).

### Sessions Added

| Session | Date | Type | Load | Exercises |
|---------|------|------|------|-----------|
| K002 | 2026-03-14 | return | 2x20kg | 15 |
| K003 | 2026-03-15 | practice | 2x24kg | 13 |
| K004 | 2026-03-16 | practice | 2x24kg | 12 |

**Total: 40 exercises extracted**

### Data Quality

- **High confidence**: 31 exercises (78%)
- **Medium confidence**: 9 exercises (22%)
- **Rejected noise**: 0 false positives

### Extraction Pipeline

1. **Scraper**: Puppeteer + Chrome DevTools Protocol
2. **Parser v2**: Multi-stage parser with confidence scoring
3. **Integration**: `integrate_reddit_data.py`

### Key Features

- ✅ No generic noise ("Training", "Practice", etc.)
- ✅ Abbreviation expansion (PU → Pull Up, OAPU → One Arm Push Up)
- ✅ Context-aware validation (Ring only with valid exercise)
- ✅ Full trazability (raw_text preserved)
- ✅ Professional schema compliance

### Validation

All data passes schema validation:
- Foreign key constraints
- Check constraints (confidence levels, movement patterns)
- Index optimization

