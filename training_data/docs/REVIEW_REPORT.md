# Database Review Report

## Executive Summary

Review of training_data SQLite database, schema, and Python CLI.

---

## 1. SCHEMA ISSUES

### 1.1 Core Schema (schema.sql)

| Severity | Issue | Location | Fix |
|----------|-------|----------|-----|
| 🔴 HIGH | `datetime('now')` uses UTC, not local time | All `created_at` fields | Consider `datetime('now', 'localtime')` or document UTC usage |
| 🟡 MEDIUM | Missing `ON DELETE` for `training_sessions` FKs | `day_template_id`, `week_template_id` | Add `ON DELETE SET NULL` |
| 🟡 MEDIUM | No index on `exercises(name)` | exercises table | Add for faster lookups |
| 🟢 LOW | `BOOLEAN` in SQLite is actually INTEGER | All BOOLEAN columns | Document or use `CHECK (col IN (0, 1))` |

### 1.2 Extraction Schema (migrations/001)

| Severity | Issue | Location | Fix |
|----------|-------|----------|-----|
| 🔴 HIGH | `CHECK` constraint too restrictive for `movement_pattern` | `exercise_dictionary` | Missing 'ballistic' - FIXED |
| 🟡 MEDIUM | Missing index on `extracted_exercises(exercise_name_raw)` | migrations/001 | Add for search performance |
| 🟡 MEDIUM | No audit timestamp for updates | `extraction_decisions` | Add `updated_at` if needed |
| 🟢 LOW | JSON in TEXT columns without validation | `aliases`, `primary_muscles` | Document or add CHECK |

---

## 2. CODE ISSUES (training_cli.py)

### 2.1 Security

| Severity | Issue | Line | Fix |
|----------|-------|------|-----|
| 🟡 MEDIUM | SQL injection possible via `category` parameter | Line ~190 | Use parameterized query (already done ✓) |
| 🟡 MEDIUM | No input validation on `day_number` | Line ~120 | Add range check 1-7 |
| 🟢 LOW | Database path resolved at module load | Line ~25 | Consider lazy loading |

### 2.2 Error Handling

| Severity | Issue | Line | Fix |
|----------|-------|------|-----|
| 🟡 MEDIUM | Connection leak on exception | `get_connection()` | Use context manager |
| 🟡 MEDIUM | No rollback on failed transaction | `log()` command | Add try/except/rollback |

### 2.3 Code Smells

| Severity | Issue | Line | Fix |
|----------|-------|------|-----|
| 🟢 LOW | Hardcoded week_id = 1 in `log()` | Line ~245 | Parameterize or document |
| 🟢 LOW | Magic numbers for block_type_id | Lines ~130, ~175, ~220 | Use constants or enums |
| 🟢 LOW | Duplicated SQL patterns | Multiple | Consider query builder |

### 2.4 Type Safety

| Severity | Issue | Line | Fix |
|----------|-------|------|-----|
| 🟢 LOW | Missing return type annotations | Multiple | Add `-> None` |
| 🟢 LOW | ` Optional[str]` could be `str | None` | Line ~19 | Use modern syntax (Python 3.10+) |

---

## 3. DATA QUALITY

### 3.1 Seed Data

| Severity | Issue | Table | Fix |
|----------|-------|-------|-----|
| 🟢 LOW | `reps_per_side` not used in seed data | `block_exercise_templates` | Add for unilateral exercises |
| 🟢 LOW | No `duration_seconds` in finishers | `finisher_templates` | Add for time-based exercises |

### 3.2 Referential Integrity

| Check | Result |
|-------|--------|
| Orphaned records | ✅ PASS - No orphans found |
| FK violations | ✅ PASS - All FKs valid |
| NULL constraints | ✅ PASS - No unexpected NULLs |
| UNIQUE constraints | ✅ PASS - No duplicates |

---

## 4. TYPOGRAPHICAL ISSUES

| File | Issue | Location | Correction |
|------|-------|----------|------------|
| schema.sql | None found | - | - |
| seed_data.sql | None found | - | - |
| training_cli.py | None found | - | - |
| migrations/*.sql | None found | - | - |
| README.md | None found | - | - |

---

## 5. PERFORMANCE CONSIDERATIONS

| Area | Current | Recommendation |
|------|---------|----------------|
| Indexes | Basic | Add composite indexes for common queries |
| WAL mode | Enabled | ✅ Good for concurrent access |
| Connection | Per command | Consider connection pooling for bulk ops |
| Queries | Simple | Monitor with `EXPLAIN QUERY PLAN` |

---

## 6. RECOMMENDATIONS

### Immediate (High Priority)
1. ✅ FIXED: Add 'ballistic' to movement_pattern CHECK constraint
2. Add input validation for CLI parameters
3. Use context managers for database connections

### Short Term (Medium Priority)
4. Add missing indexes for performance
5. Document UTC vs local time handling
6. Add transaction rollback on errors

### Long Term (Low Priority)
7. Add migration tracking table
8. Implement connection pooling
9. Add query performance logging

---

## Appendix: Validation Queries

```sql
-- Check for orphans
SELECT * FROM block_exercise_templates 
WHERE day_block_template_id NOT IN (SELECT id FROM day_block_templates);

-- Verify FK integrity
PRAGMA foreign_key_check;

-- Check for duplicates
SELECT session_id, COUNT(*) 
FROM extracted_sessions 
GROUP BY session_id 
HAVING COUNT(*) > 1;
```
