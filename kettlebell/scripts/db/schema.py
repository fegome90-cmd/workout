"""
SQLite Schema for Workout Data Pipeline

Tables:
- exercise_detail: Main workout exercises
- block_summary: Summary by block (main, accessory, finisher)
- session_summary: Summary by session (day)
"""

# Table: exercise_detail (main table)
EXERCISE_DETAIL_TABLE = """
CREATE TABLE IF NOT EXISTS exercise_detail (
    detail_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    block_id TEXT NOT NULL,
    exercise_order INTEGER,
    exercise_name_raw TEXT,
    exercise_name_canonical TEXT,
    confidence TEXT CHECK(confidence IN ('high', 'medium', 'unresolved')),
    movement_pattern TEXT CHECK(movement_pattern IN ('hinge', 'press', 'squat', 'pull', 'push', 'carry', 'core', 'cardio', 'mixed')),
    role_in_session TEXT CHECK(role_in_session IN ('main_circuit', 'accessory', 'finisher', 'prep', 'mobility')),
    implement_type TEXT CHECK(implement_type IN ('kettlebell_double', 'kettlebell_single', 'barbell', 'sandbag', 'bodyweight', 'machine_cardio', 'mixed')),
    load_raw TEXT,
    external_load_per_rep_kg REAL,
    bodyweight_load_kg_raw REAL,
    system_load_per_rep_kg REAL,
    sets INTEGER,
    reps_per_set_raw TEXT,
    total_reps_raw TEXT,
    total_reps_num REAL,
    count_type TEXT CHECK(count_type IN ('total_reps', 'time_duration', 'fractional_reps', 'hold_time', 'mixed')),
    time_under_work_raw TEXT,
    volume_load_external_kg REAL,
    volume_load_system_kg REAL,
    include_in_volume_calc INTEGER DEFAULT 1,
    performance_outcome_raw TEXT,
    notes_raw TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Table: block_summary
BLOCK_SUMMARY_TABLE = """
CREATE TABLE IF NOT EXISTS block_summary (
    block_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    block_label_raw TEXT,
    block_type TEXT CHECK(block_type IN ('main', 'accessory', 'finisher', 'mixed')),
    comparable_volume_load_kg REAL DEFAULT 0,
    system_volume_load_kg REAL,
    counted_exercises_n INTEGER DEFAULT 0,
    excluded_exercises_n INTEGER DEFAULT 0,
    work_time_raw TEXT,
    density_load_kg_per_min REAL,
    block_notes TEXT,
    FOREIGN KEY (session_id) REFERENCES session_summary(session_id)
);
"""

# Table: session_summary
SESSION_SUMMARY_TABLE = """
CREATE TABLE IF NOT EXISTS session_summary (
    session_id TEXT PRIMARY KEY,
    session_date_raw TEXT,
    session_type_raw TEXT,
    duration_total_raw TEXT,
    avg_hr_raw TEXT,
    main_block_volume_kg REAL,
    accessory_volume_kg REAL,
    finisher_volume_kg REAL,
    session_comparable_volume_kg REAL,
    session_density_kg_per_min REAL,
    peak_external_load_kg REAL,
    excluded_work_elements TEXT,
    validation_notes TEXT,
    reddit_url TEXT UNIQUE,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

# Indexes
INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_exercise_session ON exercise_detail(session_id);",
    "CREATE INDEX IF NOT EXISTS idx_exercise_block ON exercise_detail(block_id);",
    "CREATE INDEX IF NOT EXISTS idx_block_session ON block_summary(session_id);",
    "CREATE INDEX IF NOT EXISTS idx_session_date ON session_summary(session_date_raw);",
    "CREATE INDEX IF NOT EXISTS idx_session_url ON session_summary(reddit_url);",
]

ALL_TABLES = [
    SESSION_SUMMARY_TABLE,
    BLOCK_SUMMARY_TABLE,
    EXERCISE_DETAIL_TABLE,
]


def get_create_statements() -> list[str]:
    """Return all CREATE TABLE statements in order (respecting FK dependencies)."""
    return ALL_TABLES + INDEXES


def get_schema_hash() -> str:
    """Return a hash of the schema for versioning."""
    import hashlib

    schema_str = "".join(ALL_TABLES + INDEXES)
    return hashlib.sha256(schema_str.encode()).hexdigest()[:8]
