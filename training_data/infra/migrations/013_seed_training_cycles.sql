-- Migration 013: Seed training cycles for each program
-- Date: 2026-03-19
-- Purpose: Create training cycles for all week templates

PRAGMA foreign_keys = ON;

BEGIN;

-- Deactivate the existing active cycle
UPDATE training_cycles SET status = 'completed' WHERE status = 'active';

-- Create training cycles for each program

-- Strength Evolution (10 weeks, 5 days/week)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('Strength Evolution Cycle 1', 10, 'Build strength foundation', 'mesocycle', 'planned');

-- KBOMG Vol 1 (8 weeks, 4 days/week)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('KBOMG Volume 1', 8, 'Muscle and strength gains', 'mesocycle', 'planned');

-- KBOMG Vol 2 (progressive, 4 days/week)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('KBOMG Volume 2', 8, 'Progressive overload', 'mesocycle', 'planned');

-- 2D-1R Rotativo (continuous rotation)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('2D-1R Rotativo', 4, 'Continuous 2-day rotation', 'microcycle', 'planned');

-- 88kg Optimized (2-day split)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('88kg Optimized', 4, 'Strength for 88kg male', 'microcycle', 'planned');

-- Volumen IEE (EMOM/ladders focus)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('Volumen IEE', 4, 'Volume accumulation', 'microcycle', 'planned');

-- Week A (original program, make it active)
INSERT INTO training_cycles (name, duration_weeks, goal, cycle_type, status)
VALUES ('Week A Foundation', 4, 'Technique foundation', 'microcycle', 'active');

COMMIT;

-- Verification
SELECT 'Training Cycles Created:' as info;
SELECT id, name, duration_weeks, status FROM training_cycles ORDER BY id;
