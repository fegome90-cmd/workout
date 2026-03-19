CREATE TABLE warmup_exercises (
    -- Identificación
    exercise_id TEXT PRIMARY KEY,
    exercise_name TEXT NOT NULL,
    exercise_name_canonical TEXT,
    
    -- Categorización
    category TEXT CHECK(category IN ('mobility', 'activation', 'prep', 'movement_pattern')),
    movement_pattern TEXT CHECK(movement_pattern IN ('shoulder', 'hip', 'spine', 'ankle', 'wrist', 'core', 'full_body')),
    
    -- Equipamiento (JSON array)
    equipment_needed TEXT CHECK(json_valid(equipment_needed) OR equipment_needed IS NULL),
    equipment_load_kg INTEGER,
    
    -- Ejecución
    default_reps TEXT,
    default_sets INTEGER DEFAULT 1,
    duration_seconds INTEGER,
    
    -- Propósito y técnica
    target_area TEXT,
    preparation_for TEXT,
    technique_notes TEXT,
    
    -- Metadata
    source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Soft delete
    is_active INTEGER DEFAULT 1 CHECK(is_active IN (0, 1)),
    
    -- Constraints de tabla
    UNIQUE(exercise_name, exercise_name_canonical)
);
CREATE INDEX idx_warmup_category ON warmup_exercises(category);
CREATE INDEX idx_warmup_pattern ON warmup_exercises(movement_pattern);
CREATE INDEX idx_warmup_prep ON warmup_exercises(preparation_for);
CREATE INDEX idx_warmup_active ON warmup_exercises(is_active);
CREATE INDEX idx_warmup_cat_pattern 
ON warmup_exercises(category, preparation_for) 
WHERE is_active = 1;
CREATE TRIGGER trg_warmup_updated_at 
AFTER UPDATE ON warmup_exercises
FOR EACH ROW
BEGIN
    UPDATE warmup_exercises 
    SET updated_at = CURRENT_TIMESTAMP 
    WHERE exercise_id = NEW.exercise_id;
END;
