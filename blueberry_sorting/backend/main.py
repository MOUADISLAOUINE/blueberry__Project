"""
Point d'entrée de l'API FastAPI.

À placer dans backend/main.py
Lancer avec : uvicorn backend.main:app --reload
(à exécuter depuis la racine du projet blueberry_sorting/)
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.routers import analyze, dashboard, settings

app = FastAPI(title="Blueberry Sorting API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sert les images/vidéos annotées générées par le backend, accessibles
# depuis le frontend via des URLs du type http://localhost:8000/static/outputs/...
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(os.path.join(STATIC_DIR, "outputs"), exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.include_router(analyze.router, prefix="/api", tags=["analyze"])
app.include_router(dashboard.router, prefix="/api", tags=["dashboard"])
app.include_router(settings.router, prefix="/api", tags=["settings"])


@app.get("/api/health")
def health_check():
    return {"status": "ok"}