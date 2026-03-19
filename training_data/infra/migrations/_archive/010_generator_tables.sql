-- Migration 010: Generator tables
-- Enables generator.py: muscles, muscle, pattern, presets, build, cycle
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- =============================================================================
-- 1. MUSCLE GROUPS (15 groups from VALID_MUSCLE_GROUPS in generator.py)
-- =============================================================================

CREATE TABLE IF NOT EXISTS muscle_groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT CHECK(category IN ('upper', 'lower', 'core', 'full_body')),
    description TEXT
);

INSERT INTO muscle_groups (name, category, description) VALUES
('abs',             'core',      'Rectus abdominis - trunk flexion'),
('obliques',        'core',      'Internal and external obliques - rotation and lateral flexion'),
('core',            'core',      'General core stabilization (transverse abdominis, multifidus)'),
('glutes',          'lower',     'Gluteus maximus, medius, minimus - hip extension and abduction'),
('hamstrings',      'lower',     'Biceps femoris, semimembranosus, semitendinosus - knee flexion, hip extension'),
('quads',           'lower',     'Quadriceps femoris - knee extension'),
('calves',          'lower',     'Gastrocnemius and soleus - plantar flexion'),
('posterior_chain',  'lower',     'Combined posterior chain (glutes, hamstrings, erectors)'),
('shoulders',       'upper',     'Deltoids (anterior, lateral, posterior) - shoulder flexion, abduction, extension'),
('back',            'upper',     'Latissimus dorsi, rhomboids, trapezius - pulling movements'),
('chest',           'upper',     'Pectoralis major and minor - horizontal pressing'),
('biceps',          'upper',     'Biceps brachii - elbow flexion'),
('triceps',         'upper',     'Triceps brachii - elbow extension'),
('grip',            'upper',     'Forearm flexors and extensors - grip strength'),
('full_body',       'full_body', 'Multiple muscle groups engaged simultaneously');

-- =============================================================================
-- 2. EXERCISE-MUSCLE MAPPING
-- =============================================================================

CREATE TABLE IF NOT EXISTS exercise_muscles (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL,
    muscle_group_id INTEGER NOT NULL,
    emphasis TEXT CHECK(emphasis IN ('primary', 'secondary', 'tertiary')),
    FOREIGN KEY (exercise_id) REFERENCES exercises(id) ON DELETE CASCADE,
    FOREIGN KEY (muscle_group_id) REFERENCES muscle_groups(id),
    UNIQUE(exercise_id, muscle_group_id)
);

-- KB Hinge exercises
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary'
FROM exercises e CROSS JOIN muscle_groups mg
WHERE e.code = 'KB1001' AND mg.name = 'glutes';  -- Swing
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1001' AND mg.name = 'hamstrings';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1001' AND mg.name = 'core';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1001' AND mg.name = 'grip';

-- Snatch (KB1004)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1004' AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1004' AND mg.name = 'hamstrings';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1004' AND mg.name = 'shoulders';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1004' AND mg.name = 'back';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1004' AND mg.name = 'core';

-- Clean (KB1003)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1003' AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1003' AND mg.name = 'hamstrings';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1003' AND mg.name = 'shoulders';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1003' AND mg.name = 'core';

-- Deadlift (KB1012)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1012' AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1012' AND mg.name = 'hamstrings';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1012' AND mg.name = 'posterior_chain';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1012' AND mg.name = 'back';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1012' AND mg.name = 'grip';

-- RDL (KB1012 reuse for all RDL variants)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB1007','KB1014','KB1015') AND mg.name = 'hamstrings';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB1007','KB1014','KB1015') AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB1007','KB1014','KB1015') AND mg.name = 'core';

-- Squats (all KB2xxx)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB2%' AND mg.name = 'quads';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB2%' AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB2%' AND mg.name = 'core';

-- Strict Press (KB3001)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3001' AND mg.name = 'shoulders';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3001' AND mg.name = 'triceps';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3001' AND mg.name = 'core';

-- All press exercises (KB3xxx)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB3%' AND mg.name = 'shoulders' AND e.code != 'KB3001';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB3%' AND mg.name = 'triceps' AND e.code != 'KB3001';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB3%' AND mg.name = 'core' AND e.code != 'KB3001';

-- Clean & Press (KB3005) - also chest
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3005' AND mg.name = 'chest';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3005' AND mg.name = 'glutes';

-- Thruster (KB3013) - also quads
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3013' AND mg.name = 'quads';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3013' AND mg.name = 'glutes';

-- Floor Press (KB3007) - horizontal push, more chest
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3007' AND mg.name = 'chest';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3007' AND mg.name = 'triceps';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB3007' AND mg.name = 'shoulders';

-- Rows (KB4xxx) - all pull exercises
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB4%' AND mg.name = 'back';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB4%' AND mg.name = 'biceps';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB4%' AND mg.name = 'core';

-- Renegade Row (KB4003) - extra core/shoulder demand
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB4003' AND mg.name = 'shoulders';

-- Carries (KB5xxx)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB5%' AND mg.name = 'core';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB5%' AND mg.name = 'grip';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB5%' AND mg.name = 'shoulders';

-- Core (KB6xxx)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB6%' AND mg.name = 'core';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code LIKE 'KB6%' AND mg.name = 'obliques';

-- Windmill (KB6001, KB6002) - also shoulders
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB6001','KB6002') AND mg.name = 'shoulders';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB6001','KB6002') AND mg.name = 'hamstrings';

-- Accessory (KB7xxx)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB7001' AND mg.name = 'shoulders';  -- Shrug
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB7002' AND mg.name = 'biceps';  -- Bicep Curl
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB7003' AND mg.name = 'biceps';  -- Hammer Curl
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB7004' AND mg.name = 'shoulders';  -- Rear Delt Fly
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB7004' AND mg.name = 'back';

-- Ring exercises (RG)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG3001' AND mg.name = 'triceps';  -- Ring Dip
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG3001' AND mg.name = 'chest';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG3001' AND mg.name = 'shoulders';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG3002' AND mg.name = 'chest';  -- Ring Push-up
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG3002' AND mg.name = 'triceps';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG3002' AND mg.name = 'core';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG4001' AND mg.name = 'back';  -- Ring Row
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG4001' AND mg.name = 'biceps';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG4002' AND mg.name = 'back';  -- Ring Pull-Up
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG4002' AND mg.name = 'biceps';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG4003' AND mg.name = 'shoulders';  -- Ring Face-Pull
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG4003' AND mg.name = 'back';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'RG7001' AND mg.name = 'triceps';  -- Ring Tricep Ext

-- Bar exercises (BR)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR4001' AND mg.name = 'back';  -- Pull-up
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR4001' AND mg.name = 'biceps';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR4001' AND mg.name = 'grip';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR4002' AND mg.name = 'back';  -- Chin-up
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR4002' AND mg.name = 'biceps';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR6001' AND mg.name = 'abs';  -- Hanging Leg Raise
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BR6001' AND mg.name = 'grip';

-- Bodyweight exercises (BW)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BW6001' AND mg.name = 'chest';  -- Depth Pushups
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BW6001' AND mg.name = 'triceps';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BW6001' AND mg.name = 'shoulders';

INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BW6002' AND mg.name = 'quads';  -- Hip Flexor Step-Up
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'BW6002' AND mg.name = 'glutes';

-- Half Snatch (KB1002)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1002' AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1002' AND mg.name = 'shoulders';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1002' AND mg.name = 'hamstrings';

-- Hip Thruster (KB1018)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1018' AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code = 'KB1018' AND mg.name = 'hamstrings';

-- Crossbody/Sumo DL (KB1008, KB2011)
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB1008','KB2011') AND mg.name = 'glutes';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'primary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB1008','KB2011') AND mg.name = 'hamstrings';
INSERT INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, mg.id, 'secondary' FROM exercises e CROSS JOIN muscle_groups mg WHERE e.code IN ('KB1008','KB2011') AND mg.name = 'obliques';

-- =============================================================================
-- 3. TRAINING CYCLES + CYCLE WEEKS
-- =============================================================================

CREATE TABLE IF NOT EXISTS training_cycles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    duration_weeks INTEGER NOT NULL,
    goal TEXT,
    cycle_type TEXT DEFAULT 'mesocycle',
    status TEXT CHECK(status IN ('planned', 'active', 'completed', 'cancelled')) DEFAULT 'planned',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS cycle_weeks (
    id INTEGER PRIMARY KEY,
    cycle_id INTEGER NOT NULL,
    week_number INTEGER NOT NULL,
    focus TEXT,
    week_template_id INTEGER,
    FOREIGN KEY (cycle_id) REFERENCES training_cycles(id) ON DELETE CASCADE,
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id)
);

-- =============================================================================
-- 4. WORKOUT PRESETS
-- =============================================================================

CREATE TABLE IF NOT EXISTS workout_presets (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    goal TEXT CHECK(goal IN ('strength', 'hypertrophy', 'endurance', 'technique', 'fat_loss')),
    duration_minutes INTEGER,
    intensity_level TEXT CHECK(intensity_level IN ('low', 'medium', 'high')),
    target_muscles TEXT,    -- JSON array
    avoid_muscles TEXT,     -- JSON array
    block_a_rounds INTEGER DEFAULT 5,
    block_a_rest_seconds INTEGER DEFAULT 120,
    accessory_sets INTEGER DEFAULT 5,
    accessory_reps INTEGER DEFAULT 8,
    block_b_finishers INTEGER DEFAULT 3,
    created_at TEXT DEFAULT (datetime('now'))
);

INSERT INTO workout_presets (name, description, goal, duration_minutes, intensity_level, target_muscles, avoid_muscles, block_a_rounds, block_a_rest_seconds, accessory_sets, accessory_reps, block_b_finishers) VALUES
('Push Day', 'Shoulders, triceps and chest focus', 'strength', 45, 'medium',
    '["shoulders", "triceps", "chest"]', '["quads", "glutes", "hamstrings"]',
    5, 120, 5, 8, 3),
('Pull Day', 'Back, biceps and grip focus', 'strength', 45, 'medium',
    '["back", "biceps", "grip"]', '["quads", "glutes"]',
    5, 120, 5, 8, 3),
('Leg Day', 'Quads, glutes and hamstrings focus', 'strength', 45, 'high',
    '["quads", "glutes", "hamstrings", "posterior_chain"]', '["chest", "triceps"]',
    5, 180, 3, 10, 2),
('Full Body', 'All muscle groups, endurance focus', 'endurance', 30, 'low',
    '["full_body", "core"]', '[]',
    4, 105, 5, 10, 4);

-- =============================================================================
-- VERIFICATION
-- =============================================================================

SELECT 'muscle_groups: ' || COUNT(*) FROM muscle_groups;
SELECT 'exercise_muscles: ' || COUNT(*) FROM exercise_muscles;
SELECT 'training_cycles: ' || COUNT(*) FROM training_cycles;
SELECT 'cycle_weeks: ' || COUNT(*) FROM cycle_weeks;
SELECT 'workout_presets: ' || COUNT(*) FROM workout_presets;

COMMIT;
