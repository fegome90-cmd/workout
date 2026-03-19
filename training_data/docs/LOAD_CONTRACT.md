# Load Contract v1

## Definitions

### `load_raw` (TEXT)
Raw notation exactly as extracted from source. NEVER modified.
Examples: `20`, `2x20`, `32/40`, `2+40kg`, `(96kg BW)`, `NULL`

### `external_load_kg` (REAL, nullable)
Weight of the external implement ONLY. NULL when:
- Exercise is bodyweight with no added load
- Load is ambiguous/unknown
- Parser didn't extract load

Examples:
- KB press with 24kg → 24.0
- KB press with 2x20kg → 20.0 (each KB)
- Bodyweight push-up → NULL
- Weighted dips 2+40kg → 40.0
- Range 32/40kg → NULL (ambiguous)
- Main circuit without propagated load → NULL (parser bug, not a metric)

### `added_load_kg` (REAL, nullable)
Additional weight added to bodyweight exercises. NULL when:
- Exercise is NOT bodyweight
- No added load

Examples:
- Bar dips 2+40kg → 40.0
- Chin up with 10kg → 10.0
- KB press with 24kg → NULL (not bodyweight)

### `is_bodyweight` (BOOLEAN)
True if the exercise uses bodyweight as primary resistance.
Examples:
- Push-up → true
- Dip → true
- KB swing → false
- Bench press → false

### `load_confidence` (TEXT)
Confidence in load extraction:
- `high`: Single clear value extracted
- `medium`: Approximation or single value from range
- `low`: Ambiguous notation, needs human review
- `none`: No load extracted or bodyweight with no added load

## Rules

1. **NO false numeric loads.** If load is ambiguous (range, weighted notation, missing), `external_load_kg` MUST be NULL.
2. **Bodyweight ≠ zero load.** Bodyweight exercises have `is_bodyweight=true`, not `external_load_kg=0`.
3. **Range loads stay raw.** `32/40kg` → `load_raw='32/40kg'`, `external_load_kg=NULL`.
4. **Weighted notation decomposes.** `Bar Dips 2+40kg` → `external_load_kg=40.0`, `added_load_kg=40.0`, `is_bodyweight=true`.
5. **Main circuit load propagation.** When block header has `(2x20kg)`, individual exercises should inherit `external_load_kg=20.0`. If parser doesn't propagate, mark as `load_confidence='none'` and flag for parser fix.

## Current State (K002-K004)

| Category | Count | Examples | Status |
|----------|-------|----------|--------|
| Clean numeric | 16 | KB exercises with explicit load | ✅ Good |
| Bodyweight no added | 6 | chin up, pull up, ring plank, OAPU, bar dips | ✅ Good (NULL is correct) |
| Main circuit no propagation | 16 | swings, cleans, press, jerks in main blocks | ⚠️ Parser bug - NULL is honest but incomplete |
| Unknown | 1 | picks (101kg - seems wrong) | ⚠️ Needs verification |

## Volume Load Calculation (Future)

```
volume_load = external_load_kg * reps * sets

For bodyweight:
volume_load = added_load_kg * reps * sets  (if added_load_kg is not NULL)
volume_load = bodyweight_estimate * reps * sets  (if bodyweight estimate available)
volume_load = N/A  (if no reliable load data)
```

**CRITICAL:** Do NOT calculate volume load for exercises where `external_load_kg` is NULL. Those should be excluded from volume metrics or flagged as incomplete.
