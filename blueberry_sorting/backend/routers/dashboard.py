"""
Endpoints pour récupérer les statistiques du dashboard et exporter les données.

À placer dans backend/routers/dashboard.py
"""

import csv
import io

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from src.database.db import get_all_fruit_records

router = APIRouter()


@router.get("/dashboard-stats")
def dashboard_stats():
    """
    Retourne tous les enregistrements de fruits (avec infos de session),
    pour que le frontend calcule et affiche les statistiques et graphiques.
    """
    records = get_all_fruit_records()

    # Convertit les dates en texte (JSON ne supporte pas les objets datetime directement)
    for r in records:
        if r.get("created_at"):
            r["created_at"] = r["created_at"].isoformat()

    return {"records": records}


@router.get("/export-csv")
def export_csv():
    """
    Génère un CSV de tous les fruits analysés et le renvoie en téléchargement direct.
    """
    records = get_all_fruit_records()

    output = io.StringIO()
    writer = csv.writer(output)

    # En-têtes
    writer.writerow([
        "session_id", "date", "source_type", "source_name",
        "fruit_index", "maturity_class", "has_defect",
        "caliber_mm", "status", "reasons",
    ])

    for r in records:
        writer.writerow([
            r["session_id"],
            r["created_at"].isoformat() if r["created_at"] else "",
            r["source_type"],
            r["source_name"],
            r["fruit_index"],
            r["maturity_class"],
            r["has_defect"],
            r["caliber_mm"],
            r["status"],
            r["reasons"],
        ])

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=analyses_myrtilles.csv"},
    )