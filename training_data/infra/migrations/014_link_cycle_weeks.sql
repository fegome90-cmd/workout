-- Migration 014: Link training cycles to week templates
-- Date: 2026-03-19
-- Purpose: Create cycle_weeks entries to link cycles to programs

PRAGMA foreign_keys = ON;

BEGIN;

-- Link cycles to their corresponding week templates
-- Cycle 2 (Strength Evolution) → Week Template 2
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES 
    (2, 1, 'Learn Phase - Weeks 1-2', 2),
    (2, 2, 'Learn Phase - Weeks 3-4', 2),
    (2, 3, 'Build Phase - Weeks 5-6', 2),
    (2, 4, 'Build Phase - Weeks 7-8', 2),
    (2, 5, 'Peak Phase - Weeks 9-10', 2);

-- Cycle 3 (KBOMG Vol 1) → Week Template 3
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES
    (3, 1, 'Adaptation', 3),
    (3, 2, 'Volume accumulation', 3),
    (3, 3, 'Intensity increase', 3),
    (3, 4, 'Peak volume', 3),
    (3, 5, 'Deload', 3),
    (3, 6, 'Rebuild', 3),
    (3, 7, 'Progressive overload', 3),
    (3, 8, 'Test week', 3);

-- Cycle 4 (KBOMG Vol 2) → Week Template 4
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES
    (4, 1, 'Foundation', 4),
    (4, 2, 'Progression', 4),
    (4, 3, 'Intensification', 4),
    (4, 4, 'Peak', 4);

-- Cycle 5 (2D-1R Rotativo) → Week Template 5
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES
    (5, 1, 'Day A + B + Rest rotation', 5);

-- Cycle 6 (88kg Optimized) → Week Template 6
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES
    (6, 1, 'Session 1 + 2 split', 6);

-- Cycle 7 (Volumen IEE) → Week Template 7
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES
    (7, 1, 'EMOM + Ladder protocols', 7);

-- Cycle 8 (Week A Foundation - active) → Week Template 1
INSERT INTO cycle_weeks (cycle_id, week_number, focus, week_template_id)
VALUES
    (8, 1, 'Week A practice', 1);

COMMIT;

-- Verification
SELECT 'Cycle Weeks Created:' as info;
SELECT COUNT(*) as total_cycle_weeks FROM cycle_weeks;
