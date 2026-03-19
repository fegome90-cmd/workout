-- Fase 1: Canonicalización disciplinada
-- 3 buckets: alias seguros, nuevas entradas canónicas, unresolved
-- Gate: 100% clasificados, 0 inventados

-- ============================================================
-- BUCKET 1: ALIAS SEGUROS (add to existing dict entries)
-- These are valid name variations of already-defined canonicals
-- ============================================================

-- chin up → Chin-up
UPDATE exercise_dictionary 
SET aliases = json_insert(aliases, '$[#]', 'chin up')
WHERE canonical_name = 'Chin-up';

-- pull up → Pull-up
UPDATE exercise_dictionary 
SET aliases = json_insert(aliases, '$[#]', 'pull up')
WHERE canonical_name = 'Pull-up';

-- press → Strict Press (common shorthand in kettlebell context)
UPDATE exercise_dictionary 
SET aliases = json_insert(aliases, '$[#]', 'press')
WHERE canonical_name = 'Strict Press';

-- ============================================================
-- BUCKET 2: NUEVAS ENTRADAS CANÓNICAS JUSTIFICADAS
-- Well-defined exercises with clear movement patterns
-- ============================================================

-- goodmorning: posterior chain hinge
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Goodmorning', '["Good mornings", "Good Morning"]', 'hinge', '["posterior_chain", "hamstrings", "lower_back"]', 'kettlebell_single', 'Hip hinge with kettlebell at chest', 0);

-- bench press: horizontal press
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Bench Press', '["Bench", "Flat Bench"]', 'press_horizontal', '["chest", "triceps", "shoulders"]', 'barbell', 'Horizontal pressing on bench', 0);

-- bar dips: vertical press (dips press upward)
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Bar Dip', '["Bar Dips", "Dips on bar"]', 'press_vertical', '["chest", "triceps", "shoulders"]', 'bar', 'Dips on parallel bars', 0);

-- seated press: vertical press variation
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Seated Press', '["Seated Strict Press"]', 'press_vertical', '["shoulders", "triceps"]', 'kettlebell_single', 'Overhead press from seated position', 0);

-- kneeling halos: core stability
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Kneeling Halo', '["Kneeling Halos"]', 'core_stability', '["shoulders", "core"]', 'kettlebell_single', 'Halo movement from kneeling position', 0);

-- bottoms up clean & press: compound complex
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Bottoms Up Clean & Press', '["BU Clean and Press", "BU C&P"]', 'complex_mixed', '["full_body"]', 'kettlebell_single', 'Bottoms up clean followed by press', 0);

-- one arm push up: horizontal press (BW)
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('One Arm Push Up', '["OAPU", "One-arm Push-up"]', 'press_horizontal', '["chest", "triceps", "core"]', 'bodyweight', 'Single arm push-up', 0);

-- ring plank: core stability on rings
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Ring Plank', '[]', 'core_stability', '["core", "shoulders"]', 'rings', 'Plank with hands on gymnastic rings', 0);

-- shrugs: pull approximation (scapular elevation)
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Shrugs', '["Shrug", "KB Shrugs"]', 'pull', '["traps", "upper_back"]', 'kettlebell_single', 'Scapular elevation with kettlebell (pragmatic_approximation: pull is closest available)', 0);

-- kickstand rows: unilateral pull
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Kickstand Row', '["Kickstand Rows"]', 'pull', '["back", "biceps", "core"]', 'kettlebell_single', 'Single arm row in kickstand stance', 0);

-- tricep extension: press_vertical (semantic fix pending in Fase 2, current: core_stability)
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Tricep Extension', '["Tricep Extensions"]', 'core_stability', '["triceps"]', 'kettlebell_single', 'Tricep isolation extension (NOTE: semantic fix to press_vertical pending in Fase 2)', 0);

-- bottoms up press: hinge (current mapping, semantic fix pending in Fase 2)
INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
VALUES ('Bottoms Up Press', '["BU Press"]', 'hinge', '["shoulders", "core", "grip"]', 'kettlebell_single', 'Press with kettlebell inverted (NOTE: semantic fix to press_vertical pending in Fase 2)', 0);

-- ============================================================
-- BUCKET 3: UNRESOLVED/AMBIGUOUS
-- Not adding to dictionary - too generic or unknown
-- rows → unresolved (no variant info: ring rows? kb rows? bb rows?)
-- picks → unresolved (unknown movement pattern)
-- ============================================================

-- No action needed - these remain as extracted_exercises entries
-- with their current movement_pattern but NO canonical_name mapping.
-- They will be addressed when more context is available.
