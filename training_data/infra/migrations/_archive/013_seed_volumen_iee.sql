-- Migration 013: Rutina Volumen IEE (Control de Volumen con EMOM/Ladders/Gym-style)
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- 1. Side Plank exercise (only new one needed)
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Side Plank', 'conditioning', 'bodyweight', 'bodyweight', 'BW7008', 'Side-facing plank for anti-lateral flexion');

INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, movement_pattern, equipment_type, description, is_verified)
VALUES ('Side Plank', '[]', 'core_stability', 'bodyweight_bodyweight', 'Side plank for obliques and lateral stability', 1);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW7008' AND mg.name = 'obliques';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW7008' AND mg.name = 'core';

-- 2. Week template
INSERT INTO week_templates (id, name, description) VALUES
(7, 'Volumen IEE', 'Control de volumen con formatos EMOM, escaleras y gym-style. 2 sesiones con descanso entre ellas.');

-- 3. Day templates
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(27, 7, 1, 'work', 2, 'Sesion 1: Fuerza - Squat/Deadlift/Snatch EMOM/Windmill/Core'),
(28, 7, 2, 'rest', NULL, 'Descanso activo'),
(29, 7, 3, 'work', 4, 'Sesion 2: Empuje/Traccion - Press/Pull/Clean EMOM/Thruster+Row/Core');

-- 4. Sesion 1 (Day 27) - Fuerza
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(64, 27, 1, 180, 'Fuerza Principal + Secundaria: Squat 5x5 + Deadlift 4x4'),
(65, 27, 2, 60,  'Accesorio: Windmill + Plank escalera descendente 5-2'),
(66, 27, 3, 60,  'Core gym-style: HLR + Ab Wheel');

-- Block A: Squat + Deadlift
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(64, (SELECT id FROM exercises WHERE code='KB2001'), 5, 5, 20, 1, 1),  -- Front Squat 5x5
(64, (SELECT id FROM exercises WHERE code='KB1012'), 4, 4, 32, 0, 2),  -- KB Deadlift 4x4
(64, (SELECT id FROM exercises WHERE code='KB1004'), 15, 3, 20, 0, 3); -- Snatch EMOM 15': 3 reps/min

-- Accessory: Windmill + Plank escalera
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(65, (SELECT id FROM exercises WHERE code='KB6003'), 5, 5, 16, 0, 1),  -- Windmill (desc 5-4-3-2)
(65, (SELECT id FROM exercises WHERE code='BW7006'), 5, 5, NULL, 0, 2); -- Plank (same reps as rest between windmill sets)

-- Block B: Core finishers
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, total_reps, sequence_order) VALUES
(66, 'A', 'Core', (SELECT id FROM exercises WHERE code='BR6001'), 24, 1),  -- Hanging Leg Raise 3x8
(66, 'B', 'Core', (SELECT id FROM exercises WHERE code='BW6003'), 16, 2);  -- Ab Wheel 2x8

-- Warm-ups Sesion 1
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(27, (SELECT id FROM exercises WHERE code='BW7002'), 1, 300, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(27, (SELECT id FROM exercises WHERE code='KB7005'), 1, 10, 2);

-- 5. Sesion 2 (Day 29) - Empuje/Traccion
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(67, 29, 1, 180, 'Fuerza Principal + Secundaria: Press 5x5 + Pull-up 4x5'),
(68, 29, 2, 60,  'Accesorio: Thruster + Ring Row escalera ascendente 2-4-6-8'),
(69, 29, 3, 60,  'Core + Conditioning: Side Plank + Farmers Carry');

-- Block A: Press + Pull-up + Clean EMOM
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(67, (SELECT id FROM exercises WHERE code='KB3001'), 5, 5, 20, 0, 1),  -- Strict Press 5x5
(67, (SELECT id FROM exercises WHERE code='BR4001'), 4, 5, NULL, 0, 2), -- Pull-up 4x5
(67, (SELECT id FROM exercises WHERE code='KB1003'), 15, 3, 20, 0, 3);  -- Clean EMOM 15': 3 reps/min

-- Accessory: Thruster + Ring Row
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(68, (SELECT id FROM exercises WHERE code='KB3013'), 4, 8, 16, 0, 1),  -- Thruster (asc 2-4-6-8 = 20 total)
(68, (SELECT id FROM exercises WHERE code='RG4001'), 4, 8, NULL, 0, 2); -- Ring Row (asc 2-4-6-8 = 20 total)

-- Block B: Core + Conditioning
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, duration_seconds, sequence_order) VALUES
(69, 'A', 'Core',         (SELECT id FROM exercises WHERE code='BW7008'), 40, 1),  -- Side Plank 2x40s/side
(69, 'B', 'Conditioning', (SELECT id FROM exercises WHERE code='KB5001'), 30, 2);  -- Farmer's Carry 3x30s

-- Warm-ups Sesion 2
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(29, (SELECT id FROM exercises WHERE code='BW7001'), 1, 180, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(29, (SELECT id FROM exercises WHERE code='MX0001'), 2, 12, 2);

-- Verification
SELECT 'Volumen IEE: week=' || COUNT(*) FROM week_templates WHERE id=7;
SELECT 'Volumen IEE: days=' || COUNT(*) FROM day_templates WHERE week_template_id=7;
SELECT 'Volumen IEE: blocks=' || COUNT(*) FROM day_block_templates WHERE day_template_id IN (27,29);
SELECT 'Volumen IEE: block_ex=' || COUNT(*) FROM block_exercise_templates WHERE day_block_template_id IN (64,65,67,68);
SELECT 'Volumen IEE: finishers=' || COUNT(*) FROM finisher_templates WHERE day_block_template_id IN (66,69);
SELECT 'Volumen IEE: warmups=' || COUNT(*) FROM day_warmup_templates WHERE day_template_id IN (27,29);

COMMIT;
