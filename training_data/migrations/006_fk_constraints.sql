-- Migration 006: Add ON DELETE SET NULL to training_sessions FKs
-- Requires recreating table (SQLite limitation)

-- Backup current data
CREATE TABLE IF NOT EXISTS training_sessions_backup AS SELECT * FROM training_sessions;

-- Create new table with proper constraints
CREATE TABLE training_sessions_new (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    day_template_id INTEGER,
    week_template_id INTEGER,
    bodyweight_kg REAL,
    sleep_hours REAL,
    energy_level INTEGER CHECK(energy_level BETWEEN 1 AND 5),
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (day_template_id) REFERENCES day_templates(id) ON DELETE SET NULL,
    FOREIGN KEY (week_template_id) REFERENCES week_templates(id) ON DELETE SET NULL
);

-- Restore data
INSERT INTO training_sessions_new SELECT * FROM training_sessions;

-- Drop old table
DROP TABLE training_sessions;

-- Rename new table
ALTER TABLE training_sessions_new RENAME TO training_sessions;

-- Recreate indexes
CREATE INDEX IF NOT EXISTS idx_training_sessions_date ON training_sessions(date);
CREATE INDEX IF NOT EXISTS idx_training_sessions_day ON training_sessions(day_template_id);

-- Verify count
SELECT 'Rows migrated: ' || COUNT(*) FROM training_sessions;
