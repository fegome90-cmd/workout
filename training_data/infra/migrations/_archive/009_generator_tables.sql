-- Migration 009: Generator Tables (FASE 2)
-- Adds muscle_groups, exercise_muscles, training_cycles, cycle_weeks, workout_presets
-- Enables generator.py functionality

PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- ============================================================
-- 1. muscle_groups
-- ============================================================
CREATE TABLE IF NOT EXISTS muscle_groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT CHECK(category IN ('upper', 'lower', 'core', 'full_body')),
    description TEXT
);

-- Seed: 15 muscle groups
INSERT OR IGNORE INTO muscle_groups (id, name, category, description) VALUES
(1, 'abs', 'core', 'Abdominal muscles'),
(2, 'calves', 'lower', 'Gastrocnemius and soleus'),
(3, 'glutes', 'lower', 'Gluteus maximus, medius, minimus'),
(4, 'hamstrings', 'lower', 'Posterior thigh muscles'),
(5, 'posterior_chain', 'lower', 'Back of body kinetic chain'),
(6, 'quads', 'lower', 'Quadriceps muscles'),
(7, 'back', 'upper', 'Latissimus dorsi, rhomboids, etc.'),
(8, 'biceps', 'upper', 'Biceps brachii'),
(9, 'chest', 'upper', 'Pectoralis major/minor'),
(10, 'grip', 'upper', 'Forearm and hand muscles'),
(11, 'shoulders', 'upper', 'Deltoids and rotator cuff'),
(12, 'triceps', 'upper', 'Triceps brachii'),
(13, 'core', 'core', 'Overall core stabilization'),
(14, 'full_body', 'full_body', 'Total body engagement'),
(15, 'obliques', 'core', 'Side abdominal muscles');

-- ============================================================
-- 2. exercise_muscles (junction table)
-- ============================================================
CREATE TABLE IF NOT EXISTS exercise_muscles (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL,
    muscle_group_id INTEGER NOT NULL,
    emphasis TEXT CHECK(emphasis IN ('primary', 'secondary', 'tertiary')),
    FOREIGN KEY (exercise_id) REFERENCES exercises(id) ON DELETE CASCADE,
    FOREIGN KEY (muscle_group_id) REFERENCES muscle_groups(id),
    UNIQUE(exercise_id, muscle_group_id)
);

-- Sample mappings for key exercises
-- Swings: glutes (primary), hamstrings (primary), core (secondary)
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 3, 'primary' FROM exercises e WHERE e.name = 'Swing';
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 4, 'primary' FROM exercises e WHERE e.name = 'Swing';
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 13, 'secondary' FROM exercises e WHERE e.name = 'Swing';

-- Strict Press: shoulders (primary), triceps (secondary)
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 11, 'primary' FROM exercises e WHERE e.name = 'Strict Press';
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 12, 'secondary' FROM exercises e WHERE e.name = 'Strict Press';

-- Front Squat: quads (primary), glutes (primary), core (secondary)
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 6, 'primary' FROM exercises e WHERE e.name = 'Front Squat';
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 3, 'primary' FROM exercises e WHERE e.name = 'Front Squat';
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT e.id, 13, 'secondary' FROM exercises e WHERE e.name = 'Front Squat';

-- ============================================================
-- 3. training_cycles
-- ============================================================
CREATE TABLE IF NOT EXISTS training_cycles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    duration_weeks INTEGER NOT NULL,
    goal TEXT,
    cycle_type TEXT DEFAULT 'mesocycle',
    status TEXT CHECK(status IN ('planned', 'active', 'completed', 'cancelled')) DEFAULT 'planned',
    created_at TEXT DEFAULT (datetime('now'))
);

-- ============================================================
-- 4. cycle_weeks
-- ============================================================
CREATE TABLE IF NOT EXISTS cycle_weeks (
    id INTEGER PRIMARY KEY,
    cycle_id INTEGER NOT NULL,
    week_number INTEGER NOT NULL,
    focus TEXT,
    week_template_id INTEGER,
    FOREIGN KEY (cycle_id) REFERENCES training_cycles(id) ON DELETE CASCADE,
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id)
);

-- ============================================================
-- 5. workout_presets
-- ============================================================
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

-- Initial presets (4)
INSERT OR IGNORE INTO workout_presets (name, description, goal, intensity_level, target_muscles, avoid_muscles) VALUES
('Push Day', 'Focus on pressing movements', 'strength', 'high', '["shoulders", "triceps", "chest"]', '["legs"]'),
('Pull Day', 'Focus on pulling movements', 'strength', 'high', '["back", "biceps", "grip"]', '["legs"]'),
('Leg Day', 'Focus on lower body', 'strength', 'high', '["quads", "glutes", "hamstrings"]', '["shoulders"]'),
('Full Body', 'Balanced full body workout', 'endurance', 'medium', '["full_body", "core"]', '[]');

COMMIT;

-- Verification
SELECT 'muscle_groups' as table_name, COUNT(*) as count FROM muscle_groups
UNION ALL
SELECT 'exercise_muscles', COUNT(*) FROM exercise_muscles
UNION ALL
SELECT 'workout_presets', COUNT(*) FROM workout_presets;
