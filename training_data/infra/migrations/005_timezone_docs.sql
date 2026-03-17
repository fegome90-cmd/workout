-- Migration 005: Timezone Documentation
-- Documents UTC timezone behavior

CREATE TABLE IF NOT EXISTS schema_documentation (
    id INTEGER PRIMARY KEY,
    section TEXT NOT NULL,
    key TEXT NOT NULL,
    value TEXT NOT NULL,
    UNIQUE(section, key)
);

INSERT OR REPLACE INTO schema_documentation (section, key, value) VALUES
('timezone', 'storage', 'UTC'),
('timezone', 'note', 'All datetime("now") fields store UTC time'),
('timezone', 'recommendation', 'Application layer should handle conversion if local time needed');
