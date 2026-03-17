-- Sample extraction: Session K001 (17.03.26)
-- Demonstrates the full extraction schema

-- =============================================================================
-- SOURCE
-- =============================================================================

INSERT INTO reddit_sources (source_url, source_type, author_username, post_title, post_date_raw, source_text_raw)
VALUES (
    'https://www.reddit.com/r/kettlebell/comments/example/17_03_26_daily_work/',
    'comment',
    'ImportantDig1191',
    'Daily Work - 17.03.26',
    '17.03.26',
    'Daily Work

Total Training Time: 1:06:23
Average HR: 146bpm

Block A: Circuit - 120s rest between rounds
2x20kg Kettlebells
5 Gunslingers
5 Dead Cleans
5 Strict Press
5 Tiptoe Squats
X5 - 100 total reps

Accessory Exercise
34 Ab Rollout
7:32 minutes Assault Bike

Block B: Finishers
+60kg Barbell/+2x32kg & 40kg Kettlebells
A: Practice
14 Hang Clean & Press + Jerks
C: Practice
6 Bent Press
E: Overhead TUT
8 Dead Cleans + Jerks + Overhead Squat + Windmills

Daily Bread: Luke 12:22-34...'
);

-- =============================================================================
-- SESSION
-- =============================================================================

INSERT INTO extracted_sessions (
    session_id, source_id, source_layer, source_type,
    session_date_raw, session_date_iso, session_type_raw, title_raw,
    duration_total_raw, duration_total_min, avg_hr_raw, main_load_raw,
    non_training_tail, session_status, validation_notes
) VALUES (
    'K001',
    (SELECT id FROM reddit_sources WHERE source_url LIKE '%17_03_26%'),
    'both',
    'comment',
    '17.03.26',
    '2026-03-17',
    'Daily Work',
    'Daily Work - 17.03.26',
    '1:06:23',
    66.38,
    '146bpm',
    '2x20kg',
    'Daily Bread: Luke 12:22-34...',
    'completa',
    'cola Daily Bread excluida; Block B multimplemento (barbell + kettlebells)'
);

-- =============================================================================
-- BLOCKS
-- =============================================================================

-- Block A: Main circuit
INSERT INTO extracted_blocks (
    block_id, session_id, block_order, block_label_raw, block_type,
    block_header_raw, implement_type, load_raw, count_type, count_raw
) VALUES (
    'K001-B1',
    (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
    1,
    'Block A',
    'main',
    'Circuit - 120s rest between rounds',
    'kettlebell_double',
    '2x20kg Kettlebells',
    'sets_reps',
    'X5 - 100 total reps'
);

-- Accessory: Mixed
INSERT INTO extracted_blocks (
    block_id, session_id, block_order, block_label_raw, block_type,
    implement_type, load_raw, count_type, count_raw, block_notes_raw
) VALUES (
    'K001-B2',
    (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
    2,
    'Accessory Exercise',
    'mixed',
    'mixed',
    'BW + bike',
    'mixed',
    '34 total reps + 7:32 minutes total',
    'mezcla reps (Ab Rollout) y tiempo (Assault Bike)'
);

-- Block B: Finishers (mixed implements)
INSERT INTO extracted_blocks (
    block_id, session_id, block_order, block_label_raw, block_type,
    implement_type, load_raw, count_type, block_notes_raw
) VALUES (
    'K001-B3',
    (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
    3,
    'Block B',
    'finisher',
    'mixed',
    '+60kg Barbell/+2x32kg & 40kg Kettlebells',
    'mixed',
    'subbloques A-F, multimplemento'
);

-- =============================================================================
-- EXERCISES / SUBBLOQUES
-- =============================================================================

-- Block A exercises
INSERT INTO extracted_exercises (
    detail_id, session_id, block_id, exercise_order,
    exercise_name_raw, exercise_name_canonical, confidence, movement_pattern, role_in_session,
    implement_type, load_raw, count_type, count_raw, rest_raw, exercise_id
) VALUES
-- Block A - E1: Gunslingers
('K001-B1-E1', 
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B1'),
 1,
 'Gunslingers', NULL, 'medium', 'complex_mixed', 'main_circuit',
 'kettlebell_double', '2x20kg', 'sets_reps', '5', '120s rest between rounds',
 NULL),

-- Block A - E2: Dead Cleans
('K001-B1-E2',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B1'),
 2,
 'Dead Cleans', 'Dead Clean', 'high', 'pull', 'main_circuit',
 'kettlebell_double', '2x20kg', 'sets_reps', '5', '120s rest between rounds',
 (SELECT id FROM exercises WHERE name = 'Dead Clean')),

-- Block A - E3: Strict Press
('K001-B1-E3',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B1'),
 3,
 'Strict Press', 'Strict Press', 'high', 'press_vertical', 'main_circuit',
 'kettlebell_double', '2x20kg', 'sets_reps', '5', '120s rest between rounds',
 (SELECT id FROM exercises WHERE name = 'Strict Press')),

-- Block A - E4: Tiptoe Squats
('K001-B1-E4',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B1'),
 4,
 'Tiptoe Squats', 'Tiptoe Squat', 'medium', 'squat', 'main_circuit',
 'kettlebell_double', '2x20kg', 'sets_reps', '5', '120s rest between rounds',
 NULL);

-- Accessory exercises
INSERT INTO extracted_exercises (
    detail_id, session_id, block_id, exercise_order,
    exercise_name_raw, exercise_name_canonical, confidence, movement_pattern, role_in_session,
    count_type, count_raw, exercise_id
) VALUES
-- Ab Rollout
('K001-B2-E1',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B2'),
 1,
 'Ab Rollout', 'Ab Rollout', 'high', 'core_stability', 'accessory_strength',
 'total_reps', '34 total reps',
 (SELECT id FROM exercise_dictionary WHERE canonical_name = 'Ab Rollout')),

-- Assault Bike
('K001-B2-E2',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B2'),
 2,
 'Assault Bike', 'Assault Bike', 'high', 'conditioning', 'accessory_conditioning',
 'time_duration', '7:32 minutes total',
 (SELECT id FROM exercise_dictionary WHERE canonical_name = 'Assault Bike'));

-- Block B finishers (subbloques)
INSERT INTO extracted_exercises (
    detail_id, session_id, block_id, subblock_label_raw, subblock_code, subblock_emphasis,
    exercise_order, exercise_name_raw, exercise_name_canonical, confidence, 
    movement_pattern, role_in_session, implement_type, load_raw, count_type, count_raw
) VALUES
-- Subbloque A: Practice
('K001-B3-A',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B3'),
 'A: Practice', 'A', 'Practice',
 1,
 'Hang Clean & Press + Jerks', NULL, 'medium',
 'complex_mixed', 'skill_practice', 'barbell', '+60kg Barbell', 'total_reps', '14 total reps'),

-- Subbloque C: Practice
('K001-B3-C',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B3'),
 'C: Practice', 'C', 'Practice',
 2,
 'Bent Press', 'Bent Press', 'high',
 'press_vertical', 'skill_practice', 'kettlebell_single', '40kg Kettlebell', 'total_reps', '6 total reps'),

-- Subbloque E: Overhead TUT (complex)
('K001-B3-E',
 (SELECT id FROM extracted_sessions WHERE session_id = 'K001'),
 (SELECT id FROM extracted_blocks WHERE block_id = 'K001-B3'),
 'E: Overhead TUT', 'E', 'Overhead TUT',
 3,
 'Dead Cleans + Jerks + Overhead Squat + Windmills', NULL, 'medium',
 'complex_mixed', 'finisher', 'kettlebell_single', '32kg & 40kg Kettlebells', 'total_reps', '8 total reps');

-- =============================================================================
-- DECISION LOG
-- =============================================================================

INSERT INTO extraction_decisions (session_id, entity_type, entity_id, decision_type, decision_reason, original_text_snippet)
VALUES
((SELECT id FROM extracted_sessions WHERE session_id = 'K001'), 'session', 'K001', 'non_training_tail', 
 'Cola Daily Bread identificada y separada del cuerpo entrenable',
 'Daily Bread: Luke 12:22-34...'),

((SELECT id FROM extracted_sessions WHERE session_id = 'K001'), 'block', 'K001-B2', 'mixed_block_handling',
 'Block accessory con métricas mixtas: reps (Ab Rollout) + tiempo (Bike)',
 '34 Ab Rollout / 7:32 minutes Assault Bike'),

((SELECT id FROM extracted_sessions WHERE session_id = 'K001'), 'exercise', 'K001-B1-E1', 'confidence_medium',
 'Gunslingers: ejercicio personalizado del autor, no estándar. Se deja raw.',
 'Gunslingers'),

((SELECT id FROM extracted_sessions WHERE session_id = 'K001'), 'exercise', 'K001-B3-E', 'complex_continuous',
 'Complejo continuo: 4 movimientos sin soltar carga. Se registra como unidad.',
 'Dead Cleans + Jerks + Overhead Squat + Windmills'),

((SELECT id FROM extracted_sessions WHERE session_id = 'K001'), 'block', 'K001-B3', 'multi_implement',
 'Block B usa barbell (60kg) + kettlebells (2x32kg, 40kg)',
 '+60kg Barbell/+2x32kg & 40kg Kettlebells');
