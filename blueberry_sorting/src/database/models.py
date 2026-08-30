"""
Modèles SQLAlchemy : tables sessions et fruits.

À placer dans src/database/models.py
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    source_type = Column(String(20))   # "photo", "video", "webcam"
    source_name = Column(String(255), nullable=True)

    # Permet d'accéder facilement à tous les fruits d'une session : session.fruits
    fruits = relationship("Fruit", back_populates="session")


class Fruit(Base):
    __tablename__ = "fruits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)

    fruit_index = Column(Integer)          # ID du fruit dans cette session
    maturity_class = Column(String(20))    # Immature / Mature / semi-mature
    has_defect = Column(Boolean, nullable=True)  # None = non déterminé
    caliber_mm = Column(Float, nullable=True)     # None si calibrage pas actif
    status = Column(String(30))            # Accepté / Rejeté / Détection incomplète
    reasons = Column(String(500), nullable=True)  # raisons séparées par " | "

    session = relationship("Session", back_populates="fruits")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    status = Column(String(20), default="pending")  # pending / processing / done / error
    task_type = Column(String(20))  # "video" (pour l'instant)
    result_session_id = Column(Integer, nullable=True)  # rempli une fois terminé
    error_message = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Settings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # Une seule ligne existe en pratique (id=1) -- stocke les critères de décision actuels
    acceptable_maturity = Column(String(200), default="Mature")  # classes séparées par ","
    min_caliber_mm = Column(Float, default=10.0)
    max_caliber_mm = Column(Float, default=18.0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)