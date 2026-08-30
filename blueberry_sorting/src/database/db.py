"""
Connexion à MySQL et fonctions pour enregistrer les résultats d'une analyse.

À placer dans src/database/db.py
"""

import sys
import os

# Ajoute la racine du projet au chemin de recherche Python, pour que les
# imports "src.xxx" fonctionnent même si ce fichier est lancé directement
# (ex: python src/database/db.py), peu importe le dossier courant.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.database.models import Base, Session, Fruit, Task, Settings

# --- À adapter avec tes identifiants MySQL ---
DB_USER = "root"
DB_PASSWORD = "        "
DB_HOST = "localhost"
DB_PORT = "3306"
DB_NAME = "blueberry_sorting"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """Crée les tables si elles n'existent pas encore. À appeler une fois au démarrage."""
    Base.metadata.create_all(engine)


def save_analysis_results(source_type, source_name, fruit_decisions):
    """
    Enregistre une session d'analyse complète et tous ses fruits.

    Paramètres :
      - source_type : "photo", "video" ou "webcam"
      - source_name : nom du fichier ou identifiant (peut être None)
      - fruit_decisions : liste de dicts, un par fruit, avec les clés :
          fruit_index, maturity_class, has_defect, caliber_mm, status, reasons (liste)

    Retourne l'id de la session créée.
    """
    db = SessionLocal()
    try:
        new_session = Session(source_type=source_type, source_name=source_name)
        db.add(new_session)
        db.flush()  # récupère new_session.id avant le commit final

        for fruit in fruit_decisions:
            reasons_text = " | ".join(fruit.get("reasons", []))
            db_fruit = Fruit(
                session_id=new_session.id,
                fruit_index=fruit["fruit_index"],
                maturity_class=fruit["maturity_class"],
                has_defect=fruit["has_defect"],
                caliber_mm=fruit.get("caliber_mm"),
                status=fruit["status"],
                reasons=reasons_text,
            )
            db.add(db_fruit)

        db.commit()
        return new_session.id
    finally:
        db.close()


def get_all_fruit_records():
    """
    Récupère tous les fruits enregistrés, avec les infos de leur session
    parente jointes (date, type de source).

    Retourne une liste de dictionnaires, un par fruit.
    """
    db = SessionLocal()
    try:
        results = (
            db.query(Fruit, Session)
            .join(Session, Fruit.session_id == Session.id)
            .all()
        )

        records = []
        for fruit, session in results:
            records.append({
                "session_id": session.id,
                "created_at": session.created_at,
                "source_type": session.source_type,
                "source_name": session.source_name,
                "fruit_index": fruit.fruit_index,
                "maturity_class": fruit.maturity_class,
                "has_defect": fruit.has_defect,
                "caliber_mm": fruit.caliber_mm,
                "status": fruit.status,
                "reasons": fruit.reasons,
            })
        return records
    finally:
        db.close()


def create_task(task_type="video"):
    """Crée une nouvelle tâche avec le statut 'pending'. Retourne son id."""
    db = SessionLocal()
    try:
        task = Task(status="pending", task_type=task_type)
        db.add(task)
        db.commit()
        db.refresh(task)
        return task.id
    finally:
        db.close()


def update_task_status(task_id, status, result_session_id=None, error_message=None):
    """Met à jour le statut d'une tâche (pending / processing / done / error)."""
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            task.status = status
            if result_session_id is not None:
                task.result_session_id = result_session_id
            if error_message is not None:
                task.error_message = error_message
            db.commit()
    finally:
        db.close()


def get_task(task_id):
    """Récupère l'état actuel d'une tâche."""
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task is None:
            return None
        return {
            "id": task.id,
            "status": task.status,
            "task_type": task.task_type,
            "result_session_id": task.result_session_id,
            "error_message": task.error_message,
        }
    finally:
        db.close()


def get_settings():
    """
    Récupère les réglages actuels (crée une ligne par défaut si aucune n'existe).
    Retourne un dict : {acceptable_maturity: [...], min_caliber_mm, max_caliber_mm}
    """
    db = SessionLocal()
    try:
        settings = db.query(Settings).first()
        if settings is None:
            settings = Settings()  # utilise les valeurs par défaut du modèle
            db.add(settings)
            db.commit()
            db.refresh(settings)

        return {
            "acceptable_maturity": settings.acceptable_maturity.split(","),
            "min_caliber_mm": settings.min_caliber_mm,
            "max_caliber_mm": settings.max_caliber_mm,
        }
    finally:
        db.close()


def update_settings(acceptable_maturity, min_caliber_mm, max_caliber_mm):
    """
    Met à jour les réglages (crée la ligne si elle n'existe pas encore).
    acceptable_maturity : liste de classes, ex. ["Mature"]
    """
    db = SessionLocal()
    try:
        settings = db.query(Settings).first()
        if settings is None:
            settings = Settings()
            db.add(settings)

        settings.acceptable_maturity = ",".join(acceptable_maturity)
        settings.min_caliber_mm = min_caliber_mm
        settings.max_caliber_mm = max_caliber_mm
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    # Permet de lancer directement : python src/database/db.py
    # pour créer les tables sans avoir besoin d'un fichier séparé.
    init_db()
    print("Tables créées avec succès dans MySQL.")