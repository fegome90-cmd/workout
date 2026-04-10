"""Kettlebell Training API — main application entry point."""

from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from scripts.api.routes import workouts

app = FastAPI(
    title="Kettlebell Training API",
    description="API for kettlebell training sessions and data",
    version="1.0.0",
)

# CORS — allow the Vite frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5000", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workouts.router, prefix="/api/workouts", tags=["workouts"])


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# Dev: uv run uvicorn scripts.api.main:app --reload --host 127.0.0.1 --port 8000
