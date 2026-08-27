"""
Script de test complet du pipeline :
segmentation -> détection -> fusion -> décision -> image annotée -> sauvegarde MySQL.

À placer à la racine du projet (blueberry_sorting/test_decision.py)
Lancer avec : python test_decision.py
"""

from src.inference.segmentation import load_segmentation_model, run_segmentation
from src.inference.detection import load_detection_model, run_detection
from src.fusion.fusion import match_fruits_with_defects
from src.decision.decision_engine import decide_fruit_status
from src.utils.visualization import draw_annotated_image
from src.database.db import save_analysis_results

# --- À adapter selon tes fichiers ---
SEG_MODEL_PATH = "../models/model_2_maturite/weights/best.pt"
DET_MODEL_PATH = "../models/model_1_D&S/weights/best.pt"
TEST_IMAGE = "../data/test/M5.webp" 
OUTPUT_IMAGE = "data/test/output_decision.jpg"


def main():
    seg_model = load_segmentation_model(SEG_MODEL_PATH)
    det_model = load_detection_model(DET_MODEL_PATH)

    seg_result = run_segmentation(seg_model, TEST_IMAGE)
    det_result = run_detection(det_model, TEST_IMAGE)

    fused = match_fruits_with_defects(
        seg_result=seg_result,
        det_result=det_result,
        det_model_names=det_model.names,
        defect_class_name="defect",
        iou_threshold=0.5,
    )

    print("--- Décision finale par fruit ---\n")

    fruit_decisions = []       # pour l'image annotée
    fruit_records = []         # pour la base de données (contient plus de détails)

    for fruit in fused:
        maturity_cls_id = int(seg_result.boxes.cls[fruit["fruit_index"]])
        maturity_class = seg_model.names[maturity_cls_id]

        caliber_mm = None  # calibrage pas encore actif

        decision = decide_fruit_status(
            maturity_class=maturity_class,
            caliber_mm=caliber_mm,
            has_defect=fruit["has_defect"],
        )

        print(f"Fruit {fruit['fruit_index']} :")
        print(f"  Maturité      : {maturity_class}")
        print(f"  Statut défaut : {fruit['has_defect']}")
        print(f"  >> DÉCISION   : {decision['status']}")
        if decision["reasons"]:
            for reason in decision["reasons"]:
                print(f"     - {reason}")
        print()

        fruit_decisions.append({
            "fruit_index": fruit["fruit_index"],
            "status": decision["status"],
        })

        fruit_records.append({
            "fruit_index": fruit["fruit_index"],
            "maturity_class": maturity_class,
            "has_defect": fruit["has_defect"],
            "caliber_mm": caliber_mm,
            "status": decision["status"],
            "reasons": decision["reasons"],
        })

    # Génère l'image annotée avec ID + statut par fruit
    saved_path = draw_annotated_image(
        image_path=TEST_IMAGE,
        seg_result=seg_result,
        fruit_decisions=fruit_decisions,
        output_path=OUTPUT_IMAGE,
    )
    print(f"Image annotée sauvegardée : {saved_path}")

    # Enregistre la session + tous les fruits dans MySQL
    session_id = save_analysis_results(
        source_type="photo",
        source_name=TEST_IMAGE,
        fruit_decisions=fruit_records,
    )
    print(f"Résultats enregistrés dans MySQL — session_id = {session_id}")


if __name__ == "__main__":
    main()