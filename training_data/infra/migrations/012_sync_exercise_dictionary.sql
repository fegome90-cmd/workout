-- Migration 012: Sync exercise_dictionary with exercises table
-- Date: 2026-03-19
-- Purpose: Add dictionary entries for 14 exercises that are missing them

PRAGMA foreign_keys = ON;

BEGIN;

-- Add missing exercise_dictionary entries for exercises without them
INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, equipment_type, movement_pattern, description, is_verified)
SELECT 
    e.name as canonical_name,
    '[]' as aliases,
    CASE 
        WHEN e.code LIKE 'BW%' THEN 'bodyweight'
        WHEN e.code LIKE 'KB%' THEN 'kettlebell_single'
        ELSE 'unknown'
    END as equipment_type,
    CASE 
        WHEN e.category = 'ballistic' THEN 'hinge'
        WHEN e.name LIKE '%RDL%' OR e.name LIKE '%Deadlift%' OR e.name LIKE '%Dead%' THEN 'hinge'
        WHEN e.name LIKE '%Pushup%' THEN 'press_horizontal'
        WHEN e.name LIKE '%Swing%' THEN 'hinge'
        WHEN e.name LIKE '%Clean%' THEN 'hinge'
        WHEN e.name LIKE '%Lunge%' OR e.name LIKE '%Squat%' THEN 'squat'
        ELSE 'unknown'
    END as movement_pattern,
    e.name || ' - exercise from training data seed' as description,
    1 as is_verified
FROM exercises e
LEFT JOIN exercise_dictionary ed ON e.name = ed.canonical_name
WHERE ed.canonical_name IS NULL;

COMMIT;

-- Verification
SELECT 'Dictionary entries: ' || COUNT(*) FROM exercise_dictionary;
SELECT 'Exercises: ' || COUNT(*) FROM exercises;
SELECT 'Unmatched exercises: ' || COUNT(*) FROM exercises e
LEFT JOIN exercise_dictionary ed ON e.name = ed.canonical_name
WHERE ed.canonical_name IS NULL;
