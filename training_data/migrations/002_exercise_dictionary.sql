-- Migration: Seed exercise dictionary for canonicalization
-- Based on Reddit analysis and common kettlebell movements

INSERT INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified) VALUES
-- Ballistic movements
('Swing', '["Swings", "KB Swing", "Kettlebell Swing"]', 'hinge', '["posterior_chain", "glutes", "hamstrings"]', 'kettlebell_double', 'Two-handed or double kettlebell swing', 1),
('Half Snatch', '["Half Snatches"]', 'ballistic', '["full_body", "shoulders", "hips"]', 'kettlebell_double', 'Snatch to rack position without overhead lockout', 1),
('Snatch', '["Snatches"]', 'ballistic', '["full_body", "shoulders", "explosive"]', 'kettlebell_single', 'Full snatch from ground to overhead', 1),
('Clean', '["Cleans", "Dead Clean", "Dead Cleans"]', 'pull', '["posterior_chain", "biceps", "back"]', 'kettlebell_double', 'Kettlebell clean to rack position', 1),
('Push Press', '["Push Presses"]', 'press_vertical', '["shoulders", "triceps", "legs"]', 'kettlebell_single', 'Press with leg drive assistance', 1),
('Clean & Press', '["Clean and Press", "Clean & Press"]', 'complex_mixed', '["full_body"]', 'kettlebell_single', 'Clean followed by strict press', 1),
('Clean & Push Press', '["Clean and Push Press"]', 'complex_mixed', '["full_body"]', 'kettlebell_single', 'Clean followed by push press', 1),

-- Grind movements
('Strict Press', '["Strict Presses", "Overhead Press"]', 'press_vertical', '["shoulders", "triceps"]', 'kettlebell_double', 'Overhead press without leg drive', 1),
('Front Squat', '["Front Squats"]', 'squat', '["quads", "core", "upper_back"]', 'kettlebell_double', 'Squat with kettlebells in rack position', 1),
('Goblet Squat', '["Goblet Squats"]', 'squat', '["quads", "core"]', 'kettlebell_single', 'Squat holding single kettlebell at chest', 1),
('Tiptoe Squat', '["Tiptoe Squats"]', 'squat', '["quads", "calves", "balance"]', 'kettlebell_double', 'Squat on tiptoes for ankle mobility', 0),
('Bent Press', '["Bent Presses"]', 'press_vertical', '["shoulders", "obliques", "core"]', 'kettlebell_single', 'Old-time strongman press with torso rotation', 1),
('Windmill', '["Windmills"]', 'rotation', '["shoulders", "hamstrings", "core"]', 'kettlebell_single', 'Hip hinge with overhead rotation', 1),
('Turkish Get-up', '["TGU", "Get-up", "Get-ups"]', 'complex_mixed', '["full_body", "shoulders", "core"]', 'kettlebell_single', 'Ground-to-standing sequence', 1),

-- Unilateral/accessory
('Kneeling Press', '["Kneeling Presses"]', 'press_vertical', '["shoulders", "core"]', 'kettlebell_single', 'Half-kneeling overhead press', 1),
('Kneeling Clean & Press', '["Kneeling Clean and Press"]', 'complex_mixed', '["full_body", "core"]', 'kettlebell_single', 'Clean & press from kneeling position', 1),
('Bottom-up Hold', '["Bottom-up Holds"]', 'core_stability', '["grip", "shoulders", "stability"]', 'kettlebell_single', 'Isometric hold with KB upside down', 1),
('Front Rack Reverse Lunge', '["Reverse Lunge", "Lunges"]', 'squat', '["quads", "glutes", "balance"]', 'kettlebell_single', 'Reverse lunge with KB in rack', 1),
('Suitcase March', '["Suitcase Marches", "Suitcase Carry"]', 'carry', '["core", "grip", "obliques"]', 'kettlebell_single', 'Marching carry at side', 1),
('Front Rack March', '["Front Rack Marches"]', 'carry', '["core", "upper_back", "stability"]', 'kettlebell_single', 'March with KB in rack position', 1),

-- Bodyweight/ring accessory
('Ring Dip', '["Ring Dips", "Dips"]', 'press_vertical', '["chest", "triceps", "shoulders"]', 'rings', 'Dips on gymnastic rings', 1),
('Ring Push-up', '["Ring Push-ups"]', 'press_horizontal', '["chest", "shoulders", "triceps"]', 'rings', 'Push-ups on gymnastic rings', 1),
('Ring Tricep Extension', '["Ring Extensions", "Tricep Extensions"]', 'press_vertical', '["triceps"]', 'rings', 'Tricep extension on rings', 1),
('Ring Row', '["Ring Rows"]', 'pull', '["back", "biceps", "rear_delts"]', 'rings', 'Inverted row on rings', 1),
('Pull-up', '["Pull-ups"]', 'pull', '["back", "biceps", "lats"]', 'bar', 'Pull-ups on bar', 1),
('Chin-up', '["Chin-ups"]', 'pull', '["back", "biceps"]', 'bar', 'Chin-ups on bar', 1),
('Ab Rollout', '["Ab Rollouts", "Rollout"]', 'core_stability', '["abs", "core"]', 'bodyweight', 'Ab wheel or barbell rollout', 1),

-- Conditioning/odd object
('Assault Bike', '["Bike", "Airdyne"]', 'conditioning', '["full_body", "cardio"]', 'bike', 'Air resistance bike', 1),
('Sandbag Carry', '["Sandbag"]', 'carry', '["core", "grip", "full_body"]', 'sandbag', 'Carrying sandbag', 0),
('Barbell Complex', '["Barbell"]', 'complex_mixed', '["full_body"]', 'barbell', 'Barbell-based complex', 0),

-- Special/complex movements (from Reddit analysis)
('Gunslinger', '["Gunslingers"]', 'complex_mixed', '["shoulders", "core", "mobility"]', 'kettlebell_double', 'Custom movement from Reddit, needs video reference', 0),
('Hang Clean & Press', '["Hang Clean and Press"]', 'complex_mixed', '["posterior_chain", "shoulders"]', 'barbell', 'Hang clean to press', 0),
('Jerk', '["Jerks"]', 'press_vertical', '["shoulders", "legs", "explosive"]', 'kettlebell_single', 'Jerk from rack to overhead', 1),
('Overhead Squat', '["OHS", "Overhead Squats"]', 'squat', '["shoulders", "core", "legs"]', 'barbell', 'Squat with weight overhead', 1);
