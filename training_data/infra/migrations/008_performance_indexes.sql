-- Migration 008: Performance indexes
-- Rationale: Identified in REVIEW_REPORT.md (2026-03-09)
-- These queries are on commonly-searched text columns that currently lack indexes.
--
-- Approved via: plan-audit-20260317-133913 (patch-dedup-1, patch-dedup-4, patch-dedup-5)
-- Author: DB review cycle 2026-03-17

-- Index on exercises(name) for fast name lookups in queries
-- e.g. SELECT * FROM exercises WHERE name = ?
CREATE INDEX IF NOT EXISTS idx_exercises_name
    ON exercises(name);

-- Index on extracted_exercises(exercise_name_raw) for fast extraction search
-- e.g. SELECT * FROM extracted_exercises WHERE exercise_name_raw LIKE ?
CREATE INDEX IF NOT EXISTS idx_extracted_exercises_name_raw
    ON extracted_exercises(exercise_name_raw);
