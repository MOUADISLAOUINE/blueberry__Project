"""
Endpoints pour lire et modifier les seuils de décision (maturité, calibre).

À placer dans backend/routers/settings.py
"""

from fastapi import APIRouter
from pydantic import BaseModel

from src.database.db import get_settings, update_settings

router = APIRouter()


class SettingsUpdate(BaseModel):
    acceptable_maturity: list[str]
    min_caliber_mm: float
    max_caliber_mm: float


@router.get("/settings")
def read_settings():
    return get_settings()


@router.put("/settings")
def write_settings(payload: SettingsUpdate):
    update_settings(
        acceptable_maturity=payload.acceptable_maturity,
        min_caliber_mm=payload.min_caliber_mm,
        max_caliber_mm=payload.max_caliber_mm,
    )
    return get_settings()