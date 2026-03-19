"""
LEGACY MODULE — exercise_normalizer.py

This module maps exercise names to movement patterns using a PREVIOUS vocabulary
(press, push, core, cardio, mixed). It is NOT AUTHORITATIVE for Reddit integration.

Authoritative path for Reddit: integrate_reddit_data.py → map_movement_pattern()

Vocabulary contract:
  - The schema CHECK constraint defines the canonical vocabulary:
    hinge, press_vertical, press_horizontal, squat, pull, carry,
    rotation, core_stability, conditioning, odd_object, complex_mixed, unknown
  - This module's MOVEMENT_PATTERN_MAP uses an older vocabulary that does NOT
    align with the schema. It should NOT be used for new integrations.
  - If this module is ever reused for integrations, it MUST be migrated first.
"""

EXERCISE_CANONICAL_MAP = {
    "clean": "clean",
    "clean and press": "clean and press",
    "c&p": "clean and press",
    "c&pr": "clean and press",
    "strict press": "strict press",
    "military press": "strict press",
    "overhead press": "strict press",
    "ohp": "strict press",
    "jerk": "jerk",
    "push press": "jerk",
    "double jerk": "double jerk",
    "double clean": "double clean",
    "double clean and jerk": "double clean and jerk",
    "dc&j": "double clean and jerk",
    "squat": "squat",
    "front squat": "front squat",
    "goblet squat": "goblet squat",
    "gs": "goblet squat",
    "hinge": "hinge",
    "rdl": "rdl",
    "romanian deadlift": "rdl",
    "deadlift": "deadlift",
    "snatch": "snatch",
    "single snatch": "single snatch",
    "double snatch": "double snatch",
    "row": "row",
    "kettlebell row": "row",
    "single arm row": "row",
    "pull-up": "pull-up",
    "pullup": "pull-up",
    "chin-up": "chin-up",
    "chinup": "chin-up",
    "dip": "dip",
    "push-up": "push-up",
    "pushup": "push-up",
    "push up": "push-up",
    "sit-up": "sit-up",
    "situp": "sit-up",
    "plank": "plank",
    "hold": "hold",
    "march": "march",
    "bike": "bike",
    "cycling": "bike",
    "run": "run",
    "running": "run",
    "jog": "jog",
    "walk": "walk",
    "walking": "walk",
}

MOVEMENT_PATTERN_MAP = {
    "clean": "hinge",
    "clean and press": "mixed",
    "strict press": "press",
    "military press": "press",
    "overhead press": "press",
    "jerk": "press",
    "push press": "press",
    "double jerk": "press",
    "double clean": "hinge",
    "double clean and jerk": "mixed",
    "squat": "squat",
    "front squat": "squat",
    "goblet squat": "squat",
    "hinge": "hinge",
    "rdl": "hinge",
    "romanian deadlift": "hinge",
    "deadlift": "hinge",
    "snatch": "hinge",
    "single snatch": "hinge",
    "double snatch": "hinge",
    "row": "pull",
    "kettlebell row": "pull",
    "single arm row": "pull",
    "pull-up": "pull",
    "pullup": "pull",
    "chin-up": "pull",
    "chinup": "pull",
    "dip": "push",
    "push-up": "push",
    "pushup": "push",
    "push up": "push",
    "sit-up": "core",
    "situp": "core",
    "plank": "core",
    "hold": "core",
    "march": "cardio",
    "bike": "cardio",
    "cycling": "cardio",
    "run": "cardio",
    "running": "cardio",
    "jog": "cardio",
    "walk": "cardio",
    "walking": "cardio",
}

IMPLEMENT_TYPE_MAP = {
    "clean": "kettlebell_single",
    "clean and press": "kettlebell_single",
    "strict press": "kettlebell_single",
    "military press": "kettlebell_single",
    "overhead press": "kettlebell_single",
    "jerk": "kettlebell_single",
    "push press": "kettlebell_single",
    "double jerk": "kettlebell_double",
    "double clean": "kettlebell_double",
    "double clean and jerk": "kettlebell_double",
    "squat": "kettlebell_single",
    "front squat": "kettlebell_single",
    "goblet squat": "kettlebell_single",
    "hinge": "kettlebell_single",
    "rdl": "kettlebell_single",
    "romanian deadlift": "kettlebell_single",
    "deadlift": "barbell",
    "snatch": "kettlebell_single",
    "single snatch": "kettlebell_single",
    "double snatch": "kettlebell_double",
    "row": "kettlebell_single",
    "kettlebell row": "kettlebell_single",
    "single arm row": "kettlebell_single",
    "pull-up": "bodyweight",
    "pullup": "bodyweight",
    "chin-up": "bodyweight",
    "chinup": "bodyweight",
    "dip": "bodyweight",
    "push-up": "bodyweight",
    "pushup": "bodyweight",
    "push up": "bodyweight",
    "sit-up": "bodyweight",
    "situp": "bodyweight",
    "plank": "bodyweight",
    "hold": "bodyweight",
    "march": "bodyweight",
    "bike": "machine_cardio",
    "cycling": "machine_cardio",
    "run": "bodyweight",
    "running": "bodyweight",
    "jog": "bodyweight",
    "walk": "bodyweight",
    "walking": "bodyweight",
}


def normalize_exercise_name(name: str) -> str:
    name_lower = name.lower().strip()
    return EXERCISE_CANONICAL_MAP.get(name_lower, name_lower)


def get_movement_pattern(canonical_name: str) -> str:
    return MOVEMENT_PATTERN_MAP.get(canonical_name, "mixed")


def get_implement_type(canonical_name: str) -> str:
    return IMPLEMENT_TYPE_MAP.get(canonical_name, "mixed")
