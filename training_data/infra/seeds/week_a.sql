-- Seed data for Week A program (redditor's kettlebell routine)
-- Run after schema.sql

-- =============================================================================
-- TRAINING TYPES
-- =============================================================================

INSERT INTO training_types (id, name, description, rest_between_rounds_seconds) VALUES
(1, 'Practice', 'Focus on technique, lighter weights, controlled movement', 120),
(2, 'Strength', 'Heavier weights, lower reps, full recovery', 120),
(3, 'Work Capacity / Endurance', 'Higher volume, lighter weights, shorter rest', 90),
(4, 'Daily Work', 'Balanced mix of all qualities', 120);

-- =============================================================================
-- BLOCK TYPES
-- =============================================================================

INSERT INTO block_types (id, code, name, description, sequence_order) VALUES
(1, 'A', 'Block A', 'Main circuit - compound movements', 1),
(2, 'accessory', 'Accessory', 'Accessory exercise for hypertrophy/support', 2),
(3, 'B', 'Block B', 'Finishers - targeted work', 3);

-- =============================================================================
-- EXERCISES
-- =============================================================================

-- Block A exercises
INSERT INTO exercises (id, name, category, equipment, weight_type, description) VALUES
(1, 'Swing', 'ballistic', 'kettlebell', 'double', 'Two-kettlebell swing'),
(2, 'Half Snatch', 'ballistic', 'kettlebell', 'double', 'Two-kettlebell half snatch'),
(3, 'Strict Press', 'grind', 'kettlebell', 'double', 'Two-kettlebell strict press'),
(4, 'Clean', 'grind', 'kettlebell', 'double', 'Two-kettlebell clean'),
(5, 'Snatch', 'ballistic', 'kettlebell', 'single', 'Single-kettlebell snatch'),
(6, 'Front Squat', 'grind', 'kettlebell', 'double', 'Two-kettlebell front squat'),
(7, 'Dead Clean', 'grind', 'kettlebell', 'double', 'Clean from dead stop each rep'),
(8, 'Push Press', 'ballistic', 'kettlebell', 'single', 'Single-kettlebell push press');

-- Accessory exercises
INSERT INTO exercises (id, name, category, equipment, weight_type, description) VALUES
(10, 'Ring Dip', 'accessory', 'rings', 'bodyweight', 'Ring dips for triceps and chest'),
(11, 'Ring Push-up', 'accessory', 'rings', 'bodyweight', 'Ring push-ups'),
(12, 'Ring Tricep Extension', 'accessory', 'rings', 'bodyweight', 'Ring tricep extensions'),
(13, 'Ring Row', 'accessory', 'rings', 'bodyweight', 'Ring rows for back'),
(14, 'Pull-up', 'accessory', 'bar', 'bodyweight', 'Pull-ups'),
(15, 'Chin-up', 'accessory', 'bar', 'bodyweight', 'Chin-ups');

-- Block B finisher exercises
INSERT INTO exercises (id, name, category, equipment, weight_type, description) VALUES
(20, 'Clean & Push Press', 'ballistic', 'kettlebell', 'single', 'Clean followed by push press'),
(21, 'Kneeling Press', 'grind', 'kettlebell', 'single', 'Single-arm press from kneeling'),
(22, 'Goblet Squat', 'grind', 'kettlebell', 'single', 'Single-kettlebell goblet squat'),
(23, 'Clean & Press', 'grind', 'kettlebell', 'single', 'Clean followed by strict press'),
(24, 'Front Rack Reverse Lunge', 'grind', 'kettlebell', 'single', 'Reverse lunge with KB in front rack'),
(25, 'Suitcase March', 'grind', 'kettlebell', 'single', 'Carry variation for grip/core'),
(26, 'Bottom-up Hold', 'grind', 'kettlebell', 'single', 'Isometric hold with KB upside down'),
(27, 'Front Rack March', 'grind', 'kettlebell', 'single', 'March with KB in front rack'),
(28, 'Kneeling Clean & Press', 'grind', 'kettlebell', 'single', 'Clean & press from kneeling position');

-- =============================================================================
-- WEEK TEMPLATE
-- =============================================================================

INSERT INTO week_templates (id, name, description) VALUES
(1, 'Week A', 'Practice, Strength, Work Capacity, Daily Work with rest days');

-- =============================================================================
-- DAY TEMPLATES (Week A - Days 1-7)
-- =============================================================================

-- Day 1: Practice
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(1, 1, 1, 'work', 1, 'Practice day - focus on technique with 2x16 or 2x20');

-- Day 2: Rest
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(2, 1, 2, 'rest', NULL, 'Caminar, movilidad suave, colgarse de la barra');

-- Day 3: Strength
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(3, 1, 3, 'work', 2, 'Strength day - 2x20 if solid, otherwise lighter');

-- Day 4: Rest
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(4, 1, 4, 'rest', NULL, 'Recuperación real');

-- Day 5: Work Capacity / Endurance
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(5, 1, 5, 'work', 3, 'Endurance day - lighter pair, maintain technique');

-- Day 6: Rest
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(6, 1, 6, 'rest', NULL, 'Caminar y movilidad');

-- Day 7: Daily Work
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(7, 1, 7, 'work', 4, 'Daily work - balanced mix of all qualities');

-- =============================================================================
-- DAY 1: PRACTICE - Block Templates
-- =============================================================================

-- Block A for Day 1
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(1, 1, 1, 120, '5 rounds x 4 exercises = 100 reps total');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(1, 1, 5, 5, 16, 1, 1),  -- Swings
(1, 2, 5, 5, 16, 1, 2),  -- Half Snatches
(1, 3, 5, 5, 16, 1, 3),  -- Strict Press
(1, 4, 5, 5, 16, 1, 4);  -- Cleans

-- Accessory for Day 1
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(2, 1, 2, 90, 'Ring Dips or Ring Push-ups: 5 sets x 8 = 40 reps');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(2, 10, 5, 8, 1);  -- Ring Dips

-- Block B for Day 1 (Finishers)
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(3, 1, 3, 120, 'Practice, Shoulders, Legs finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(3, 'A', 'Practice', 20, 24, 6, 12, 1),  -- Clean & Push Press
(3, 'B', 'Shoulders', 21, 24, 8, 16, 2), -- Kneeling Press
(3, 'C', 'Legs', 22, 32, NULL, 20, 3);   -- Goblet Squat

-- =============================================================================
-- DAY 3: STRENGTH - Block Templates
-- =============================================================================

-- Block A for Day 3
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(4, 3, 1, 120, '5 rounds x 4 exercises = 100 reps total');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(4, 5, 5, 5, 20, 1, 1),  -- Snatches
(4, 3, 5, 5, 20, 1, 2),  -- Strict Press
(4, 4, 5, 5, 20, 1, 3),  -- Cleans
(4, 6, 5, 5, 20, 1, 4);  -- Front Squats

-- Accessory for Day 3
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(5, 3, 2, 90, 'Ring Tricep Extension: 5 sets x 10 = 50 reps');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(5, 12, 5, 10, 1);  -- Ring Tricep Extension

-- Block B for Day 3
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(6, 3, 3, 120, 'Strength, Practice, Grip/Core finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(6, 'A', 'Strength', 20, 32, NULL, 24, 1),  -- Clean & Push Press (2 cleans + 1 press x 4 = 24)
(6, 'B', 'Practice', 24, 28, 6, 12, 2),     -- Front Rack Reverse Lunge
(6, 'C', 'Grip/Core', 25, 32, NULL, NULL, 3); -- Suitcase March (40-50 steps/side)

-- =============================================================================
-- DAY 5: WORK CAPACITY / ENDURANCE - Block Templates
-- =============================================================================

-- Block A for Day 5
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(7, 5, 1, 105, '5 rounds x 4 exercises = 200 reps total (lighter weight)');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(7, 1, 5, 10, 14, 1, 1),  -- Swings
(7, 4, 5, 10, 14, 1, 2),  -- Cleans
(7, 8, 5, 10, 14, 1, 3),  -- Push Press
(7, 6, 5, 10, 14, 1, 4);  -- Front Squats

-- Accessory for Day 5
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(8, 5, 2, 90, 'Ring Rows: 5 sets x 10 = 50 reps');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(8, 13, 5, 10, 1);  -- Ring Rows

-- Block B for Day 5
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(9, 5, 3, 120, 'Practice, Shoulders, Legs finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, duration_seconds, sequence_order) VALUES
(9, 'A', 'Practice', 5, 24, 10, 20, NULL, 1),  -- Snatch
(9, 'B', 'Shoulders', 26, 24, NULL, NULL, 30, 2), -- Bottom-up Hold (3 sets x 10-20s/side)
(9, 'C', 'Legs', 27, 32, 20, 40, NULL, 3);     -- Front Rack March

-- =============================================================================
-- DAY 7: DAILY WORK - Block Templates
-- =============================================================================

-- Block A for Day 7
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(10, 7, 1, 120, '5 rounds x 4 exercises = 100 reps total');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(10, 7, 5, 5, 20, 1, 1),  -- Dead Cleans
(10, 3, 5, 5, 20, 1, 2),  -- Strict Press
(10, 6, 5, 5, 20, 1, 3),  -- Front Squats
(10, 1, 5, 5, 20, 1, 4);  -- Swings

-- Accessory for Day 7
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(11, 7, 2, 90, 'Pull-ups/Chin-ups/Ring Rows: 5 sets x 6 = 30 reps');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(11, 14, 5, 6, 1);  -- Pull-ups

-- Block B for Day 7 (4 finishers)
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(12, 7, 3, 120, 'Practice, Shoulders, Legs, Conditioning finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(12, 'A', 'Practice', 23, 28, 5, 10, 1),   -- Clean & Press
(12, 'B', 'Shoulders', 28, 24, NULL, 10, 2), -- Kneeling Clean & Press
(12, 'C', 'Legs', 22, 32, NULL, 20, 3),      -- Goblet Squat
(12, 'D', 'Conditioning', 1, 24, NULL, 50, 4); -- Swings for time

-- =============================================================================
-- WEIGHT RECOMMENDATIONS
-- =============================================================================

INSERT INTO weight_recommendations (exercise_id, training_type_id, recommended_weight_kg, weight_is_per_kettlebell, notes) VALUES
-- Practice weights
(1, 1, 16, 1, '2x16 for practice'),
(2, 1, 16, 1, '2x16 for half snatches'),
(3, 1, 16, 1, '2x16 for practice'),
(4, 1, 16, 1, '2x16 for practice'),
-- Strength weights
(5, 2, 20, 1, '2x20 if solid, otherwise lighter'),
(3, 2, 20, 1, '2x20 for strength'),
(4, 2, 20, 1, '2x20 for strength'),
(6, 2, 20, 1, '2x20 for strength'),
-- Endurance weights (lighter)
(1, 3, 14, 1, 'Lighter pair for endurance'),
(4, 3, 14, 1, 'Lighter pair for endurance'),
(8, 3, 14, 1, 'Lighter pair for endurance'),
(6, 3, 14, 1, 'Lighter pair for endurance');
