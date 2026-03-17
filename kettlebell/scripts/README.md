# Reddit Workout Data Pipeline

Sistema ETL (Extract, Transform, Load) para importar datos de entrenamientos de kettlebell desde Reddit.

## Arquitectura

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Reddit Scraper │────▶│  Post Parser    │────▶│  SQLite DB      │
│  (Node.js)      │     │  (Python)       │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
                                                ┌─────────────────┐
                                                │  JSON Export    │
                                                │  (React)        │
                                                └─────────────────┘
```

## Componentes

### 1. Reddit Scraper (`scraper/`)

Extrae posts del perfil de Reddit usando Puppeteer y Chrome DevTools Protocol.

```bash
# Iniciar Chrome con remote debugging
~/.agents/skills/pi-skills/browser-tools/browser-start.js --profile

# Scrapear perfil
cd scraper && node scrape-profile.js --url https://www.reddit.com/u/ImportantDig1191/

# Scrapear post individual
node scrape-post.js --url https://www.reddit.com/r/kettlebell/comments/xyz123
```

**Características:**
- Rate limiting con jitter (2-3s entre requests)
- Cache de URLs procesadas
- User-Agent identificable

### 2. Parser (`parser/`)

Parsea texto de posts a estructuras de datos normalizadas.

**Módulos:**
- `load_parser.py`: Parsea cargas ("20kg", "2x20kg", "+40kg")
- `exercise_normalizer.py`: Mapea nombres a formas canónicas
- `volume_calculator.py`: Calcula volume load según fórmulas
- `post_parser.py`: Parser principal de posts

### 3. Database (`db/`)

SQLite con WAL mode para concurrencia.

**Tablas:**
- `session_summary`: Resumen por sesión (día)
- `block_summary`: Resumen por bloque (main, accessory, finisher)
- `exercise_detail`: Detalle de cada ejercicio

**Features:**
- Transacciones atómicas con rollback automático
- Foreign keys habilitadas
- SHA-256 para generación de IDs

### 4. Pipeline (`pipeline.py`)

Orquesta el flujo completo: scraper → parser → SQLite → JSON.

```bash
# Pipeline completo
python scripts/pipeline.py --raw-posts scripts/data/raw-posts.json

# Dry run (no escribe a DB)
python scripts/pipeline.py --dry-run

# Solo posts nuevos (incremental)
python scripts/pipeline.py --incremental

# Exportar a JSON para React
python scripts/pipeline.py --export-json --output src/data/sessions.json
```

## Uso Rápido

```bash
# 1. Scrapear posts
cd scripts/scraper && node scrape-profile.js

# 2. Procesar y guardar en DB
cd ../.. && PYTHONPATH=. python3 scripts/pipeline.py

# 3. Exportar a JSON
PYTHONPATH=. python3 scripts/pipeline.py --export-json
```

## Tests

```bash
# Todos los tests
PYTHONPATH=. python3 -m pytest scripts/tests/ -v

# Tests específicos
PYTHONPATH=. python3 -m pytest scripts/tests/test_schema.py -v
PYTHONPATH=. python3 -m pytest scripts/tests/test_parser.py -v
PYTHONPATH=. python3 -m pytest scripts/tests/test_crud.py -v
```

## Estructura de Archivos

```
scripts/
├── db/
│   ├── __init__.py
│   ├── schema.py          # CREATE TABLE statements
│   ├── connection.py      # Conexión con WAL mode
│   └── crud.py            # Operaciones CRUD
├── parser/
│   ├── __init__.py
│   ├── load_parser.py     # Parseo de cargas
│   ├── exercise_normalizer.py  # Normalización de ejercicios
│   ├── volume_calculator.py    # Cálculo de volume load
│   └── post_parser.py     # Parser principal
├── scraper/
│   ├── package.json
│   ├── scrape-profile.js  # Scraper de perfil
│   └── scrape-post.js     # Scraper de post individual
├── tests/
│   ├── test_schema.py     # Tests de schema
│   ├── test_parser.py     # Tests de parser
│   └── test_crud.py       # Tests de CRUD
├── pipeline.py            # Orquestador
└── .env.example           # Variables de entorno
```

## Fórmulas de Volume Load

```
external_load_per_rep_kg = suma de implementos externos
volume_load_external_kg = external_load_per_rep_kg × total_reps_num
system_load_per_rep_kg = bodyweight_load_kg_raw + external_load_per_rep_kg
volume_load_system_kg = system_load_per_rep_kg × total_reps_num
```

## Variables de Entorno

Copiar `.env.example` a `.env`:

```bash
REDDIT_PROFILE_URL=https://www.reddit.com/u/ImportantDig1191/
WORKOUT_DB_PATH=data/workouts.db
DRY_RUN=false
INCREMENTAL=true
```

## Dependencias

**Python:**
```bash
pip install python-dotenv tenacity pydantic pytest pytest-cov
```

**Node.js:**
```bash
cd scripts/scraper && npm install
```

## Notas de Seguridad

- MD5 reemplazado por SHA-256 para generación de IDs
- Transacciones atómicas con rollback automático
- Rate limiting para evitar bloqueos de Reddit
- No se almacenan credenciales en el código

## Troubleshooting

**Error: "database is locked"**
- WAL mode está habilitado por defecto
- Verificar que no hay otra conexión abierta

**Error: "Chrome not found"**
- Iniciar Chrome con: `browser-start.js --profile`
- Verificar que Chrome está en el PATH

**Posts no se parsean correctamente**
- Revisar logs de warning en `post_parser.py`
- El formato de fecha puede ser ambiguo

## Mejoras Futuras

- [ ] API REST para consultar datos
- [ ] Health check endpoint
- [ ] Métricas de pipeline (tiempo, posts procesados)
- [ ] Soporte para OCR en imágenes
- [ ] Caché de posts parseados
