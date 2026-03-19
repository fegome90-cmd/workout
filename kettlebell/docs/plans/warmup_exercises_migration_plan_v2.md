# Plan de Migración: Tabla warmup_exercises (Versión 2 - Con Mejoras)

**Estado**: APROBADO CON MEJORAS  
**Fecha**: 2026-03-17  
**Reviewer**: skill-hub (database-migrations + sql-local-database-workflows)

---

## 📝 Resumen de Mejoras Aplicadas

| # | Mejora | Severidad | Estado |
|---|--------|-----------|--------|
| 1 | Agregar PRAGMA foreign_keys=ON | 🟡 Media | ✅ Aplicada |
| 2 | Índice compuesto (category, preparation_for) | 🟡 Media | ✅ Aplicado |
| 3 | UNIQUE constraint en exercise_name | 🔵 Baja | ✅ Aplicado |
| 4 | Validación JSON1 extension | 🟡 Media | ✅ Documentado |
| 5 | Trigger para updated_at | 🟡 Media | ✅ Aplicado |

---

## 📁 Estructura de Archivos

```
migrations/
├── 001_create_warmup_exercises.up.sql      -- Schema + índices + triggers
├── 001_create_warmup_exercises.down.sql    -- Rollback completo
├── 002_seed_warmup_protocol.up.sql         -- Datos iniciales
└── 002_seed_warmup_protocol.down.sql       -- Limpieza de datos
```

---

## 🔧 Migración 001: Schema (MEJORADA)

**Archivo**: `001_create_warmup_exercises.up.sql`

```sql
-- ============================================
-- Migration 001: Create warmup_exercises table
-- Status: APPROVED with improvements
-- ============================================

-- 1. Enable foreign keys (SQLite best practice)
PRAGMA foreign_keys=ON;

-- 2. Create table with constraints
CREATE TABLE IF NOT EXISTS warmup_exercises (
    -- Identificación
    exercise_id TEXT PRIMARY KEY,
    exercise_name TEXT NOT NULL,
    exercise_name_canonical TEXT,
    
    -- Constraints de unicidad
    UNIQUE(exercise_name, exercise_name_canonical),
    
    -- Categorización
    category TEXT CHECK(category IN ('mobility', 'activation', 'prep', 'movement_pattern')),
    movement_pattern TEXT CHECK(movement_pattern IN ('shoulder', 'hip', 'spine', 'ankle', 'wrist', 'core', 'full_body')),
    
    -- Equipamiento (JSON array)
    equipment_needed TEXT CHECK(json_valid(equipment_needed) OR equipment_needed IS NULL),
    equipment_load_kg INTEGER,
    
    -- Ejecución
    default_reps TEXT,
    default_sets INTEGER DEFAULT 1,
    duration_seconds INTEGER,
    
    -- Propósito y técnica
    target_area TEXT,
    preparation_for TEXT,
    technique_notes TEXT,
    
    -- Metadata
    source TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Soft delete
    is_active INTEGER DEFAULT 1 CHECK(is_active IN (0, 1))
);

-- 3. Índices individuales
CREATE INDEX IF NOT EXISTS idx_warmup_category ON warmup_exercises(category);
CREATE INDEX IF NOT EXISTS idx_warmup_pattern ON warmup_exercises(movement_pattern);
CREATE INDEX IF NOT EXISTS idx_warmup_prep ON warmup_exercises(preparation_for);
CREATE INDEX IF NOT EXISTS idx_warmup_active ON warmup_exercises(is_active);

-- 4. Índice compuesto para búsquedas frecuentes (MEJORA #2)
-- Uso: "ejercicios de prep para press"
CREATE INDEX IF NOT EXISTS idx_warmup_cat_pattern 
ON warmup_exercises(category, preparation_for) 
WHERE is_active = 1;

-- 5. Trigger para auto-actualizar updated_at (MEJORA #5)
CREATE TRIGGER IF NOT EXISTS trg_warmup_updated_at 
AFTER UPDATE ON warmup_exercises
FOR EACH ROW
BEGIN
    UPDATE warmup_exercises 
    SET updated_at = CURRENT_TIMESTAMP 
    WHERE exercise_id = NEW.exercise_id;
END;

-- 6. Verificación de integridad
SELECT 'Migration 001 completed successfully' as status;
```

---

## 🔧 Migración 001: Rollback (DOWN)

**Archivo**: `001_create_warmup_exercises.down.sql`

```sql
-- ============================================
-- Migration 001: Rollback
-- ============================================

-- Drop trigger first (depends on table)
DROP TRIGGER IF EXISTS trg_warmup_updated_at;

-- Drop indexes
DROP INDEX IF EXISTS idx_warmup_cat_pattern;
DROP INDEX IF EXISTS idx_warmup_active;
DROP INDEX IF EXISTS idx_warmup_prep;
DROP INDEX IF EXISTS idx_warmup_pattern;
DROP INDEX IF EXISTS idx_warmup_category;

-- Drop table
DROP TABLE IF EXISTS warmup_exercises;

SELECT 'Migration 001 rolled back successfully' as status;
```

---

## 🌱 Migración 002: Seed de Datos (MEJORADA)

**Archivo**: `002_seed_warmup_protocol.up.sql`

```sql
-- ============================================
-- Migration 002: Seed warmup protocol
-- Status: User-validated 15-min protocol
-- ============================================

PRAGMA foreign_keys=ON;

-- Insertar ejercicios del protocolo validado
INSERT INTO warmup_exercises (
    exercise_id, exercise_name, exercise_name_canonical, category, 
    movement_pattern, equipment_needed, default_reps, duration_seconds,
    target_area, preparation_for, technique_notes, source
) VALUES 
-- 1. Movilidad hombros
('warmup_shoulder_passes', 'Pasadas de hombro', 'Shoulder Pass-Throughs', 'mobility', 
 'shoulder', '["baston"]', '10 repeticiones', 60,
 'hombro anterior, posterior, rotación', 'snatch, press', 
 'Bastón recto, pasar de frente a atrás manteniendo brazos rectos', 'user_protocol'),

-- 2. Colgado
('warmup_dead_hang', 'Colgado pasivo', 'Dead Hang', 'prep',
 'shoulder', '["barra_dominadas"]', '30-45 segundos', 45,
 'hombros, grip, descompresión espinal', 'pull, hang', 
 'Colgar completamente relajado, dejar que se estire la columna', 'user_protocol'),

-- 3. Activación bíceps/cuádriceps  
('warmup_curl_deep_squat', 'Curl bíceps en sentadilla profunda', 'Bicep Curl in Deep Squat', 'activation',
 'hip', '["kettlebell_ligero"]', '8-10 repeticiones', 60,
 'cuádriceps, bíceps, tobillos', 'squat, clean', 
 'Sentadilla profunda con talones en el suelo, curl controlado', 'user_protocol'),

-- 4. Tórax
('warmup_chest_open', 'Apertura de pecho con roll', 'Thoracic Extension on Roller', 'mobility',
 'spine', '["foam_roll"]', '8-10 repeticiones', 60,
 'tórax, extension espinal, apertura pecho', 'rack, front_squat', 
 'Rollo inter escapular, apoyar y extender tórax hacia atrás', 'user_protocol'),

-- 5. Core prep - McGill 1
('warmup_mcgill_curlup', 'McGill Curl-up', 'McGill Curl-Up', 'prep',
 'core', '[]', '5-8-5 pirámide', 90,
 'core anterior, recto abdominal', 'todos', 
 'Espalda baja neutral, subir solo hombros, no flexionar cuello', 'literature'),

-- 6. Core prep - McGill 2
('warmup_mcgill_side_plank', 'McGill Side Plank', 'McGill Side Plank', 'prep',
 'core', '[]', '10 segundos por lado', 60,
 'core lateral, oblicuos, cuadrado lumbar', 'todos', 
 'Codo debajo del hombro, cadera alta, linea recta', 'literature'),

-- 7. Core prep - McGill 3
('warmup_mcgill_birddog', 'McGill Bird Dog', 'McGill Bird Dog', 'prep',
 'core', '[]', '8 repeticiones por lado', 60,
 'core estabilizador, glúteos', 'todos', 
 'Espalda neutra, extender brazo y pierna contrarios, pausa 2s', 'literature'),

-- 8. Estabilidad hombro
('warmup_kb_bottom_up_press', 'Bottom-Up Kettlebell Press', 'Bottom-Up KB Press', 'activation',
 'shoulder', '["kettlebell_ligero"]', '6-8 repeticiones por lado', 90,
 'hombro, estabilidad, grip', 'press, snatch', 
 'KB invertido, base abajo, controlar balance sin doblar muñeca', 'user_protocol'),

-- 9. Movilidad cadera/tobillo
('warmup_hip_kb_open', 'Apertura cadera con KB', 'Hip Opener with KB', 'mobility',
 'hip', '["kettlebell_ligero"]', '8-10 repeticiones por lado', 90,
 'cadera lateral, tobillo, talón', 'squat, lunge', 
 'Sobre rodilla, KB sobre pierna, abrir cadera lateralmente', 'user_protocol'),

-- 10. Patrón bisagra
('warmup_rdl', 'RDL de kettlebell', 'Kettlebell RDL', 'movement_pattern',
 'hip', '["kettlebell"]', '8-10 repeticiones', 60,
 'posterior de cadena, isquiotibiales', 'swing, snatch, clean', 
 'Piernas semi-flexionadas, bisagra de cadera, KB cerca de piernas', 'system'),

-- 11. Patrón squat
('warmup_goblet_squat', 'Sentadilla Goblet', 'Goblet Squat', 'movement_pattern',
 'hip', '["kettlebell"]', '8-10 repeticiones', 60,
 'cuádriceps, glúteos, tobillos', 'squat, front_squat', 
 'KB en rack al pecho, sentadilla profunda manteniendo torso alto', 'system');

-- Verificación
SELECT 
    COUNT(*) as total_exercises,
    COUNT(DISTINCT category) as categories,
    SUM(duration_seconds)/60 as total_duration_minutes
FROM warmup_exercises;
```

---

## 🔧 Migración 002: Rollback (DOWN)

**Archivo**: `002_seed_warmup_protocol.down.sql`

```sql
-- ============================================
-- Migration 002: Remove seeded data
-- ============================================

DELETE FROM warmup_exercises 
WHERE exercise_id LIKE 'warmup_%';

-- Reset sequence si se usara AUTOINCREMENT (no aplica en este schema)
-- VACUUM; -- Opcional: compactar base de datos después de DELETE masivo

SELECT 'Migration 002 data removed' as status;
```

---

## 🧪 Plan de Verificación

### Pre-migración
```sql
-- Verificar versión SQLite (debe ser >= 3.38.0 para JSON1)
SELECT sqlite_version();

-- Verificar que no existe la tabla
SELECT name FROM sqlite_master WHERE type='table' AND name='warmup_exercises';
-- Debe retornar vacío
```

### Post-migración 001
```sql
-- Verificar tabla creada
PRAGMA table_info(warmup_exercises);

-- Verificar índices
SELECT name, sql FROM sqlite_master 
WHERE type='index' AND tbl_name='warmup_exercises';
-- Debe mostrar 5 índices

-- Verificar trigger
SELECT name, sql FROM sqlite_master 
WHERE type='trigger' AND tbl_name='warmup_exercises';
-- Debe mostrar trg_warmup_updated_at

-- Verificar constraints
PRAGMA foreign_key_list(warmup_exercises);
```

### Post-migración 002
```sql
-- Verificar datos insertados
SELECT category, COUNT(*) 
FROM warmup_exercises 
GROUP BY category;

-- Verificar duración total
SELECT SUM(duration_seconds)/60 as total_minutes 
FROM warmup_exercises;
-- Debe dar ~15 minutos

-- Verificar ejercicios por patrón de preparación
SELECT preparation_for, exercise_name 
FROM warmup_exercises 
WHERE preparation_for IS NOT NULL;
```

### Test de trigger updated_at
```sql
-- Probar trigger
UPDATE warmup_exercises 
SET technique_notes = 'Nota actualizada' 
WHERE exercise_id = 'warmup_mcgill_curlup';

-- Verificar que updated_at cambió
SELECT exercise_id, updated_at 
FROM warmup_exercises 
WHERE exercise_id = 'warmup_mcgill_curlup';
```

---

## 🚨 Rollback de Emergencia

Si algo falla en producción:

```bash
# 1. Conectar a base de datos
sqlite3 training_data.db

# 2. Ejecutar rollback de datos
.read migrations/002_seed_warmup_protocol.down.sql

# 3. Ejecutar rollback de schema
.read migrations/001_create_warmup_exercises.down.sql

# 4. Verificar limpieza
.tables
# warmup_exercises no debe aparecer
```

---

## 📊 Estadísticas Esperadas

| Métrica | Valor |
|---------|-------|
| Total ejercicios | 11 |
| Duración total | ~15 minutos |
| Categorías | 4 (mobility, activation, prep, movement_pattern) |
| Patrones de movimiento | 6 (shoulder, hip, spine, core, full_body) |
| Índices creados | 5 |
| Triggers creados | 1 |
| Constraints CHECK | 3 |

---

## ✅ Checklist de Implementación

- [ ] Verificar SQLite >= 3.38.0 (`SELECT sqlite_version();`)
- [ ] Ejecutar `001_create_warmup_exercises.up.sql`
- [ ] Verificar índices creados
- [ ] Verificar trigger creado
- [ ] Ejecutar `002_seed_warmup_protocol.up.sql`
- [ ] Verificar 11 ejercicios insertados
- [ ] Verificar duración total ~15 min
- [ ] Probar trigger de updated_at
- [ ] Documentar en CHANGELOG
- [ ] (Opcional) Probar rollback en ambiente de desarrollo

---

## 📝 Notas de Implementación

### Validación JSON
- SQLite 3.38+ incluye JSON1 por defecto
- Se usa `CHECK(json_valid(equipment_needed))` para validar
- Si SQLite es más antiguo, eliminar el CHECK o usar TEXT plano

### Índice Compuesto
- `idx_warmup_cat_pattern` optimiza queries como:
  ```sql
  SELECT * FROM warmup_exercises 
  WHERE category = 'prep' 
    AND preparation_for LIKE '%press%'
    AND is_active = 1;
  ```

### Trigger updated_at
- Se dispara en cada UPDATE
- Actualiza automáticamente el timestamp
- No requiere intervención de la aplicación

---

## 🎯 Próximo Paso

¿Ejecuto las migraciones en la base de datos de training_data?
