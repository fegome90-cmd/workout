-- Migration 009d: Rutina 2D-1R - exercises + program
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- New exercises
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('KB Hip Thruster',        'grind',     'kettlebell', 'single', 'KB1018', 'Hip extension with KB on hips, shoulders on bench'),
('Bulgarian Split Squat',  'grind',     'kettlebell', 'single', 'KB2019', 'Rear foot elevated split squat'),
('KB Thruster',            'ballistic', 'kettlebell', 'single', 'KB3013', 'Front squat flowing into press using leg drive'),
('Adductor Windmill',      'grind',     'kettlebell', 'single', 'KB6002', 'Windmill emphasizing adductor engagement'),
('Ring Pull-Up',           'accessory', 'rings',      'bodyweight', 'RG4002', 'Pull-up on rings (not bar)'),
('Ring Face-Pull',         'accessory', 'rings',      'bodyweight', 'RG4003', 'Pull rings toward face with external rotation'),
('Hip Flexor Step-Up',     'conditioning', 'bodyweight', 'bodyweight', 'BW6002', 'Step up driving knee high, hip flexor activation');

-- Aliases
UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'KB Romanian Deadlifts'
) WHERE canonical_name = 'Kettlebell Deadlift';

-- Add new to dictionary
INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
SELECT name, '[]',
    CASE
        WHEN code LIKE 'KB1%' THEN 'hinge'
        WHEN code LIKE 'KB2%' THEN 'squat'
        WHEN code LIKE 'KB3%' THEN 'press_vertical'
        WHEN code LIKE 'KB6%' THEN 'rotation'
        WHEN code LIKE 'RG4%' THEN 'pull'
        WHEN code LIKE 'BW6%' THEN 'core_stability'
        ELSE 'unknown'
    END,
    '[]', equipment || '_' || weight_type, description, 1
FROM exercises WHERE code IN ('KB1018','KB2019','KB3013','KB6002','RG4002','RG4003','BW6002');

-- Week template
INSERT INTO week_templates (id, name, description) VALUES
(5, '2D-1R Rotativo', '2 days on / 1 rest rotation with scoring system. AMRAP + EMOM + Escalera formats.');

-- Day templates (A and B, no fixed day of week)
INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(17, 5, 1, 'work', 4, 'Dia A: Pull/Hinge/Press focus - AMRAP + EMOM + Escalera'),
(18, 5, 2, 'work', 4, 'Dia B: Legs/Pull focus - AMRAP + EMOM + Escalera'),
(19, 5, 3, 'rest', NULL, 'Descanso - caminar, movilidad');

-- === DAY 17 (Dia A) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(40, 17, 1, 120, 'AMRAP 10: Deadlifts, Pull-ups, Step-ups, Plank, Windmills'),
(41, 17, 2, 90,  'Ring Row support'),
(42, 17, 3, 60,  'Escalera descendente: Thrusters + Windmills');

-- Block A
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(40, (SELECT id FROM exercises WHERE code='BR4001'), 5, 6, 1),  -- Ring Pull-Ups (6)
(40, (SELECT id FROM exercises WHERE code='KB1012'), 5, 12, 2), -- KB Deadlifts (12)
(40, (SELECT id FROM exercises WHERE code='BW6002'), 5, 10, 3), -- Hip Flexor Step-Ups (10/side)
(40, (SELECT id FROM exercises WHERE code='KB6002'), 5, 8, 4);  -- Adductor Windmills (8/side)

-- Accessory
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(41, (SELECT id FROM exercises WHERE code='RG4001'), 5, 8, 1);  -- Ring Rows

-- Block B: Escalera Thrusters + Windmills
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(42, 'A', 'Practice', (SELECT id FROM exercises WHERE code='KB3013'), 16, 28, 1),  -- Thrusters 10-8-6-4
(42, 'B', 'Shoulders', (SELECT id FROM exercises WHERE code='KB6002'), 12, 14, 2);  -- Windmills 5-4-3-2/side

-- === DAY 18 (Dia B) ===
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(43, 18, 1, 120, 'AMRAP 10: RDL, Ring Rows, Bulgarian, Hollow Hold, Face-Pulls'),
(44, 18, 2, 90,  'Ring Row + Plank combo'),
(45, 18, 3, 60,  'Escalera descendente: Snatch + Goblet');

-- Block A
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(43, (SELECT id FROM exercises WHERE code='KB1012'), 5, 12, 1),  -- KB RDL (12)
(43, (SELECT id FROM exercises WHERE code='RG4001'), 5, 8, 2),   -- Ring Rows (8)
(43, (SELECT id FROM exercises WHERE code='KB2019'), 5, 10, 3),  -- Bulgarian Split Squats (10/side)
(43, (SELECT id FROM exercises WHERE code='RG4003'), 5, 6, 4);   -- Ring Face-Pulls (6)

-- Accessory
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(44, (SELECT id FROM exercises WHERE code='RG4001'), 5, 8, 1),  -- Ring Rows
(44, (SELECT id FROM exercises WHERE code='KB6001'), 5, 15, 2); -- Bottom-up Hold (plank substitute)

-- Block B: Escalera Snatch + Goblet
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(45, 'A', 'Practice', (SELECT id FROM exercises WHERE code='KB1004'), 16, 4, 20, 1),  -- Snatch 8-6-4-2/side
(45, 'B', 'Legs',     (SELECT id FROM exercises WHERE code='KB2002'), 20, NULL, 24, 2); -- Goblet 6 after each level

COMMIT;
