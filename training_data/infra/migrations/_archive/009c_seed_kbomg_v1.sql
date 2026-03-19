-- Migration 009c: KBOMG Vol 1 (Joe Daniels) - exercises + program
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- =============================================================================
-- 1. NEW EXERCISES (13)
-- =============================================================================

-- Squat pattern (KB2014+)
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Somersault Squat',     'ballistic', 'kettlebell', 'single', 'KB2014', 'Ultra-deep squat rolling through bottom position'),
('Cossack Squat',        'grind',     'kettlebell', 'single', 'KB2015', 'Wide stance lateral squat, straightening opposite leg'),
('KB Hack Squat',        'grind',     'kettlebell', 'double', 'KB2016', 'Squat holding bells behind legs by glutes'),
('KB Lunge',             'grind',     'kettlebell', 'single', 'KB2017', 'Standard lunge with KB (goblet or racked)'),
('Goblet Pulse Lunge',   'grind',     'kettlebell', 'single', 'KB2018', 'Half-rep lunge with pulse at bottom');

-- Press pattern (KB3010+)
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('KB Tate Press',        'accessory', 'kettlebell', 'single', 'KB3010', 'Lying press with elbows out, tricep-focused'),
('Cross Press',          'grind',     'kettlebell', 'single', 'KB3011', 'Standing cross-body press variation'),
('Rollover Press',       'accessory', 'kettlebell', 'single', 'KB3012', 'Tricep rollover press from lying position');

-- Pull pattern (KB4003+)
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Renegade Row',         'accessory', 'kettlebell', 'double', 'KB4003', 'Row from push-up position, anti-rotation demand'),
('Double Bent Over Row', 'accessory', 'kettlebell', 'double', 'KB4004', 'Both bells rowed simultaneously from bent-over position'),
('KB Upright Row',       'accessory', 'kettlebell', 'single', 'KB4005', 'Vertical row pulling KB up the body');

-- Accessory pattern (KB7001+)
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('KB Shrug',             'accessory', 'kettlebell', 'single', 'KB7001', 'Shoulder shrug with KB for trap development'),
('KB Bicep Curl',        'accessory', 'kettlebell', 'single', 'KB7002', 'Curl with KB, grip strength component'),
('Hammer Curl',          'accessory', 'kettlebell', 'single', 'KB7003', 'Neutral grip curl, brachioradialis focus'),
('Rear Delt Fly',        'accessory', 'kettlebell', 'single', 'KB7004', 'Bent over lateral raise for rear deltoid');

-- =============================================================================
-- 2. ALIASES for double-variant exercises
-- =============================================================================

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Double KB Overhead Press'
) WHERE canonical_name = 'Strict Press';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'DBL KB Snatch'
) WHERE canonical_name = 'Snatch';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'DBL KB Clean'
) WHERE canonical_name = 'Clean';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Double KB Floor Press'
) WHERE canonical_name = 'Dual Floor Press';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Heavy Two Handed Swings'
) WHERE canonical_name = 'Swing';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Staggered Stance KB Swing'
) WHERE canonical_name = 'Swing';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Park Swings'
) WHERE canonical_name = 'Swing';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Dead Stop Swings'
) WHERE canonical_name = 'Swing';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'DBL Rack Squat'
) WHERE canonical_name = 'Front Squat';

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'), '$[#]', 'Double KB Hack Squat'
) WHERE canonical_name = 'KB Hack Squat';

-- Add new exercises to dictionary
INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
SELECT name, '[]',
    CASE
        WHEN code LIKE 'KB2%' THEN 'squat'
        WHEN code LIKE 'KB3%' THEN 'press_vertical'
        WHEN code LIKE 'KB4%' THEN 'pull'
        WHEN code LIKE 'KB7%' THEN 'complex_mixed'
        ELSE 'unknown'
    END,
    '[]', equipment || '_' || weight_type, description, 1
FROM exercises WHERE code >= 'KB2014' AND code <= 'KB7004';

-- =============================================================================
-- 3. WEEK TEMPLATE: KBOMG Vol 1
-- =============================================================================

INSERT INTO week_templates (id, name, description) VALUES
(3, 'KBOMG Vol 1', '8-week KB hypertrophy by Joe Daniels. 4d/wk: Torso/OH, Hip/LC, Legs/Press, Back/Accessories.');

-- =============================================================================
-- 4. DAY TEMPLATES (4 work days)
-- =============================================================================

INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(13, 3, 1, 'work', 4, 'Torso / Overhead Press - Snatch+TGU complex, Somersault Squats'),
(14, 3, 2, 'work', 3, 'Hip / Long Cycle - Double KB Swings, LC EMOM, Leg finishers'),
(15, 3, 3, 'work', 2, 'Legs / Press - Rack Squats, Heavy Swings, Outer Limits Press'),
(16, 3, 4, 'work', 4, 'Back / Accessories - Row Ladders, Curls, Pullovers');

-- =============================================================================
-- 5. DAY 13 (Day A - Torso/OH): Block A + Accessory + Block B
-- =============================================================================

INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(28, 13, 1, 120, 'Snatch+TGU complex + squats + swings'),
(29, 13, 2, 90,  'Pull support'),
(30, 13, 3, 120, 'Press finishers');

-- Block A: Snatch+TGU (20 min clock), Somersault Squats, Swings
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(28, (SELECT id FROM exercises WHERE code='KB1004'), 10, 5, 16, 0, 1),   -- Snatch (5 e/s in complex)
(28, (SELECT id FROM exercises WHERE code='KB2014'), 2, 20, 16, 0, 2),   -- Somersault Squat 2x20
(28, (SELECT id FROM exercises WHERE code='KB1001'), 1, 50, 16, 0, 3);   -- Unbroken 50 Swings

-- Accessory: Renegade Row (pull balance)
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(29, (SELECT id FROM exercises WHERE code='KB4003'), 3, 6, 1);  -- Renegade Row

-- Block B: Press finishers
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(30, 'A', 'Shoulders', (SELECT id FROM exercises WHERE code='KB3001'), 16, 16, 1),  -- Strict Press
(30, 'B', 'Shoulders', (SELECT id FROM exercises WHERE code='KB3010'), 16, 15, 2);  -- Tate Press

-- =============================================================================
-- 6. DAY 14 (Day B - Hip/LC): Block A + Accessory + Block B
-- =============================================================================

INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(31, 14, 1, 120, 'Long Cycle EMOM + Swing+Squat rounds'),
(32, 14, 2, 90,  'Core support'),
(33, 14, 3, 120, 'Leg finishers');

-- Block A: Long Cycle EMOM + Swing+Goblet Squat
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(31, (SELECT id FROM exercises WHERE code='KB3003'), 25, 4, 16, 0, 1),  -- Clean & Push Press (Long Cycle stand-in) EMOM 25 min
(31, (SELECT id FROM exercises WHERE code='KB1001'), 5, 20, 16, 0, 2),  -- 20 Swings per round
(31, (SELECT id FROM exercises WHERE code='KB2002'), 5, 5,  20, 0, 3);  -- 5 Goblet Squats per round

-- Accessory: Renegade Row
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(32, (SELECT id FROM exercises WHERE code='KB4003'), 3, 8, 1);  -- Renegade Row

-- Block B: Leg finishers
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(33, 'A', 'Legs', (SELECT id FROM exercises WHERE code='KB2014'), 16, 10, 1),  -- Somersault Squat
(33, 'B', 'Legs', (SELECT id FROM exercises WHERE code='KB2015'), 16, 16, 2);  -- Cossack Squat (8 e/s)

-- =============================================================================
-- 7. DAY 15 (Day C - Legs/Press): Block A + Accessory + Block B
-- =============================================================================

INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(34, 15, 1, 120, 'Rack Squat + Heavy Swings + Press Protocol'),
(35, 15, 2, 90,  'Pull support'),
(36, 15, 3, 120, 'Conditioning finishers');

-- Block A: Rack Squat, Heavy Swings, Outer Limits Press
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(34, (SELECT id FROM exercises WHERE code='KB2001'), 4, 6,  20, 1, 1),  -- DBL Rack Squat 4x6-8
(34, (SELECT id FROM exercises WHERE code='KB1001'), 5, 15, 24, 0, 2),  -- Heavy 2 Handed Swings 5x15
(34, (SELECT id FROM exercises WHERE code='KB3005'), 30, 1, 20, 0, 3),  -- Clean & Press (Outer Limits: 1 every 30s x 30 min)
(34, (SELECT id FROM exercises WHERE code='KB1001'), 1, 50, 16, 0, 4);  -- Alternating Swings x50

-- Accessory: Bent Over Row
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(35, (SELECT id FROM exercises WHERE code='KB4004'), 5, 8, 20, 1, 1);  -- DBL Bent Over Rows 5x8

-- Block B: Conditioning
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(36, 'A', 'Conditioning', (SELECT id FROM exercises WHERE code='KB1001'), 16, 50, 1),  -- Swings
(36, 'B', 'Shoulders',    (SELECT id FROM exercises WHERE code='KB6001'), 20, NULL, 2);  -- Bottom-up Hold

-- =============================================================================
-- 8. DAY 16 (Day D - Back/Accessories): Block A + Accessory + Block B
-- =============================================================================

INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(37, 16, 1, 120, 'Row Ladders + Bent Over Rows'),
(38, 16, 2, 90,  'Arm support'),
(39, 16, 3, 120, 'Arm finishers');

-- Block A: Row Ladders + Bent Over Rows
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(37, (SELECT id FROM exercises WHERE code='KB4001'), 3, 6, 24, 0, 1),  -- One Arm Row Ladder 3/2/1 (per set = 6/side)
(37, (SELECT id FROM exercises WHERE code='KB4004'), 5, 8, 20, 1, 2);  -- DBL Bent Over Rows 5x8

-- Accessory: Pull-ups
INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(38, (SELECT id FROM exercises WHERE code='BR4001'), 5, 5, 1);  -- Pull-ups 5x5

-- Block B: Arm finishers
INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, total_reps, sequence_order) VALUES
(39, 'A', 'Shoulders', (SELECT id FROM exercises WHERE code='RG7001'), NULL, 15, 1),  -- Rear Delt Fly (using Ring Tricep as stand-in)
(39, 'B', 'Shoulders', (SELECT id FROM exercises WHERE code='KB7002'), 16, 25, 2),   -- KB Bicep Curls 3x25
(39, 'C', 'Shoulders', (SELECT id FROM exercises WHERE code='KB7003'), 16, 25, 3);   -- Hammer Curls 3x25

-- =============================================================================
-- 9. WEIGHT RECOMMENDATIONS
-- =============================================================================

INSERT OR IGNORE INTO weight_recommendations (exercise_id, training_type_id, recommended_weight_kg, weight_is_per_kettlebell, notes) VALUES
((SELECT id FROM exercises WHERE code='KB1004'), 4, 16, 0, 'Snatch for KBOMG practice'),
((SELECT id FROM exercises WHERE code='KB2001'), 2, 20, 1, 'Rack squat strength'),
((SELECT id FROM exercises WHERE code='KB1001'), 3, 16, 0, 'Swing endurance'),
((SELECT id FROM exercises WHERE code='KB1001'), 2, 24, 0, 'Heavy swing strength'),
((SELECT id FROM exercises WHERE code='KB3005'), 4, 20, 0, 'Clean & Press protocol'),
((SELECT id FROM exercises WHERE code='KB3003'), 3, 16, 0, 'Long Cycle EMOM');

COMMIT;
