-- Migration 008: Workout Generator and Cycle Management
-- Adds tables for smart routine generation, muscle targeting, and training cycles

-- =============================================================================
-- MUSCLE GROUPS REFERENCE
-- =============================================================================

CREATE TABLE IF NOT EXISTS muscle_groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT CHECK(category IN ('upper', 'lower', 'core', 'full_body')),
    description TEXT
);

INSERT OR IGNORE INTO muscle_groups (name, category, description) VALUES
('glutes', 'lower', 'Gluteus muscles'),
('hamstrings', 'lower', 'Back of thigh'),
('quads', 'lower', 'Front of thigh'),
('calves', 'lower', 'Lower leg'),
('posterior_chain', 'lower', 'Back side chain'),
('shoulders', 'upper', 'Deltoids and rotator cuff'),
('triceps', 'upper', 'Back of arm'),
('biceps', 'upper', 'Front of arm'),
('chest', 'upper', 'Pectoral muscles'),
('back', 'upper', 'Latissimus, rhomboids, traps'),
('abs', 'core', 'Abdominal muscles'),
('obliques', 'core', 'Side abs'),
('core', 'core', 'General core stability'),
('full_body', 'full_body', 'Total body engagement'),
('grip', 'upper', 'Forearms and grip strength');

-- =============================================================================
-- EXERCISE TO MUSCLE MAPPING (many-to-many)
-- =============================================================================

CREATE TABLE IF NOT EXISTS exercise_muscles (
    id INTEGER PRIMARY KEY,
    exercise_id INTEGER NOT NULL,
    muscle_group_id INTEGER NOT NULL,
    emphasis TEXT CHECK(emphasis IN ('primary', 'secondary', 'tertiary')),
    FOREIGN KEY (exercise_id) REFERENCES exercises(id) ON DELETE CASCADE,
    FOREIGN KEY (muscle_group_id) REFERENCES muscle_groups(id) ON DELETE CASCADE,
    UNIQUE(exercise_id, muscle_group_id)
);

-- Populate from exercise_dictionary JSON
INSERT OR IGNORE INTO exercise_muscles (exercise_id, muscle_group_id, emphasis)
SELECT 
    e.id,
    mg.id,
    'primary'
FROM exercises e
JOIN exercise_dictionary ed ON e.name = ed.canonical_name
JOIN muscle_groups mg ON ed.primary_muscles LIKE '%' || mg.name || '%';

-- =============================================================================
-- TRAINING CYCLES (Mesocycles/Macrocycles)
-- =============================================================================

CREATE TABLE IF NOT EXISTS training_cycles (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    cycle_type TEXT CHECK(cycle_type IN ('mesocycle', 'macrocycle', 'peaking', 'deload')),
    duration_weeks INTEGER NOT NULL,
    goal TEXT, -- 'strength', 'hypertrophy', 'endurance', 'skill', 'mixed'
    intensity_progression TEXT, -- 'linear', 'undulating', 'wave', 'constant'
    start_date TEXT,
    end_date TEXT,
    status TEXT DEFAULT 'active' CHECK(status IN ('planned', 'active', 'completed', 'cancelled')),
    created_at TEXT DEFAULT (datetime('now'))
);

-- =============================================================================
-- WEEKS WITHIN CYCLES
-- =============================================================================

CREATE TABLE IF NOT EXISTS cycle_weeks (
    id INTEGER PRIMARY KEY,
    cycle_id INTEGER NOT NULL,
    week_number INTEGER NOT NULL,
    week_template_id INTEGER,
    focus TEXT, -- 'strength', 'volume', 'technique', 'recovery'
    intensity_target INTEGER CHECK(intensity_target BETWEEN 1 AND 10),
    volume_target INTEGER, -- total reps target
    notes TEXT,
    FOREIGN KEY (cycle_id) REFERENCES training_cycles(id) ON DELETE CASCADE,
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id),
    UNIQUE(cycle_id, week_number)
);

-- =============================================================================
-- WORKOUT GENERATOR PRESETS
-- =============================================================================

CREATE TABLE IF NOT EXISTS workout_presets (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    goal TEXT CHECK(goal IN ('strength', 'hypertrophy', 'endurance', 'technique', 'fat_loss', 'mixed')),
    duration_minutes INTEGER,
    equipment_available TEXT, -- JSON array
    
    -- Block A configuration
    block_a_rounds INTEGER DEFAULT 5,
    block_a_rest_seconds INTEGER DEFAULT 120,
    block_a_exercise_count INTEGER DEFAULT 4,
    
    -- Accessory configuration
    accessory_sets INTEGER DEFAULT 5,
    accessory_reps INTEGER DEFAULT 8,
    
    -- Block B configuration
    block_b_finishers INTEGER DEFAULT 3,
    
    -- Muscle targeting (JSON)
    target_muscles TEXT, -- ["shoulders", "legs"]
    avoid_muscles TEXT, -- ["grip"] for recovery days
    
    intensity_level TEXT CHECK(intensity_level IN ('low', 'medium', 'high')),
    created_at TEXT DEFAULT (datetime('now'))
);

-- Seed some presets
INSERT OR IGNORE INTO workout_presets (name, description, goal, duration_minutes, target_muscles, intensity_level) VALUES
('Shoulder Focus', 'Emphasis on vertical pressing and shoulder stability', 'hypertrophy', 60, '["shoulders", "triceps"]', 'medium'),
('Leg Day', 'Quad and posterior chain dominant', 'strength', 75, '["quads", "glutes", "hamstrings"]', 'high'),
('Technique Practice', 'Light weights, perfect form', 'technique', 45, '["full_body"]', 'low'),
('Grip & Core', 'Carries, holds, and core stability', 'endurance', 50, '["grip", "core"]', 'medium'),
('Posterior Chain', 'Swings, deadlifts, back work', 'strength', 60, '["posterior_chain", "hamstrings", "glutes"]', 'high'),
('Recovery / Mobility', 'Active recovery, light technique work', 'technique', 30, '["full_body"]', 'low');

-- =============================================================================
-- GENERATED WORKOUTS (Output of generator)
-- =============================================================================

CREATE TABLE IF NOT EXISTS generated_workouts (
    id INTEGER PRIMARY KEY,
    preset_id INTEGER,
    cycle_week_id INTEGER,
    day_number INTEGER,
    name TEXT,
    
    -- Generated configuration
    block_a_exercises TEXT, -- JSON array of exercise_ids
    block_a_load_kg REAL,
    accessory_exercise_id INTEGER,
    block_b_finishers TEXT, -- JSON array
    
    -- Actual performance
    status TEXT DEFAULT 'planned' CHECK(status IN ('planned', 'completed', 'skipped')),
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    
    FOREIGN KEY (preset_id) REFERENCES workout_presets(id),
    FOREIGN KEY (cycle_week_id) REFERENCES cycle_weeks(id),
    FOREIGN KEY (accessory_exercise_id) REFERENCES exercises(id)
);

-- =============================================================================
-- INDEXES
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_exercise_muscles_exercise ON exercise_muscles(exercise_id);
CREATE INDEX IF NOT EXISTS idx_exercise_muscles_muscle ON exercise_muscles(muscle_group_id);
CREATE INDEX IF NOT EXISTS idx_training_cycles_status ON training_cycles(status);
CREATE INDEX IF NOT EXISTS idx_workout_presets_goal ON workout_presets(goal);
CREATE INDEX IF NOT EXISTS idx_generated_workouts_status ON generated_workouts(status);

-- =============================================================================
-- VIEWS FOR QUERIES
-- =============================================================================

-- View: Exercises by muscle group with emphasis
CREATE VIEW IF NOT EXISTS v_exercises_by_muscle AS
SELECT 
    mg.name as muscle_group,
    mg.category,
    e.name as exercise,
    e.category as exercise_category,
    em.emphasis,
    ed.movement_pattern
FROM muscle_groups mg
JOIN exercise_muscles em ON mg.id = em.muscle_group_id
JOIN exercises e ON em.exercise_id = e.id
LEFT JOIN exercise_dictionary ed ON e.name = ed.canonical_name
ORDER BY mg.category, mg.name, em.emphasis;

-- View: Available exercises for routine generation
CREATE VIEW IF NOT EXISTS v_routine_builder_options AS
SELECT 
    e.id,
    e.name,
    e.category,
    e.equipment,
    e.weight_type,
    ed.movement_pattern,
    GROUP_CONCAT(DISTINCT mg.name) as target_muscles,
    CASE 
        WHEN e.category = 'ballistic' THEN 'high_neurological'
        WHEN e.category = 'grind' THEN 'high_tension'
        ELSE 'moderate'
    END as neurological_demand
FROM exercises e
LEFT JOIN exercise_dictionary ed ON e.name = ed.canonical_name
LEFT JOIN exercise_muscles em ON e.id = em.exercise_id
LEFT JOIN muscle_groups mg ON em.muscle_group_id = mg.id
GROUP BY e.id
ORDER BY e.category, e.name;
