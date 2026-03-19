-- Migration 008: Add exercise_code column
-- Format: XX Y ZZZ (equipment + pattern + sequence)
-- See docs/training_data/PLAN_ID_SCHEMA.md for full spec

PRAGMA foreign_keys = ON;

-- Add code column (nullable first, then populate, then add constraint)
ALTER TABLE exercises ADD COLUMN code TEXT;

-- Assign codes to existing 23 exercises
-- KB = Kettlebell, RG = Rings, BR = Bar
-- 0=Mobility, 1=Hinge, 2=Squat, 3=Press, 4=Pull, 5=Carry, 6=Core, 7=Accessory

UPDATE exercises SET code = 'KB1001' WHERE id = 1;   -- Swing (hinge)
UPDATE exercises SET code = 'KB1002' WHERE id = 2;   -- Half Snatch (hinge)
UPDATE exercises SET code = 'KB3001' WHERE id = 3;   -- Strict Press (press)
UPDATE exercises SET code = 'KB1003' WHERE id = 4;   -- Clean (hinge)
UPDATE exercises SET code = 'KB1004' WHERE id = 5;   -- Snatch (hinge)
UPDATE exercises SET code = 'KB2001' WHERE id = 6;   -- Front Squat (squat)
UPDATE exercises SET code = 'KB1005' WHERE id = 7;   -- Dead Clean (hinge)
UPDATE exercises SET code = 'KB3002' WHERE id = 8;   -- Push Press (press)
UPDATE exercises SET code = 'RG3001' WHERE id = 10;  -- Ring Dip (press)
UPDATE exercises SET code = 'RG3002' WHERE id = 11;  -- Ring Push-up (press)
UPDATE exercises SET code = 'RG7001' WHERE id = 12;  -- Ring Tricep Extension (accessory)
UPDATE exercises SET code = 'RG4001' WHERE id = 13;  -- Ring Row (pull)
UPDATE exercises SET code = 'BR4001' WHERE id = 14;  -- Pull-up (pull)
UPDATE exercises SET code = 'BR4002' WHERE id = 15;  -- Chin-up (pull)
UPDATE exercises SET code = 'KB3003' WHERE id = 20;  -- Clean & Push Press (press)
UPDATE exercises SET code = 'KB3004' WHERE id = 21;  -- Kneeling Press (press)
UPDATE exercises SET code = 'KB2002' WHERE id = 22;  -- Goblet Squat (squat)
UPDATE exercises SET code = 'KB3005' WHERE id = 23;  -- Clean & Press (press)
UPDATE exercises SET code = 'KB2003' WHERE id = 24;  -- Front Rack Reverse Lunge (squat)
UPDATE exercises SET code = 'KB5001' WHERE id = 25;  -- Suitcase March (carry)
UPDATE exercises SET code = 'KB6001' WHERE id = 26;  -- Bottom-up Hold (core)
UPDATE exercises SET code = 'KB5002' WHERE id = 27;  -- Front Rack March (carry)
UPDATE exercises SET code = 'KB3006' WHERE id = 28;  -- Kneeling Clean & Press (press)

-- Add unique constraint
CREATE UNIQUE INDEX IF NOT EXISTS idx_exercises_code ON exercises(code);

-- Verification
SELECT 'Migration 008 complete: ' || COUNT(*) || ' exercises with codes' as status
FROM exercises WHERE code IS NOT NULL;
