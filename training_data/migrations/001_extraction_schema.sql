-- Migration: Add extraction schema for Reddit training data
-- Based on master extraction template from analysis

-- =============================================================================
-- SOURCE TABLES (Raw extraction from Reddit)
-- =============================================================================

-- Source posts/comments from Reddit
CREATE TABLE IF NOT EXISTS reddit_sources (
    id INTEGER PRIMARY KEY,
    source_url TEXT NOT NULL UNIQUE,
    source_type TEXT NOT NULL CHECK(source_type IN ('post', 'comment')),
    author_username TEXT,
    post_title TEXT,
    post_date_raw TEXT,
    post_date_iso TEXT,
    source_text_raw TEXT NOT NULL,
    extracted_at TEXT DEFAULT (datetime('now')),
    extraction_version INTEGER DEFAULT 1
);

-- =============================================================================
-- SESSION EXTRACTION (Ficha de sesión)
-- =============================================================================

CREATE TABLE IF NOT EXISTS extracted_sessions (
    id INTEGER PRIMARY KEY,
    session_id TEXT NOT NULL UNIQUE,  -- K001, K002, etc.
    source_id INTEGER NOT NULL,
    
    -- Source metadata
    source_layer TEXT CHECK(source_layer IN ('author_comment', 'post_title', 'both')),
    source_type TEXT CHECK(source_type IN ('post', 'comment')),
    
    -- Session identification
    session_date_raw TEXT NOT NULL,
    session_date_iso TEXT,
    session_type_raw TEXT NOT NULL,
    title_raw TEXT NOT NULL,
    
    -- Metrics
    duration_total_raw TEXT,
    duration_total_min REAL,
    avg_hr_raw TEXT,
    max_hr_raw TEXT,
    main_load_raw TEXT,
    
    -- Processing metadata
    non_training_tail TEXT,  -- Daily Bread, etc.
    session_status TEXT NOT NULL CHECK(session_status IN ('completa', 'parcial', 'ambigua', 'descartada')),
    validation_notes TEXT NOT NULL DEFAULT '',
    
    -- Link to structured template (if normalized)
    day_template_id INTEGER,
    week_template_id INTEGER,
    
    created_at TEXT DEFAULT (datetime('now')),
    
    FOREIGN KEY (source_id) REFERENCES reddit_sources(id) ON DELETE CASCADE,
    FOREIGN KEY (day_template_id) REFERENCES day_templates(id),
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id)
);

-- =============================================================================
-- BLOCK EXTRACTION (Fila de bloque)
-- =============================================================================

CREATE TABLE IF NOT EXISTS extracted_blocks (
    id INTEGER PRIMARY KEY,
    block_id TEXT NOT NULL,  -- K001-B1
    session_id INTEGER NOT NULL,
    
    -- Ordering and labeling
    block_order INTEGER NOT NULL,
    block_label_raw TEXT NOT NULL,
    block_type TEXT NOT NULL CHECK(block_type IN (
        'main', 'accessory', 'finisher', 'mixed', 'conditioning', 'stability'
    )),
    
    -- Raw content
    block_header_raw TEXT,
    implement_type TEXT CHECK(implement_type IN (
        'kettlebell_double', 'kettlebell_single', 'barbell', 'sandbag', 
        'bodyweight', 'mixed', 'unknown'
    )),
    load_raw TEXT,
    
    -- Count/performance
    count_type TEXT CHECK(count_type IN (
        'mixed', 'total_reps', 'time_duration', 'fractional_reps', 'sets_reps', 'unknown'
    )),
    count_raw TEXT,
    performance_outcome_raw TEXT,
    
    -- Notes
    block_notes_raw TEXT,
    
    -- Link to template
    block_type_id INTEGER,
    
    FOREIGN KEY (session_id) REFERENCES extracted_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (block_type_id) REFERENCES block_types(id),
    UNIQUE(block_id, session_id)
);

-- =============================================================================
-- EXERCISE/SUBBLOCK EXTRACTION (Fila de ejercicio o subbloque)
-- =============================================================================

CREATE TABLE IF NOT EXISTS extracted_exercises (
    id INTEGER PRIMARY KEY,
    detail_id TEXT NOT NULL,  -- K001-B1-E1
    session_id INTEGER NOT NULL,
    block_id INTEGER NOT NULL,
    
    -- Subblock labeling (for Block B subsections: A, B, C...)
    subblock_label_raw TEXT,  -- "A: Practice", "D: Shoulders"
    subblock_code TEXT,  -- "A", "B", "C", etc.
    subblock_emphasis TEXT,  -- "Practice", "Shoulders", "Legs"
    
    -- Exercise identification
    exercise_order INTEGER NOT NULL,
    exercise_name_raw TEXT NOT NULL,
    exercise_name_canonical TEXT,
    
    -- Confidence and classification
    confidence TEXT NOT NULL CHECK(confidence IN ('high', 'medium', 'low', 'unresolved')),
    movement_pattern TEXT CHECK(movement_pattern IN (
        'hinge', 'press_vertical', 'press_horizontal', 'squat', 'pull', 
        'carry', 'rotation', 'core_stability', 'conditioning', 
        'odd_object', 'complex_mixed', 'unknown'
    )),
    role_in_session TEXT CHECK(role_in_session IN (
        'main_circuit', 'accessory_strength', 'accessory_conditioning',
        'finisher', 'skill_practice', 'warmup', 'unknown'
    )),
    
    -- Implementation
    implement_type TEXT CHECK(implement_type IN (
        'kettlebell_double', 'kettlebell_single', 'barbell', 'dumbbell',
        'sandbag', 'bodyweight', 'rings', 'mixed', 'unknown'
    )),
    load_raw TEXT,
    
    -- Count/performance
    count_type TEXT NOT NULL CHECK(count_type IN (
        'total_reps', 'time_duration', 'fractional_reps', 'sets_reps', 
        'mixed', 'rpe_based', 'unknown'
    )),
    count_raw TEXT NOT NULL,
    rest_raw TEXT,
    performance_outcome_raw TEXT,
    
    -- Notes
    notes_raw TEXT,
    
    -- Link to canonical exercise
    exercise_id INTEGER,
    
    FOREIGN KEY (session_id) REFERENCES extracted_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (block_id) REFERENCES extracted_blocks(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id),
    UNIQUE(detail_id, session_id)
);

-- =============================================================================
-- GRANULARITY DECISION LOG (Audit trail for extraction decisions)
-- =============================================================================

CREATE TABLE IF NOT EXISTS extraction_decisions (
    id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    entity_type TEXT NOT NULL CHECK(entity_type IN ('session', 'block', 'subblock', 'exercise', 'outcome')),
    entity_id TEXT NOT NULL,
    decision_type TEXT NOT NULL,  -- 'granularity_level', 'mixed_block_handling', 'fractional_rep', etc.
    decision_reason TEXT NOT NULL,
    original_text_snippet TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    
    FOREIGN KEY (session_id) REFERENCES extracted_sessions(id) ON DELETE CASCADE
);

-- =============================================================================
-- EXERCISE CANONICALIZATION DICTIONARY
-- =============================================================================

CREATE TABLE IF NOT EXISTS exercise_dictionary (
    id INTEGER PRIMARY KEY,
    canonical_name TEXT NOT NULL UNIQUE,
    aliases TEXT,  -- JSON array of alternative names
    movement_pattern TEXT CHECK(movement_pattern IN (
        'hinge', 'press_vertical', 'press_horizontal', 'squat', 'pull',
        'carry', 'rotation', 'core_stability', 'conditioning',
        'odd_object', 'complex_mixed', 'unknown'
    )),
    primary_muscles TEXT,  -- JSON array
    equipment_type TEXT,
    description TEXT,
    is_verified BOOLEAN DEFAULT 0,
    created_at TEXT DEFAULT (datetime('now'))
);

-- =============================================================================
-- INDEXES
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_extracted_sessions_source ON extracted_sessions(source_id);
CREATE INDEX IF NOT EXISTS idx_extracted_sessions_status ON extracted_sessions(session_status);
CREATE INDEX IF NOT EXISTS idx_extracted_sessions_date ON extracted_sessions(session_date_raw);

CREATE INDEX IF NOT EXISTS idx_extracted_blocks_session ON extracted_blocks(session_id);
CREATE INDEX IF NOT EXISTS idx_extracted_blocks_type ON extracted_blocks(block_type);

CREATE INDEX IF NOT EXISTS idx_extracted_exercises_session ON extracted_exercises(session_id);
CREATE INDEX IF NOT EXISTS idx_extracted_exercises_block ON extracted_exercises(block_id);
CREATE INDEX IF NOT EXISTS idx_extracted_exercises_confidence ON extracted_exercises(confidence);
CREATE INDEX IF NOT EXISTS idx_extracted_exercises_name ON extracted_exercises(exercise_name_raw);

CREATE INDEX IF NOT EXISTS idx_exercise_dict_canonical ON exercise_dictionary(canonical_name);
