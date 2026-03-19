-- Migration 012: Warm-up block
-- ADR-001: day_warmup_templates + warm-up exercises
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- =============================================================================
-- 1. CREATE day_warmup_templates
-- =============================================================================

CREATE TABLE IF NOT EXISTS day_warmup_templates (
    id INTEGER PRIMARY KEY,
    day_template_id INTEGER NOT NULL,
    exercise_id INTEGER NOT NULL,
    sets INTEGER DEFAULT 1,
    reps_per_set INTEGER,
    duration_seconds INTEGER,
    sequence_order INTEGER NOT NULL DEFAULT 0,
    notes TEXT,
    FOREIGN KEY (day_template_id) REFERENCES day_templates(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id)
);

CREATE INDEX IF NOT EXISTS idx_warmup_day ON day_warmup_templates(day_template_id);

-- =============================================================================
-- 2. WARM-UP EXERCISES (category='conditioning')
-- =============================================================================

-- BW = bodyweight, KB7xxx = kettlebell accessory
INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Shoulder CARs',           'conditioning', 'bodyweight', 'bodyweight', 'BW7001', 'Controlled articular rotations at the shoulder joint'),
('Hip Mobility',            'conditioning', 'bodyweight', 'bodyweight', 'BW7002', 'General hip mobility routine (circles, flexion/extension)'),
('Band Pull Apart',         'conditioning', 'mixed',      'single',     'MX0001', 'Pull band apart at chest height for rear delt activation'),
('Prying Goblet Squat',     'conditioning', 'kettlebell', 'single',     'KB7005', 'Hold bottom of goblet squat, use elbows to push knees out'),
('Glute Bridge',            'conditioning', 'bodyweight', 'bodyweight', 'BW7003', 'Hip extension from lying, glute activation'),
('Half Kneeling Rotation',  'conditioning', 'bodyweight', 'bodyweight', 'BW7004', 'Rotate through 3 positions from half-kneeling'),
('Three Point Rotations',   'conditioning', 'bodyweight', 'bodyweight', 'BW7005', 'Three-point thoracic rotation drill'),
('Plank Hold',              'conditioning', 'bodyweight', 'bodyweight', 'BW7006', 'Front plank for core activation'),
('KB Halo',                 'conditioning', 'kettlebell', 'single',     'KB7006', 'Circle the KB around the head for shoulder mobility'),
('Wrist Mobility',          'conditioning', 'bodyweight', 'bodyweight', 'BW7007', 'Wrist circles and stretches');

-- Add to exercise_dictionary
INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, movement_pattern, equipment_type, description, is_verified)
SELECT name, '[]', 'conditioning', equipment || '_' || weight_type, description, 1
FROM exercises WHERE code BETWEEN 'BW7001' AND 'BW7007' OR code IN ('MX0001','KB7005','KB7006');

-- Add exercise_muscles for warm-ups
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW7001' AND mg.name = 'shoulders'
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW7002' AND mg.name IN ('glutes', 'hamstrings')
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'MX0001' AND mg.name = 'shoulders'
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB7005' AND mg.name = 'quads'
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'BW7003' AND mg.name = 'glutes'
AND NOT EXISTS (SELECT 1 FROM exercise_muscles WHERE exercise_id=e.id AND muscle_group_id=mg.id);

-- =============================================================================
-- 3. SEED: Strength Evolution warm-ups (week_template_id=2)
-- =============================================================================

-- Day 8 (Day 1 - Piernas): Hip mobility + glute bridges + prying goblet
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order, notes) VALUES
(8, (SELECT id FROM exercises WHERE code='BW7002'), 1, 300, 1, '5 min hip/ankle/shoulder mobility');
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(8, (SELECT id FROM exercises WHERE code='BW7003'), 2, 15, 2);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(8, (SELECT id FROM exercises WHERE code='KB7005'), 1, 10, 3);

-- Day 9 (Day 2 - Upper): Shoulder CARs + band pull aparts + rotations
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(9, (SELECT id FROM exercises WHERE code='BW7001'), 1, 180, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(9, (SELECT id FROM exercises WHERE code='MX0001'), 2, 12, 2);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(9, (SELECT id FROM exercises WHERE code='BW7005'), 1, 15, 3);

-- Day 10 (Day 3 - Snatch): Shoulder CARs + hip mobility + prying goblet
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(10, (SELECT id FROM exercises WHERE code='BW7001'), 1, 180, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(10, (SELECT id FROM exercises WHERE code='BW7002'), 1, 180, 2);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(10, (SELECT id FROM exercises WHERE code='KB7005'), 1, 10, 3);

-- Day 11 (Day 4 - Deadlifts): Hip mobility + glute bridges + rotations
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(11, (SELECT id FROM exercises WHERE code='BW7002'), 1, 300, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(11, (SELECT id FROM exercises WHERE code='BW7003'), 2, 15, 2);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(11, (SELECT id FROM exercises WHERE code='BW7004'), 1, 12, 3);

-- Day 12 (Day 5 - Push): Shoulder CARs + band pull aparts + hip flexor
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(12, (SELECT id FROM exercises WHERE code='BW7001'), 1, 180, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(12, (SELECT id FROM exercises WHERE code='MX0001'), 2, 12, 2);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(12, (SELECT id FROM exercises WHERE code='BW6002'), 1, 12, 3);

-- =============================================================================
-- 4. SEED: KBOMG Vol 1 warm-ups (week_template_id=3)
-- =============================================================================

-- Day 13 (A): Shoulder CARs
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(13, (SELECT id FROM exercises WHERE code='BW7001'), 1, 300, 1);

-- Day 14 (B): Hip Mobility + plank
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(14, (SELECT id FROM exercises WHERE code='BW7002'), 1, 300, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order, notes) VALUES
(14, (SELECT id FROM exercises WHERE code='BW7006'), 1, 60, 2, '1 min plank to start');

-- Day 15 (C): Shoulder CARs
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(15, (SELECT id FROM exercises WHERE code='BW7001'), 1, 180, 1);

-- Day 16 (D): Hip Mobility light
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order, notes) VALUES
(16, (SELECT id FROM exercises WHERE code='BW7002'), 1, 300, 1, '5 min light');

-- =============================================================================
-- 5. SEED: 88kg warm-ups (week_template_id=6)
-- =============================================================================

-- Day 20 (Sesion 1): Hip/ankle/shoulder + bridges
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(20, (SELECT id FROM exercises WHERE code='BW7002'), 1, 300, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(20, (SELECT id FROM exercises WHERE code='BW7003'), 2, 15, 2);

-- Day 21 (Sesion 2): Shoulder/torso/wrist
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, duration_seconds, sequence_order) VALUES
(21, (SELECT id FROM exercises WHERE code='BW7001'), 1, 180, 1);
INSERT INTO day_warmup_templates (day_template_id, exercise_id, sets, reps_per_set, sequence_order) VALUES
(21, (SELECT id FROM exercises WHERE code='BW7004'), 1, 12, 2);

-- =============================================================================
-- VERIFICATION
-- =============================================================================

SELECT 'day_warmup_templates: ' || COUNT(*) FROM day_warmup_templates;
SELECT 'Warm-up exercises: ' || COUNT(*) FROM exercises WHERE category = 'conditioning';
SELECT 'Warm-ups by program:' as info;
SELECT wt.name, COUNT(w.id) as warmup_count
FROM week_templates wt
JOIN day_templates dt ON dt.week_template_id = wt.id
JOIN day_warmup_templates w ON w.day_template_id = dt.id
GROUP BY wt.name;

COMMIT;
