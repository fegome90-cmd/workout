PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

INSERT INTO exercises (name, category, equipment, weight_type, code, description) VALUES
('Crossbody Racked Split Squat', 'grind', 'kettlebell', 'single', 'KB2004', 'Split squat with KB racked opposite side'),
('Dual Reverse Lunge',           'grind', 'kettlebell', 'double', 'KB2005', 'Reverse lunge with two bells in rack'),
('Front Rack Reverse Lunge Iso', 'grind', 'kettlebell', 'single', 'KB2006', 'Reverse lunge with front rack KB and isometric hold'),
('Goblet B Stance',              'grind', 'kettlebell', 'single', 'KB2007', 'B stance squat holding KB goblet'),
('Kang Squat',                   'grind', 'kettlebell', 'single', 'KB2008', 'Good morning then squat - hinge+squat hybrid'),
('Mix Dual Rack Squat',          'grind', 'kettlebell', 'single', 'KB2009', 'Rack squat with mixed weights (heavier on working side)'),
('Narrow Stance Squat',          'grind', 'kettlebell', 'single', 'KB2010', 'Goblet squat with narrow stance'),
('Sumo Dual Deadlift',           'grind', 'kettlebell', 'double', 'KB2011', 'Wide stance sumo deadlift with two KBs'),
('Kettlebell Rotational Squat',  'grind', 'kettlebell', 'single', 'KB2012', 'Squat with rotational component'),
('Split Squat Strict Press',     'grind', 'kettlebell', 'single', 'KB2013', 'Strict press performed in split stance');

INSERT OR IGNORE INTO exercise_dictionary (canonical_name, aliases, movement_pattern, primary_muscles, equipment_type, description, is_verified)
SELECT name, '[]', 'squat', '[]', 'kettlebell_single', description, 1
FROM exercises WHERE code BETWEEN 'KB2004' AND 'KB2013';

COMMIT;
