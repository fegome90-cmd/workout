-- Migration 011: Complete remaining exercise_muscles mappings
-- Date: 2026-03-19
-- Purpose: Map the final 13 exercises to their muscle groups

-- Backup reminder: Run this after backup
-- cp data/training.db backups/training.db.pre_011_$(date +%Y%m%d_%H%M%S)

PRAGMA foreign_keys = ON;

BEGIN;

-- BW7004 Half Kneeling Rotation (id=92) - Core rotation drill
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (92, 3, 'primary'),   -- core
    (92, 2, 'primary');   -- obliques

-- BW7005 Three Point Rotations (id=93) - Balance/rotation drill
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (93, 3, 'primary'),   -- core
    (93, 2, 'primary');   -- obliques

-- BW7006 Plank Hold (id=94) - Core stability
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (94, 1, 'primary'),   -- abs
    (94, 3, 'secondary'); -- core

-- BW7007 Wrist Mobility (id=96) - Joint mobility
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (96, 14, 'secondary'); -- grip (minimal involvement)

-- KB1005 Dead Clean (id=7) - Ballistic clean from dead stop
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (7, 4, 'primary'),    -- glutes
    (7, 5, 'primary'),    -- hamstrings
    (7, 9, 'secondary');  -- shoulders

-- KB1006 American Swings (id=29) - Full overhead swing
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (29, 4, 'primary'),   -- glutes
    (29, 5, 'primary'),   -- hamstrings
    (29, 9, 'primary');   -- shoulders (overhead component)

-- KB1009 Dual Split Step Deadlift (id=32) - Double KB deadlift variation
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (32, 4, 'primary'),   -- glutes
    (32, 5, 'primary'),   -- hamstrings
    (32, 6, 'secondary'); -- quads

-- KB1010 Hike to Swing (id=33) - Ballistic initiation drill
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (33, 4, 'primary'),   -- glutes
    (33, 5, 'primary'),   -- hamstrings
    (33, 3, 'secondary'); -- core

-- KB1011 Hike to Clean March (id=34) - Ballistic + march
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (34, 4, 'primary'),   -- glutes
    (34, 5, 'primary'),   -- hamstrings
    (34, 3, 'secondary'), -- core
    (34, 6, 'secondary'); -- quads

-- KB1013 Split Stance Deadlift (id=36) - Unilateral hinge
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (36, 4, 'primary'),   -- glutes
    (36, 5, 'primary'),   -- hamstrings
    (36, 6, 'secondary'); -- quads

-- KB1016 RDL Squat (id=39) - Hybrid RDL/squat
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (39, 4, 'primary'),   -- glutes
    (39, 5, 'primary'),   -- hamstrings
    (39, 6, 'secondary'); -- quads

-- KB1017 Racked B Stance (id=40) - Stability drill
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (40, 4, 'primary'),   -- glutes
    (40, 6, 'secondary'), -- quads
    (40, 3, 'secondary'); -- core

-- KB7006 KB Halo (id=95) - Shoulder mobility drill
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis) VALUES
    (95, 9, 'primary'),   -- shoulders
    (95, 3, 'secondary'); -- core

COMMIT;

-- Verification
SELECT 'Inserted ' || COUNT(*) || ' exercise_muscle mappings' FROM exercise_muscles;

-- Check for unmapped exercises (should be empty)
SELECT 'Unmapped exercises: ' || COUNT(*) FROM exercises e
LEFT JOIN exercise_muscles em ON e.id = em.exercise_id
WHERE em.id IS NULL;
