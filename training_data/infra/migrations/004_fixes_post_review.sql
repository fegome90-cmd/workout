-- Migration: Post-review fixes
-- Addresses issues found in comprehensive review

-- =============================================================================
-- FIX 1: Add missing indexes for performance
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_exercises_name ON exercises(name);
CREATE INDEX IF NOT EXISTS idx_exercise_dict_pattern ON exercise_dictionary(movement_pattern);
CREATE INDEX IF NOT EXISTS idx_extracted_exercises_name ON extracted_exercises(exercise_name_raw);
CREATE INDEX IF NOT EXISTS idx_extracted_blocks_type_implement ON extracted_blocks(block_type, implement_type);

-- =============================================================================
-- FIX 2: Add migration tracking table
-- =============================================================================

CREATE TABLE IF NOT EXISTS schema_migrations (
    id INTEGER PRIMARY KEY,
    migration_name TEXT NOT NULL UNIQUE,
    applied_at TEXT DEFAULT (datetime('now')),
    applied_by TEXT
);

INSERT INTO schema_migrations (migration_name, applied_by) VALUES 
('001_extraction_schema', 'review_process'),
('002_exercise_dictionary', 'review_process'),
('003_sample_extraction', 'review_process'),
('004_fixes_post_review', 'review_process');

-- =============================================================================
-- FIX 3: Add data quality constraints (soft - as comments for documentation)
-- =============================================================================

-- Note: reps_per_set should be > 0
-- Note: suggested_weight_kg should be >= 0
-- Note: duration_seconds should be >= 0 when not NULL

-- =============================================================================
-- FIX 4: Add helpful views for common queries
-- =============================================================================

-- View: Complete session extraction with source info
CREATE VIEW IF NOT EXISTS v_extracted_sessions_complete AS
SELECT 
    es.session_id,
    es.session_date_raw,
    es.session_type_raw,
    es.duration_total_raw,
    es.avg_hr_raw,
    es.session_status,
    es.validation_notes,
    rs.source_url,
    rs.author_username,
    rs.post_title
FROM extracted_sessions es
JOIN reddit_sources rs ON es.source_id = rs.id;

-- View: Block summary with exercise count
CREATE VIEW IF NOT EXISTS v_block_summary AS
SELECT 
    eb.block_id,
    eb.block_label_raw,
    eb.block_type,
    eb.count_raw,
    COUNT(ee.id) as exercise_count,
    GROUP_CONCAT(ee.exercise_name_raw, ' | ') as exercises
FROM extracted_blocks eb
LEFT JOIN extracted_exercises ee ON ee.block_id = eb.id
GROUP BY eb.id;

-- =============================================================================
-- FIX 5: Data validation queries (to be run periodically)
-- =============================================================================

-- Query to find sessions without blocks
-- SELECT es.session_id FROM extracted_sessions es
-- LEFT JOIN extracted_blocks eb ON eb.session_id = es.id
-- WHERE eb.id IS NULL AND es.session_status = 'completa';

-- Query to find exercises with low confidence
-- SELECT * FROM extracted_exercises WHERE confidence IN ('low', 'unresolved');
