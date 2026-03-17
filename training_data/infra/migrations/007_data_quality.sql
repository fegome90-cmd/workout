-- Migration 007: Data Quality Triggers

-- Trigger: reps_per_set must be > 0
CREATE TRIGGER IF NOT EXISTS trg_validate_reps_positive
BEFORE INSERT ON block_exercise_templates
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN NEW.reps_per_set <= 0 THEN
            RAISE(ABORT, 'reps_per_set must be positive')
    END;
END;

-- Trigger: suggested_weight_kg must be >= 0
CREATE TRIGGER IF NOT EXISTS trg_validate_weight_non_negative
BEFORE INSERT ON block_exercise_templates
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN NEW.suggested_weight_kg < 0 THEN
            RAISE(ABORT, 'suggested_weight_kg must be non-negative')
    END;
END;

-- Trigger: duration_seconds must be >= 0 when not NULL
CREATE TRIGGER IF NOT EXISTS trg_validate_duration_non_negative
BEFORE INSERT ON finisher_templates
FOR EACH ROW
BEGIN
    SELECT CASE
        WHEN NEW.duration_seconds IS NOT NULL AND NEW.duration_seconds < 0 THEN
            RAISE(ABORT, 'duration_seconds must be non-negative')
    END;
END;
