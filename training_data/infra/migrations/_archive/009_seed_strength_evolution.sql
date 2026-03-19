-- Migration 009: Seed Strength Evolution program data
-- Priority 1 of 5 (Strength Evolution by I.A.H. Training)
-- See docs/training_data/PLAN.md and PLAN_ID_SCHEMA.md

PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- =============================================================================
-- 1. NEW EXERCISES (28 for Strength Evolution)
-- =============================================================================

-- KB Hinge (KB1xxx) - continuing from KB1005
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('American Swings',             'ballistic', 'kettlebell', 'single', 'KB1006', 'Full extension swing finishing overhead'),
('Assisted Single Leg RDL',     'grind',     'kettlebell', 'single', 'KB1007', 'Single leg Romanian deadlift with wall/ring for balance'),
('Crossbody Deadlift',          'grind',     'kettlebell', 'single', 'KB1008', 'Deadlift with KB placed to the side, rotational hip hinge'),
('Dual Split Step Deadlift',    'grind',     'kettlebell', 'double', 'KB1009', 'Split stance deadlift with two kettlebells'),
('Hike to Swing',               'ballistic', 'kettlebell', 'single', 'KB1010', 'Deadlift from ground flowing into a swing'),
('Hike to Clean March',         'ballistic', 'kettlebell', 'single', 'KB1011', 'Deadlift to clean position then march in place'),
('Kettlebell Deadlift',         'grind',     'kettlebell', 'single', 'KB1012', 'Standard hip hinge deadlift with KB between legs'),
('Split Stance Deadlift',       'grind',     'kettlebell', 'single', 'KB1013', 'Deadlift with one foot slightly behind, unilateral loading'),
('Split Stance Pause RDL',      'grind',     'kettlebell', 'single', 'KB1014', 'RDL in split stance with pause at bottom'),
('RDL Lunge',                   'grind',     'kettlebell', 'single', 'KB1015', 'Combination RDL and reverse lunge'),
('RDL Squat',                   'grind',     'kettlebell', 'single', 'KB1016', 'Combination RDL and squat (Lightning Complex component)'),
('Racked B Stance',             'grind',     'kettlebell', 'single', 'KB1017', 'B stance with KB in rack position');

-- KB Squat (KB2xxx) - continuing from KB2003
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Crossbody Racked Split Squat', 'grind',    'kettlebell', 'single', 'KB2004', 'Split squat with KB racked opposite side'),
('Dual Reverse Lunge',           'grind',    'kettlebell', 'double', 'KB2005', 'Reverse lunge with two bells in rack'),
('Front Rack Reverse Lunge Iso', 'grind',    'kettlebell', 'single', 'KB2006', 'Reverse lunge with front rack KB and isometric hold'),
('Goblet B Stance',              'grind',    'kettlebell', 'single', 'KB2007', 'B stance squat holding KB goblet'),
('Kang Squat',                   'grind',    'kettlebell', 'single', 'KB2008', 'Good morning then squat - hinge+squat hybrid'),
('Mix Dual Rack Squat',          'grind',    'kettlebell', 'mixed',  'KB2009', 'Rack squat with mixed weights (heavier on working side)'),
('Narrow Stance Squat',          'grind',    'kettlebell', 'single', 'KB2010', 'Goblet squat with narrow stance'),
('Sumo Dual Deadlift',           'grind',    'kettlebell', 'double', 'KB2011', 'Wide stance sumo deadlift with two KBs'),
('Kettlebell Rotational Squat',  'grind',    'kettlebell', 'single', 'KB2012', 'Squat with rotational component'),
('Split Squat Strict Press',     'grind',    'kettlebell', 'single', 'KB2013', 'Strict press performed in split stance');

-- KB Press (KB3xxx) - continuing from KB3006
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Dual Floor Press',        'grind', 'kettlebell', 'double', 'KB3007', 'Floor press with two kettlebells'),
('Half Kneeling Press',     'grind', 'kettlebell', 'single', 'KB3008', 'Strict press from half-kneeling position'),
('Split Stance Press',      'grind', 'kettlebell', 'single', 'KB3009', 'Press performed in split stance');

-- KB Pull (KB4xxx) - starting from KB4001
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Kettlebell Reverse Grip Row', 'accessory', 'kettlebell', 'single', 'KB4001', 'Row with supinated grip, more bicep and lower lat'),
('Split Stance Row',            'accessory', 'kettlebell', 'single', 'KB4002', 'Row from split stance, anti-rotation demand');

-- BW Core (BW6xxx)
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Depth Pushups', 'accessory', 'bodyweight', 'bodyweight', 'BW6001', 'Push-up starting from elevated hands on KB, deficit ROM');

-- =============================================================================
-- 2. UPDATE EXERCISE DICTIONARY (aliases for existing exercises)
-- =============================================================================

-- Add aliases for exercises that map to existing canonical names
UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Kettlebell Swings'
) WHERE canonical_name = 'Swing' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Kettlebell Swings'
);

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Kettlebell SA Swings'
) WHERE canonical_name = 'Swing' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Kettlebell SA Swings'
);

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Front Rack Squat'
) WHERE canonical_name = 'Front Squat' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Front Rack Squat'
);

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Goblet Slow Squat'
) WHERE canonical_name = 'Goblet Squat' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Goblet Slow Squat'
);

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Sumo Squat'
) WHERE canonical_name = 'Goblet Squat' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Sumo Squat'
);

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Dead Snatches'
) WHERE canonical_name = 'Snatch' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Dead Snatches'
);

UPDATE exercise_dictionary SET aliases = json_insert(
    COALESCE(aliases, '[]'),
    '$[#]', 'Dual Rack Strict Press'
) WHERE canonical_name = 'Strict Press' AND NOT EXISTS (
    SELECT 1 FROM json_each(aliases) WHERE value = 'Dual Rack Strict Press'
);

-- Add new canonical entries for exercises not in dictionary
INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
SELECT name, '[]', 
    CASE 
        WHEN code LIKE 'KB1%' THEN 'hinge'
        WHEN code LIKE 'KB2%' THEN 'squat'
        WHEN code LIKE 'KB3%' THEN 'press_vertical'
        WHEN code LIKE 'KB4%' THEN 'pull'
        WHEN code LIKE 'BW6%' THEN 'core_stability'
        ELSE 'unknown'
    END,
    '[]',
    equipment || '_' || weight_type,
    description,
    1
FROM exercises WHERE code >= 'KB1006' AND code <= 'BW6001';

-- =============================================================================
-- 3. WEEK TEMPLATE: Strength Evolution
-- =============================================================================

INSERT INTO week_templates (id, name, description) VALUES
(2, 'Strength Evolution', '10-week progressive KB program by I.A.H. Training. 5 days/week. Weeks 1-2 Learn, 3-6 Build, 7-10 Peak. Mobility + Movement Prep + Strength blocks per day.');

-- =============================================================================
-- 4. DAY TEMPLATES (5 work days)
-- =============================================================================

INSERT INTO day_templates (id, week_template_id, day_number, day_type, training_type_id, notes) VALUES
(8,  2, 1, 'work', 2, 'Lower body: deadlifts, squats, lunges + posterior chain. Mobility + Movement Prep + Strength.'),
(9,  2, 2, 'work', 4, 'Upper body: swings, presses, rows + push-pull balance.'),
(10, 2, 3, 'work', 2, 'Snatch focus: front rack squats, unilateral leg strength.'),
(11, 2, 4, 'work', 2, 'Deadlift variations, split squats, strict press + shoulders.'),
(12, 2, 5, 'work', 3, 'American swings, chest press, walking lunges + upper push.');

-- =============================================================================
-- 5. DAY 8 (Day 1 - Piernas): Block A + Accessory + Block B
-- =============================================================================

-- Block A
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(13, 8, 1, 180, 'Lower body compound movements - Week 1: 4x15, Week 6: 4x12, Week 10: 4x10');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(13, (SELECT id FROM exercises WHERE code='KB1012'), 4, 15, 32, 0, 1),  -- Kettlebell Deadlift
(13, (SELECT id FROM exercises WHERE code='KB1007'), 3, 12, 16, 0, 2),  -- Assisted Single Leg RDL
(13, (SELECT id FROM exercises WHERE code='KB2009'), 4, 10, 20, 1, 3),  -- Mix Dual Rack Squat
(13, (SELECT id FROM exercises WHERE code='KB1013'), 3, 12, 16, 0, 4),  -- Split Stance Deadlift
(13, (SELECT id FROM exercises WHERE code='KB1010'), 3, 8,  20, 0, 5);  -- Hike to Swings

-- Accessory
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(14, 8, 2, 90, 'Unilateral support');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(14, (SELECT id FROM exercises WHERE code='KB2004'), 3, 10, 1);  -- Crossbody Racked Split Squat

-- Block B
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(15, 8, 3, 120, 'Practice + Legs finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(15, 'A', 'Practice', (SELECT id FROM exercises WHERE code='KB1004'), 20, 8, 16, 1),  -- Snatch
(15, 'B', 'Legs',     (SELECT id FROM exercises WHERE code='KB2002'), 24, NULL, 20, 2);  -- Goblet Squat

-- =============================================================================
-- 6. DAY 9 (Day 2 - Upper): Block A + Accessory + Block B
-- =============================================================================

-- Block A
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(16, 9, 1, 150, 'Upper body push-pull');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(16, (SELECT id FROM exercises WHERE code='KB1001'), 4, 10, 20, 0, 1),  -- Swing
(16, (SELECT id FROM exercises WHERE code='KB3008'), 3, 12, 16, 0, 2),  -- Half Kneeling Press
(16, (SELECT id FROM exercises WHERE code='KB4001'), 4, 12, 16, 0, 3),  -- Reverse Grip Row
(16, (SELECT id FROM exercises WHERE code='KB4002'), 3, 8,  16, 0, 4);  -- Split Stance Row

-- Accessory
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(17, 9, 2, 90, 'Chest/shoulders');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(17, (SELECT id FROM exercises WHERE code='BW6001'), 3, 12, 1);  -- Depth Pushups

-- Block B
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(18, 9, 3, 120, 'Practice + Shoulders finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(18, 'A', 'Practice',   (SELECT id FROM exercises WHERE code='KB1003'), 20, 6, 12, 1),  -- Clean
(18, 'B', 'Shoulders',  (SELECT id FROM exercises WHERE code='KB3001'), 16, 8, 16, 2);  -- Strict Press

-- =============================================================================
-- 7. DAY 10 (Day 3 - Snatch/Unilateral): Block A + Accessory + Block B
-- =============================================================================

-- Block A
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(19, 10, 1, 180, 'Snatch focus + unilateral legs');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(19, (SELECT id FROM exercises WHERE code='KB2001'), 4, 10, 20, 1, 1),  -- Front Squat
(19, (SELECT id FROM exercises WHERE code='KB2007'), 3, 10, 16, 0, 2),  -- Goblet B Stance
(19, (SELECT id FROM exercises WHERE code='KB2004'), 4, 10, 16, 0, 3),  -- Crossbody Racked Split Squat
(19, (SELECT id FROM exercises WHERE code='KB1009'), 3, 12, 16, 0, 4);  -- Dual Split Step Deadlift

-- Accessory
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(20, 10, 2, 90, 'Pull support');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(20, (SELECT id FROM exercises WHERE code='KB4001'), 3, 12, 1);  -- Reverse Grip Row

-- Block B
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(21, 10, 3, 120, 'Strength + Practice finishers');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(21, 'A', 'Strength',  (SELECT id FROM exercises WHERE code='KB3002'), 24, NULL, 12, 1),  -- Push Press
(21, 'B', 'Practice',  (SELECT id FROM exercises WHERE code='KB3007'), 20, NULL, 10, 2);  -- Dual Floor Press

-- =============================================================================
-- 8. DAY 11 (Day 4 - Deadlift variations): Block A + Accessory + Block B
-- =============================================================================

-- Block A
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(22, 11, 1, 180, 'Deadlift variations + split squats');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(22, (SELECT id FROM exercises WHERE code='KB1009'), 4, 8,  20, 1, 1),  -- Dual Split Step Deadlift
(22, (SELECT id FROM exercises WHERE code='KB2004'), 4, 12, 16, 0, 2),  -- Crossbody Racked Split Squat
(22, (SELECT id FROM exercises WHERE code='KB2005'), 4, 8,  20, 1, 3),  -- Dual Reverse Lunge
(22, (SELECT id FROM exercises WHERE code='KB2008'), 4, 12, 16, 0, 4);  -- Kang Squat

-- Accessory
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(23, 11, 2, 90, 'Row support');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(23, (SELECT id FROM exercises WHERE code='KB4002'), 4, 8, 1);  -- Split Stance Row

-- Block B
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(24, 11, 3, 120, 'Strength + Practice + Legs');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, sequence_order) VALUES
(24, 'A', 'Strength',  (SELECT id FROM exercises WHERE code='KB3001'), 20, 5, 10, 1),  -- Strict Press
(24, 'B', 'Practice',  (SELECT id FROM exercises WHERE code='KB3009'), 16, NULL, 8, 2),  -- Split Stance Press
(24, 'C', 'Legs',      (SELECT id FROM exercises WHERE code='KB2003'), 20, 6, 12, 3);  -- Front Rack Rev Lunge

-- =============================================================================
-- 9. DAY 12 (Day 5 - Push/Chest): Block A + Accessory + Block B
-- =============================================================================

-- Block A
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(25, 12, 1, 150, 'American swings + upper push');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, suggested_weight_kg, weight_is_per_kettlebell, sequence_order) VALUES
(25, (SELECT id FROM exercises WHERE code='KB1006'), 4, 10, 16, 0, 1),  -- American Swings
(25, (SELECT id FROM exercises WHERE code='KB3007'), 4, 8,  20, 1, 2),  -- Dual Floor Press
(25, (SELECT id FROM exercises WHERE code='KB1016'), 3, 10, 16, 0, 3),  -- RDL Squat
(25, (SELECT id FROM exercises WHERE code='KB2005'), 3, 10, 16, 1, 4);  -- Dual Reverse Lunge

-- Accessory
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(26, 12, 2, 90, 'Push support');

INSERT INTO block_exercise_templates (day_block_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(26, (SELECT id FROM exercises WHERE code='RG3002'), 3, 10, 1);  -- Ring Push-up

-- Block B
INSERT INTO day_block_templates (id, day_template_id, block_type_id, rest_seconds, notes) VALUES
(27, 12, 3, 120, 'Practice + Shoulders + Conditioning');

INSERT INTO finisher_templates (day_block_template_id, subsection_code, emphasis, exercise_id, weight_kg, reps_per_side, total_reps, duration_seconds, sequence_order) VALUES
(27, 'A', 'Practice',      (SELECT id FROM exercises WHERE code='KB3005'), 20, 5, 10, NULL, 1),  -- Clean & Press
(27, 'B', 'Shoulders',     (SELECT id FROM exercises WHERE code='KB3004'), 20, 6, 12, NULL, 2),  -- Kneeling Press
(27, 'C', 'Conditioning',  (SELECT id FROM exercises WHERE code='KB1001'), 16, NULL, 50, NULL, 3);  -- Swings

-- =============================================================================
-- 10. WEIGHT RECOMMENDATIONS (Strength Evolution)
-- =============================================================================

INSERT OR IGNORE INTO weight_recommendations (exercise_id, training_type_id, recommended_weight_kg, weight_is_per_kettlebell, notes) VALUES
((SELECT id FROM exercises WHERE code='KB1012'), 2, 32, 0, 'Heavy deadlift for strength days'),
((SELECT id FROM exercises WHERE code='KB1012'), 1, 24, 0, 'Lighter for practice'),
((SELECT id FROM exercises WHERE code='KB2001'), 2, 20, 1, 'Double KB for strength'),
((SELECT id FROM exercises WHERE code='KB2001'), 1, 16, 1, 'Lighter for practice'),
((SELECT id FROM exercises WHERE code='KB1004'), 2, 20, 0, 'Snatch strength weight'),
((SELECT id FROM exercises WHERE code='KB1001'), 3, 16, 0, 'Swing for endurance'),
((SELECT id FROM exercises WHERE code='KB3001'), 2, 20, 0, 'Strict press strength'),
((SELECT id FROM exercises WHERE code='KB3001'), 1, 16, 0, 'Strict press practice'),
((SELECT id FROM exercises WHERE code='KB3007'), 2, 20, 1, 'Dual floor press strength'),
((SELECT id FROM exercises WHERE code='KB2005'), 2, 20, 1, 'Dual reverse lunge strength');

-- =============================================================================
-- VERIFICATION
-- =============================================================================

SELECT 'Exercises total: ' || COUNT(*) as check1 FROM exercises;
SELECT 'With codes: ' || COUNT(*) as check2 FROM exercises WHERE code IS NOT NULL;
SELECT 'Week templates: ' || COUNT(*) as check3 FROM week_templates;
SELECT 'Day templates (Evolution): ' || COUNT(*) as check4 FROM day_templates WHERE week_template_id = 2;
SELECT 'Block templates (Evolution): ' || COUNT(*) as check5 FROM day_block_templates WHERE day_template_id IN (SELECT id FROM day_templates WHERE week_template_id = 2);

COMMIT;
