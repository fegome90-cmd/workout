-- Migration 009b: Strength Evolution program templates
-- Week template + Day templates + Block templates + Exercise templates + Finishers
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- Week template
INSERT INTO week_templates (id, name, description) VALUES
(2, 'Strength Evolution', '10-week progressive KB by I.A.H. Training. 5d/wk. Wk1-2 Learn, 3-6 Build, 7-10 Peak.');

-- Day templates
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(8,  2, 1, 'work', 2, 'Lower body: deadlifts, squats, lunges + posterior chain'),
(9,  2, 2, 'work', 4, 'Upper: swings, presses, rows + push-pull'),
(10, 2, 3, 'work', 2, 'Snatch focus: front rack, unilateral legs'),
(11, 2, 4, 'work', 2, 'Deadlift variations, split squats, strict press'),
(12, 2, 5, 'work', 3, 'American swings, chest, walking lunges + upper push');

-- === DAY 8 (Day 1 - Piernas) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(13, 8, 1, 180, 'Lower body compounds'),
(14, 8, 2, 90,  'Unilateral support'),
(15, 8, 3, 120, 'Practice + Legs finishers');

-- Block A Day 1
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(13, (SELECT id FROM exercises WHERE code='KB1012'), 4, 15, 32, 0, 1),  -- Kettlebell Deadlift
(13, (SELECT id FROM exercises WHERE code='KB1007'), 3, 12, 16, 0, 2),  -- Assisted Single Leg RDL
(13, (SELECT id FROM exercises WHERE code='KB2009'), 4, 10, 20, 0, 3),  -- Mix Dual Rack Squat
(13, (SELECT id FROM exercises WHERE code='KB1013'), 3, 12, 16, 0, 4),  -- Split Stance Deadlift
(13, (SELECT id FROM exercises WHERE code='KB1010'), 3, 8,  20, 0, 5);  -- Hike to Swings

-- Accessory Day 1
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(14, (SELECT id FROM exercises WHERE code='KB2004'), 3, 10, 1);  -- Crossbody Racked Split Squat

-- Block B Day 1
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(15, 'A', 'Practice', (SELECT id FROM exercises WHERE code='KB1004'), 20, 8, 16, 1),  -- Snatch
(15, 'B', 'Legs',     (SELECT id FROM exercises WHERE code='KB2002'), 24, NULL, 20, 2);  -- Goblet Squat

-- === DAY 9 (Day 2 - Upper) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(16, 9, 1, 150, 'Upper push-pull'),
(17, 9, 2, 90,  'Chest/shoulders'),
(18, 9, 3, 120, 'Practice + Shoulders');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(16, (SELECT id FROM exercises WHERE code='KB1001'), 4, 10, 20, 0, 1),  -- Swing
(16, (SELECT id FROM exercises WHERE code='KB3008'), 3, 12, 16, 0, 2),  -- Half Kneeling Press
(16, (SELECT id FROM exercises WHERE code='KB4001'), 4, 12, 16, 0, 3),  -- Reverse Grip Row
(16, (SELECT id FROM exercises WHERE code='KB4002'), 3, 8,  16, 0, 4);  -- Split Stance Row

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(17, (SELECT id FROM exercises WHERE code='BW6001'), 3, 12, 1);  -- Depth Pushups

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(18, 'A', 'Practice',  (SELECT id FROM exercises WHERE code='KB1003'), 20, 6, 12, 1),  -- Clean
(18, 'B', 'Shoulders', (SELECT id FROM exercises WHERE code='KB3001'), 16, 8, 16, 2);  -- Strict Press

-- === DAY 10 (Day 3 - Snatch) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(19, 10, 1, 180, 'Snatch + unilateral legs'),
(20, 10, 2, 90,  'Pull support'),
(21, 10, 3, 120, 'Strength + Practice');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(19, (SELECT id FROM exercises WHERE code='KB2001'), 4, 10, 20, 1, 1),  -- Front Squat
(19, (SELECT id FROM exercises WHERE code='KB2007'), 3, 10, 16, 0, 2),  -- Goblet B Stance
(19, (SELECT id FROM exercises WHERE code='KB2004'), 4, 10, 16, 0, 3),  -- Crossbody Racked Split Squat
(19, (SELECT id FROM exercises WHERE code='KB1009'), 3, 12, 16, 0, 4);  -- Dual Split Step Deadlift

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(20, (SELECT id FROM exercises WHERE code='KB4001'), 3, 12, 1);  -- Reverse Grip Row

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(21, 'A', 'Strength', (SELECT id FROM exercises WHERE code='KB3002'), 24, NULL, 12, 1),  -- Push Press
(21, 'B', 'Practice', (SELECT id FROM exercises WHERE code='KB3007'), 20, NULL, 10, 2);  -- Dual Floor Press

-- === DAY 11 (Day 4 - Deadlifts) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(22, 11, 1, 180, 'Deadlift variations + split squats'),
(23, 11, 2, 90,  'Row support'),
(24, 11, 3, 120, 'Strength + Practice + Legs');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(22, (SELECT id FROM exercises WHERE code='KB1009'), 4, 8,  20, 1, 1),  -- Dual Split Step Deadlift
(22, (SELECT id FROM exercises WHERE code='KB2004'), 4, 12, 16, 0, 2),  -- Crossbody Racked Split Squat
(22, (SELECT id FROM exercises WHERE code='KB2005'), 4, 8,  20, 1, 3),  -- Dual Reverse Lunge
(22, (SELECT id FROM exercises WHERE code='KB2008'), 4, 12, 16, 0, 4);  -- Kang Squat

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(23, (SELECT id FROM exercises WHERE code='KB4002'), 4, 8, 1);  -- Split Stance Row

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(24, 'A', 'Strength', (SELECT id FROM exercises WHERE code='KB3001'), 20, 5, 10, 1),  -- Strict Press
(24, 'B', 'Practice', (SELECT id FROM exercises WHERE code='KB3009'), 16, NULL, 8, 2),  -- Split Stance Press
(24, 'C', 'Legs',     (SELECT id FROM exercises WHERE code='KB2003'), 20, 6, 12, 3);  -- Front Rack Rev Lunge

-- === DAY 12 (Day 5 - Push) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(25, 12, 1, 150, 'American swings + upper push'),
(26, 12, 2, 90,  'Push support'),
(27, 12, 3, 120, 'Practice + Shoulders + Conditioning');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(25, (SELECT id FROM exercises WHERE code='KB1006'), 4, 10, 16, 0, 1),  -- American Swings
(25, (SELECT id FROM exercises WHERE code='KB3007'), 4, 8,  20, 1, 2),  -- Dual Floor Press
(25, (SELECT id FROM exercises WHERE code='KB1016'), 3, 10, 16, 0, 3),  -- RDL Squat
(25, (SELECT id FROM exercises WHERE code='KB2005'), 3, 10, 16, 1, 4);  -- Dual Reverse Lunge

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(26, (SELECT id FROM exercises WHERE code='RG3002'), 3, 10, 1);  -- Ring Push-up

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(27, 'A', 'Practice',     (SELECT id FROM exercises WHERE code='KB3005'), 20, 5, 10, 1),  -- Clean & Press
(27, 'B', 'Shoulders',    (SELECT id FROM exercises WHERE code='KB3004'), 20, 6, 12, 2),  -- Kneeling Press
(27, 'C', 'Conditioning', (SELECT id FROM exercises WHERE code='KB1001'), 16, NULL, 50, 3);  -- Swings

-- Weight recommendations
INSERT OR IGNORE INTO weight_recommendations (exercise_id, training_type_id, recommended_weight_kg, weight_is_per_kettlebell, notes) VALUES
((SELECT id FROM exercises WHERE code='KB1012'), 2, 32, 0, 'Deadlift for strength'),
((SELECT id FROM exercises WHERE code='KB1012'), 1, 24, 0, 'Deadlift for practice'),
((SELECT id FROM exercises WHERE code='KB2001'), 2, 20, 1, 'Front squat strength'),
((SELECT id FROM exercises WHERE code='KB1004'), 2, 20, 0, 'Snatch strength'),
((SELECT id FROM exercises WHERE code='KB3001'), 2, 20, 0, 'Strict press strength'),
((SELECT id FROM exercises WHERE code='KB1001'), 3, 16, 0, 'Swing endurance');

COMMIT;
