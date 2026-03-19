-- Migration 009e: Rutina 88kg/178cm + KBOMG Vol 2 Sample
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- =============================================================================
-- PART 1: 88kg Optimized (2-day split)
-- =============================================================================

INSERT INTO week_templates (id, name, description) VALUES
(6, '88kg Optimized', 'Personalized 2-day split for 88kg/178cm male. Front Squat + Press focus.');

INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(20, 6, 1, 'work', 2, 'Sesion 1: Piernas/Cadena Posterior + Core + Balisticos'),
(21, 6, 2, 'work', 2, 'Sesion 2: Empuje Vertical/Traccion + Core + Balisticos'),
(22, 6, 3, 'rest', NULL, 'Descanso activo');

-- Sesión 1
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(46, 20, 1, 180, 'Front Squat 5x5 + Deadlift 4x4 + Snatch'),
(47, 20, 2, 90,  'Pull support'),
(48, 20, 3, 120, 'Core + Carry');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(46, (SELECT id FROM exercises WHERE code='KB2001'), 5, 5,  20, 1, 1),  -- Front Squat 5x5 @80-85%
(46, (SELECT id FROM exercises WHERE code='KB1012'), 4, 4,  32, 0, 2),  -- KB Deadlift 4x4 @32-40kg
(46, (SELECT id FROM exercises WHERE code='KB1004'), 4, 4,  20, 0, 3),  -- Snatch 4x4/side
(46, (SELECT id FROM exercises WHERE code='KB6001'), 3, 5,  16, 0, 4);  -- Windmill 3x5/side

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(47, (SELECT id FROM exercises WHERE code='BR4001'), 4, 5, 1);  -- Pull-ups 4x5

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, duration_seconds, sequence_order) VALUES
(48, 'A', 'Core',         (SELECT id FROM exercises WHERE code='BW6002'), NULL, NULL, 40, 1),  -- Plank 2x40s
(48, 'B', 'Core',         (SELECT id FROM exercises WHERE code='BR6001'), NULL, 8, NULL, 2),  -- Hanging Leg Raise 3x8 (using code placeholder)
(48, 'C', 'Conditioning', (SELECT id FROM exercises WHERE code='KB5001'), 24, NULL, 60, 3);  -- Farmer's Carry 3x60s

-- Sesión 2
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(49, 21, 1, 180, 'Strict Press 5x5 + Pull-up 4x5 + Clean + Windmill'),
(50, 21, 2, 90,  'Row support'),
(51, 21, 3, 120, 'Core + Carry');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(49, (SELECT id FROM exercises WHERE code='KB3001'), 5, 5,  20, 0, 1),  -- Strict Press 5x5 @75-80%
(49, (SELECT id FROM exercises WHERE code='BR4001'), 4, 5,  NULL, 0, 2), -- Pull-ups 4x5
(49, (SELECT id FROM exercises WHERE code='KB1003'), 4, 4,  20, 0, 3),  -- Clean 4x4/side
(49, (SELECT id FROM exercises WHERE code='KB6001'), 3, 5,  16, 0, 4);  -- Windmill 3x5/side

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(50, (SELECT id FROM exercises WHERE code='RG4001'), 5, 10, 1);  -- Ring Rows 5x10

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, duration_seconds, sequence_order) VALUES
(51, 'A', 'Core',         (SELECT id FROM exercises WHERE code='KB6001'), NULL, 40, 1),  -- Side Plank 2x40s
(51, 'B', 'Core',         (SELECT id FROM exercises WHERE code='BR6001'), NULL, NULL, 2), -- Hanging Leg Raise
(51, 'C', 'Conditioning', (SELECT id FROM exercises WHERE code='KB5001'), 24, 60, 3);   -- Farmer's Carry

-- =============================================================================
-- PART 2: KBOMG Vol 2 Sample Week (4 days)
-- =============================================================================

INSERT INTO week_templates (id, name, description) VALUES
(4, 'KBOMG Vol 2', 'Joe Daniels Vol 2 sample week. 4d/wk. Muscle density + recomp + strength.');

INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(23, 4, 1, 'work', 2, 'Workout A: Everest Complex + Snatch/TGU + Inverse Ladder'),
(24, 4, 2, 'work', 3, 'Workout B: Outside Legs Swings + DBL Long Cycle + Leg Lava'),
(25, 4, 3, 'work', 2, 'Workout C: Rack Squats + Tylers W + Press Dropset + Extinguisher'),
(26, 4, 4, 'work', 4, 'Workout D: Row Ladders + Pullovers/Half Snatch + OH Hold');

-- Day 23 (Workout A)
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(52, 23, 1, 120, 'Everest Complex (DL→Clean→Squat→Jerk→OH Squat) + Snatch+TGU'),
(53, 23, 2, 90,  'Pull support'),
(54, 23, 3, 120, 'Press finishers');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(52, (SELECT id FROM exercises WHERE code='KB1012'), 3, 4, 16, 0, 1),  -- DL (Everest component)
(52, (SELECT id FROM exercises WHERE code='KB1003'), 3, 4, 16, 0, 2),  -- Clean (Everest)
(52, (SELECT id FROM exercises WHERE code='KB2002'), 3, 4, 16, 0, 3),  -- Squat (Everest)
(52, (SELECT id FROM exercises WHERE code='KB3002'), 3, 4, 16, 0, 4),  -- Jerk/Push Press (Everest)
(52, (SELECT id FROM exercises WHERE code='KB1004'), 3, 5, 16, 0, 5);  -- Snatch + TGU complex

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(53, (SELECT id FROM exercises WHERE code='KB4003'), 3, 6, 1);  -- Renegade Row

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(54, 'A', 'Shoulders', (SELECT id FROM exercises WHERE code='KB3001'), 20, 10, 1),  -- Strict Press
(54, 'B', 'Practice',  (SELECT id FROM exercises WHERE code='KB3007'), 20, 12, 2);  -- Dual Floor Press

-- Day 24 (Workout B)
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(55, 24, 1, 120, 'Outside Legs Swings + DBL Long Cycle EMOM'),
(56, 24, 2, 90,  'Pull support'),
(57, 24, 3, 120, 'Leg finishers (Leg Lava)');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(55, (SELECT id FROM exercises WHERE code='KB1001'), 4, 15, 20, 0, 1),  -- Outside Legs Swings
(55, (SELECT id FROM exercises WHERE code='KB3003'), 20, 4, 16, 0, 2);  -- DBL Long Cycle EMOM 20 min

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(56, (SELECT id FROM exercises WHERE code='RG4001'), 3, 10, 1);  -- Ring Rows

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(57, 'A', 'Legs', (SELECT id FROM exercises WHERE code='KB2014'), 16, 20, 1),  -- Somersault Squat (Leg Lava)
(57, 'B', 'Legs', (SELECT id FROM exercises WHERE code='KB1016'), 16, 8, 2);   -- RDL Squat (Lightning)

-- Day 25 (Workout C)
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(58, 25, 1, 120, 'Rack Squats + Press Dropset'),
(59, 25, 2, 90,  'Pull support'),
(60, 25, 3, 120, 'Extinguisher finisher');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(58, (SELECT id FROM exercises WHERE code='KB2001'), 4, 6, 20, 1, 1),  -- Rack Squat 4x6-8
(58, (SELECT id FROM exercises WHERE code='KB3002'), 6, 2, 24, 0, 2),  -- Push Press (dropset heavy)
(58, (SELECT id FROM exercises WHERE code='KB3001'), 6, 8, 16, 0, 3);  -- Strict Press (dropset light)

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(59, (SELECT id FROM exercises WHERE code='KB4001'), 3, 8, 1);  -- One Arm Row

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(60, 'A', 'Conditioning', (SELECT id FROM exercises WHERE code='KB1001'), 16, 25, 1),  -- Deadstop Swing 5→1
(60, 'B', 'Legs',        (SELECT id FROM exercises WHERE code='KB2014'), 16, 25, 2);   -- Somersault Squat 5x5

-- Day 26 (Workout D)
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(61, 26, 1, 120, 'Row Ladders + Half Snatch EMOM'),
(62, 26, 2, 90,  'Pull support'),
(63, 26, 3, 120, 'OH Hold finisher');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(61, (SELECT id FROM exercises WHERE code='KB4001'), 2, 12, 24, 0, 1),  -- Row Ladder 4/3/2/1 per side
(61, (SELECT id FROM exercises WHERE code='KB1002'), 10, 3, 16, 0, 2);  -- Half Snatch EMOM 10 min

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(62, (SELECT id FROM exercises WHERE code='BR4001'), 3, 5, 1);  -- Pull-ups

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, duration_seconds, sequence_order) VALUES
(63, 'A', 'Shoulders', (SELECT id FROM exercises WHERE code='KB5002'), 16, 600, 1);  -- OH Hold 10 min clock

COMMIT;
