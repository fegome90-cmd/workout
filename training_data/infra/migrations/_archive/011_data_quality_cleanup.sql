-- Migration 011: Data quality cleanup
-- Issue 1: Add missing exercises for orphaned dictionary entries
-- Issue 2: Add weight estimates for NULL weight kettlebell exercises
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- =============================================================================
-- ISSUE 1: Create exercises for real movements that only exist in dictionary
-- =============================================================================

-- Turkish Get-Up (used in KBOMG, Hartle Ch5)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'grind', 'kettlebell', 'single', 'KB1019', description
FROM exercise_dictionary WHERE canonical_name = 'Turkish Get-up'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Turkish Get-up');

-- Windmill (used in routines, Hartle Ch10)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'grind', 'kettlebell', 'single', 'KB6003', description
FROM exercise_dictionary WHERE canonical_name = 'Windmill'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Windmill');

-- Jerk (used in KBOMG, IKFF course)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'ballistic', 'kettlebell', 'single', 'KB3014', description
FROM exercise_dictionary WHERE canonical_name = 'Jerk'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Jerk');

-- Overhead Squat (used in KBOMG2, Hartle Ch6)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'grind', 'kettlebell', 'single', 'KB2020', description
FROM exercise_dictionary WHERE canonical_name = 'Overhead Squat'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Overhead Squat');

-- Bent Press (old-time strongman, IKFF reference)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'grind', 'kettlebell', 'single', 'KB3015', description
FROM exercise_dictionary WHERE canonical_name = 'Bent Press'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Bent Press');

-- Ab Rollout (core work, used in routines)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'accessory', 'bodyweight', 'bodyweight', 'BW6003', description
FROM exercise_dictionary WHERE canonical_name = 'Ab Rollout'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Ab Rollout');

-- Tiptoe Squat (mobility variant)
INSERT INTO exercises (name, category, equipment, weight_type, code, description)
SELECT canonical_name, 'conditioning', 'kettlebell', 'single', 'KB2021', description
FROM exercise_dictionary WHERE canonical_name = 'Tiptoe Squat'
AND NOT EXISTS (SELECT 1 FROM exercises WHERE name = 'Tiptoe Squat');

-- Add exercise_muscles for new exercises
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code IN ('KB1019') AND mg.name IN ('core', 'shoulders', 'glutes')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB1019' AND mg.name IN ('hamstrings', 'obliques')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB6003' AND mg.name IN ('obliques', 'hamstrings')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB6003' AND mg.name IN ('shoulders', 'core')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB3014' AND mg.name IN ('shoulders', 'triceps', 'quads')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB2020' AND mg.name IN ('quads', 'shoulders', 'core')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB3015' AND mg.name IN ('shoulders', 'obliques')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB3015' AND mg.name IN ('core', 'hamstrings')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW6003' AND mg.name = 'abs'
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW6003' AND mg.name IN ('shoulders', 'core')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB2021' AND mg.name = 'quads'
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

-- =============================================================================
-- ISSUE 2: Add weight estimates for kettlebell exercises with NULL weight
-- =============================================================================
-- Rule: Use program-appropriate weights. Bodyweight/rings stay NULL.

-- KB Deadlift in 2D-1R context (day_block 40, 43) → 24kg moderate
UPDATE block_exercise_templates SET suggested_weight_kg = 24, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB1012')
AND suggested_weight_kg IS NULL;

-- KB Deadlift in 88kg context (day_block 46) already has 32kg

-- Crossbody Racked Split Squat (day_block 14) → 16kg
UPDATE block_exercise_templates SET suggested_weight_kg = 16, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB2004')
AND suggested_weight_kg IS NULL;

-- Bulgarian Split Squat (day_block 43) → 16kg
UPDATE block_exercise_templates SET suggested_weight_kg = 16, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB2019')
AND suggested_weight_kg IS NULL;

-- Reverse Grip Row (day_block 20, 59) → 20kg
UPDATE block_exercise_templates SET suggested_weight_kg = 20, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB4001')
AND suggested_weight_kg IS NULL;

-- Split Stance Row (day_block 23) → 16kg
UPDATE block_exercise_templates SET suggested_weight_kg = 16, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB4002')
AND suggested_weight_kg IS NULL;

-- Renegade Row (day_block 29, 32, 53) → 16kg
UPDATE block_exercise_templates SET suggested_weight_kg = 16, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB4003')
AND suggested_weight_kg IS NULL;

-- Bottom-up Hold (day_block 44) → 16kg
UPDATE block_exercise_templates SET suggested_weight_kg = 16, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB6001')
AND suggested_weight_kg IS NULL;

-- Adductor Windmill (day_block 40) → 12kg
UPDATE block_exercise_templates SET suggested_weight_kg = 12, weight_is_per_kettlebell = 0
WHERE exercise_id = (SELECT id FROM exercises WHERE code = 'KB6002')
AND suggested_weight_kg IS NULL;

-- Hip Flexor Step-Up (day_block 40) → NULL (bodyweight, correct as-is)
-- Pull-up (day_block 11, 38, 47, 49, 62) → NULL (bodyweight, correct as-is)
-- Ring Dip (day_block 2) → NULL (bodyweight, correct as-is)
-- Ring Push-up (day_block 26) → NULL (bodyweight, correct as-is)
-- Ring Row (day_block 8, 41, 44, 50, 56) → NULL (bodyweight, correct as-is)
-- Ring Face-Pull (day_block 43) → NULL (bodyweight, correct as-is)
-- Ring Tricep Extension (day_block 5) → NULL (bodyweight, correct as-is)
-- Depth Pushups (day_block 17) → NULL (bodyweight, correct as-is)

-- =============================================================================
-- VERIFICATION
-- =============================================================================

SELECT 'New exercises: ' || COUNT(*) FROM exercises WHERE code IN ('KB1019','KB6003','KB3014','KB2020','KB3015','BW6003','KB2021');
SELECT 'Remaining NULL weights (KB only): ' || COUNT(*) FROM block_exercise_templates bet JOIN exercises e ON bet.exercise_id=e.id WHERE bet.suggested_weight_kg IS NULL AND e.equipment = 'kettlebell';
SELECT 'Remaining NULL weights (bodyweight/rings): ' || COUNT(*) FROM block_exercise_templates bet JOIN exercises e ON bet.exercise_id=e.id WHERE bet.suggested_weight_kg IS NULL AND e.equipment IN ('bodyweight','rings','bar');
SELECT 'Remaining orphaned dictionary: ' || COUNT(*) FROM exercise_dictionary ed LEFT JOIN exercises e ON ed.canonical_name=e.name WHERE e.id IS NULL;

COMMIT;
