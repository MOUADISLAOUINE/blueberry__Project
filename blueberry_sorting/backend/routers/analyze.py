"""
Endpoints d'analyse : image (synchrone) et vidéo (asynchrone via BackgroundTasks).
Génère aussi les fichiers annotés (image/vidéo) servis en fichiers statiques.

À placer dans backend/routers/analyze.py
"""

import tempfile
import os
import shutil

from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException

from src.inference.segmentation import load_segmentation_model, run_segmentation
from src.inference.detection import load_detection_model, run_detection
from src.fusion.fusion import match_fruits_with_defects
from src.decision.decision_engine import decide_fruit_status
from src.utils.visualization import draw_annotated_image
from src.tracking.tracker import process_video
from src.database.db import (
    save_analysis_results, create_task, update_task_status, get_task, get_settings,
)

router = APIRouter()

SEG_MODEL_PATH = "../models/model_3_maturite/weights/best.pt"
DET_MODEL_PATH = "../models/model_1_D&S/weights/best.pt"

STATIC_OUTPUTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "static", "outputs"
)
os.makedirs(STATIC_OUTPUTS_DIR, exist_ok=True)

_seg_model = load_segmentation_model(SEG_MODEL_PATH)
_det_model = load_detection_model(DET_MODEL_PATH)


@router.post("/analyze-image")
def analyze_image(file: UploadFile = File(...)):
    """
    Analyse une image, génère l'image annotée, et retourne le résultat
    ainsi que l'URL de l'image annotée.
    """
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(file.file.read())
        image_path = tmp.name

    try:
        seg_result = run_segmentation(_seg_model, image_path)
        det_result = run_detection(_det_model, image_path)

        fused = match_fruits_with_defects(
            seg_result=seg_result,
            det_result=det_result,
            det_model_names=_det_model.names,
            defect_class_name="defect",
            iou_threshold=0.5,
        )

        fruit_decisions = []  # pour l'image annotée
        fruit_records = []    # pour la base de données

        settings = get_settings()

        for fruit in fused:
            maturity_cls_id = int(seg_result.boxes.cls[fruit["fruit_index"]])
            maturity_class = _seg_model.names[maturity_cls_id]

            decision = decide_fruit_status(
                maturity_class=maturity_class,
                caliber_mm=None,
                has_defect=fruit["has_defect"],
                acceptable_maturity=settings["acceptable_maturity"],
                min_caliber_mm=settings["min_caliber_mm"],
                max_caliber_mm=settings["max_caliber_mm"],
            )

            fruit_decisions.append({
                "fruit_index": fruit["fruit_index"],
                "status": decision["status"],
            })
            fruit_records.append({
                "fruit_index": fruit["fruit_index"],
                "maturity_class": maturity_class,
                "has_defect": fruit["has_defect"],
                "caliber_mm": None,
                "status": decision["status"],
                "reasons": decision["reasons"],
            })

        session_id = save_analysis_results(
            source_type="photo",
            source_name=file.filename,
            fruit_decisions=fruit_records,
        )

        # Génère l'image annotée directement dans le dossier statique servi par l'API
        annotated_filename = f"image_{session_id}.jpg"
        annotated_path = os.path.join(STATIC_OUTPUTS_DIR, annotated_filename)
        draw_annotated_image(
            image_path=image_path,
            seg_result=seg_result,
            fruit_decisions=fruit_decisions,
            output_path=annotated_path,
        )

        return {
            "session_id": session_id,
            "fruits": fruit_records,
            "image_url": f"/static/outputs/{annotated_filename}",
        }

    finally:
        os.remove(image_path)


def _run_video_analysis_task(task_id: int, video_path: str):
    """Traite une vidéo en arrière-plan et sauvegarde la vidéo annotée en statique."""
    tmp_output_path = video_path.replace(".mp4", "_annotated.mp4")
    try:
        update_task_status(task_id, status="processing")

        settings = get_settings()

        results, _ = process_video(
            video_path=video_path,
            seg_model=_seg_model,
            det_model=_det_model,
            output_video_path=tmp_output_path,
            defect_class_name="defect",
            iou_threshold=0.5,
            acceptable_maturity=settings["acceptable_maturity"],
            min_caliber_mm=settings["min_caliber_mm"],
            max_caliber_mm=settings["max_caliber_mm"],
        )

        fruit_records = [
            {
                "fruit_index": r["track_id"],
                "maturity_class": r["maturity_class"],
                "has_defect": r["has_defect"],
                "caliber_mm": None,
                "status": r["status"],
                "reasons": r["reasons"],
            }
            for r in results
        ]

        session_id = save_analysis_results(
            source_type="video",
            source_name=os.path.basename(video_path),
            fruit_decisions=fruit_records,
        )

        # Déplace la vidéo annotée vers le dossier statique servi par l'API
        annotated_filename = f"video_{session_id}.mp4"
        final_path = os.path.join(STATIC_OUTPUTS_DIR, annotated_filename)
        shutil.move(tmp_output_path, final_path)

        update_task_status(task_id, status="done", result_session_id=session_id)

    except Exception as e:
        update_task_status(task_id, status="error", error_message=str(e))
    finally:
        if os.path.exists(video_path):
            os.remove(video_path)


@router.post("/analyze-video")
def analyze_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        tmp.write(file.file.read())
        video_path = tmp.name

    task_id = create_task(task_type="video")
    background_tasks.add_task(_run_video_analysis_task, task_id, video_path)

    return {"task_id": task_id, "status": "pending"}


@router.get("/task-status/{task_id}")
def task_status(task_id: int):
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Tâche introuvable")

    # Ajoute l'URL de la vidéo annotée si la tâche est terminée
    if task["status"] == "done" and task["result_session_id"] is not None:
        task["video_url"] = f"/static/outputs/video_{task['result_session_id']}.mp4"

    return task