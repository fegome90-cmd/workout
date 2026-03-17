-- Kettlebell Training Database Schema
-- Based on redditor's Block A + Accessory + Block B structure
-- With 1 day work / 1 day rest alternation

-- Enable foreign keys and WAL mode
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- =============================================================================
-- CATALOG TABLES (Static reference data)
-- =============================================================================

-- Exercise catalog with equipment and category
CREATE TABLE IF NOT EXISTS exercises (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL CHECK(category IN ('ballistic', 'grind', 'accessory', 'conditioning')),
    equipment TEXT NOT NULL DEFAULT 'kettlebell',
    weight_type TEXT CHECK(weight_type IN ('single', 'double', 'bodyweight')),
    description TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Training phases/types
CREATE TABLE IF NOT EXISTS training_types (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    rest_between_rounds_seconds INTEGER
);

-- Block types (A, Accessory, B)
CREATE TABLE IF NOT EXISTS block_types (
    id INTEGER PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,  -- 'A', 'accessory', 'B'
    name TEXT NOT NULL,
    description TEXT,
    sequence_order INTEGER NOT NULL  -- 1, 2, 3
);

-- =============================================================================
-- TEMPLATE TABLES (Program structure)
-- =============================================================================

-- Week templates (Week A, Week B, etc.)
CREATE TABLE IF NOT EXISTS week_templates (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,  -- 'Week A', 'Week B'
    description TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

-- Day templates within a week
CREATE TABLE IF NOT EXISTS day_templates (
    id INTEGER PRIMARY KEY,
    week_template_id INTEGER NOT NULL,
    day_number INTEGER NOT NULL CHECK(day_number BETWEEN 1 AND 7),
    day_type TEXT NOT NULL CHECK(day_type IN ('work', 'rest')),
    training_type_id INTEGER,  -- NULL for rest days
    notes TEXT,
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (training_type_id) REFERENCES training_types(id),
    UNIQUE(week_template_id, day_number)
);

-- Block definitions for a specific day (Block A, Accessory, Block B)
CREATE TABLE IF NOT EXISTS day_block_templates (
    id INTEGER PRIMARY KEY,
    day_template_id INTEGER NOT NULL,
    block_type_id INTEGER NOT NULL,
    rest_seconds INTEGER DEFAULT 120,
    notes TEXT,
    FOREIGN KEY (day_template_id) REFERENCES day_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (block_type_id) REFERENCES block_types(id)
);

-- Exercises within a block template
CREATE TABLE IF NOT EXISTS block_exercise_templates (
    id INTEGER PRIMARY KEY,
    day_block_template_id INTEGER NOT NULL,
    exercise_id INTEGER NOT NULL,
    sets INTEGER NOT NULL DEFAULT 1,
    reps_per_set INTEGER NOT NULL,
    reps_per_side INTEGER,  -- For unilateral exercises
    suggested_weight_kg REAL,
    weight_is_per_kettlebell BOOLEAN DEFAULT 0,  -- For double KB exercises
    notes TEXT,
    sequence_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (day_block_template_id) REFERENCES day_block_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id)
);

-- Finisher exercises (Block B has A, B, C, D subsections)
CREATE TABLE IF NOT EXISTS finisher_templates (
    id INTEGER PRIMARY KEY,
    day_block_template_id INTEGER NOT NULL,  -- Must be a Block B
    subsection_code TEXT NOT NULL,  -- 'A', 'B', 'C', 'D'
    emphasis TEXT,  -- 'Practice', 'Strength', 'Shoulders', 'Legs', 'Grip/Core', 'Conditioning'
    exercise_id INTEGER NOT NULL,
    weight_kg REAL,
    reps_per_side INTEGER,
    total_reps INTEGER,
    duration_seconds INTEGER,  -- For holds, carries
    notes TEXT,
    sequence_order INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (day_block_template_id) REFERENCES day_block_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id)
);

-- =============================================================================
-- SESSION LOG TABLES (Actual training records)
-- =============================================================================

-- Training sessions (actual workouts performed)
CREATE TABLE IF NOT EXISTS training_sessions (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,  -- ISO date: YYYY-MM-DD
    day_template_id INTEGER,
    week_template_id INTEGER,
    bodyweight_kg REAL,
    sleep_hours REAL,
    energy_level INTEGER CHECK(energy_level BETWEEN 1 AND 5),
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (day_template_id) REFERENCES day_templates(id),
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id)
);

-- Sets performed during a session
CREATE TABLE IF NOT EXISTS session_sets (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    block_type_id INTEGER NOT NULL,
    exercise_id INTEGER NOT NULL,
    set_number INTEGER NOT NULL,
    reps INTEGER NOT NULL,
    weight_kg REAL,
    is_left_side BOOLEAN,  -- NULL for bilateral, 0 for right, 1 for left
    duration_seconds INTEGER,  -- For holds, carries
    rest_after_seconds INTEGER,
    rpe INTEGER CHECK(rpe BETWEEN 1 AND 10),  -- Rate of Perceived Exertion
    notes TEXT,
    FOREIGN KEY (session_id) REFERENCES training_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (block_type_id) REFERENCES block_types(id),
    FOREIGN KEY (exercise_id) REFERENCES exercises(id)
);

-- Finisher sets (for Block B subsections)
CREATE TABLE IF NOT EXISTS session_finisher_sets (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    subsection_code TEXT NOT NULL,
    emphasis TEXT,
    exercise_id INTEGER NOT NULL,
    weight_kg REAL,
    reps_per_side INTEGER,
    total_reps INTEGER,
    duration_seconds INTEGER,
    notes TEXT,
    FOREIGN KEY (session_id) REFERENCES training_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id)
);

-- =============================================================================
-- PROGRESSION TRACKING
-- =============================================================================

-- Weight recommendations by exercise and training type
CREATE TABLE IF NOT EXISTS weight_recommendations (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL,
    training_type_id INTEGER,
    recommended_weight_kg REAL NOT NULL,
    weight_is_per_kettlebell BOOLEAN DEFAULT 0,
    notes TEXT,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id),
    FOREIGN KEY (training_type_id) REFERENCES training_types(id),
    UNIQUE(exercise_id, training_type_id)
);

-- =============================================================================
-- INDEXES
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_day_templates_week ON day_templates(week_template_id);
CREATE INDEX IF NOT EXISTS idx_day_block_templates_day ON day_block_templates(day_template_id);
CREATE INDEX IF NOT EXISTS idx_block_exercise_templates_block ON block_exercise_templates(day_block_template_id);
CREATE INDEX IF NOT EXISTS idx_session_sets_session ON session_sets(session_id);
CREATE INDEX IF NOT EXISTS idx_session_sets_exercise ON session_sets(exercise_id);
CREATE INDEX IF NOT EXISTS idx_training_sessions_date ON training_sessions(date);
