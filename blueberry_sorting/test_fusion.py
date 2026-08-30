"""
Script de test : vérifie la fusion (association fruit <-> défaut) sur une image.

À placer à la racine du projet (blueberry_sorting/test_fusion.py)
Lancer avec : python test_fusion.py
"""

from src.inference.segmentation import load_segmentation_model, run_segmentation
from src.inference.detection import load_detection_model, run_detection
from src.fusion.fusion import match_fruits_with_defects

# --- À adapter selon tes fichiers ---
SEG_MODEL_PATH = "../models/model_3_maturite/weights/best.pt"
DET_MODEL_PATH = "../models/model_1_D&S/weights/best.pt"
TEST_IMAGE = "../data/test/M5.webp"  # remplace par le nom réel


def main():
    seg_model = load_segmentation_model(SEG_MODEL_PATH)
    det_model = load_detection_model(DET_MODEL_PATH)

    seg_result = run_segmentation(seg_model, TEST_IMAGE)
    det_result = run_detection(det_model, TEST_IMAGE)

    print(f"Fruits détectés (maturité) : {len(seg_result.boxes)}")
    print(f"Fruits détectés (défauts)  : {len(det_result.boxes)}")

    fused = match_fruits_with_defects(
        seg_result=seg_result,
        det_result=det_result,
        det_model_names=det_model.names,
        defect_class_name="defect",
        iou_threshold=0.5,
    )

    print("\n--- Résultat de la fusion ---")
    for fruit in fused:
        maturity_cls_id = int(seg_result.boxes.cls[fruit["fruit_index"]])
        maturity_name = seg_model.names[maturity_cls_id]

        if fruit["has_defect"] is None:
            defect_status = "AUCUNE CORRESPONDANCE (à vérifier)"
        elif fruit["has_defect"]:
            defect_status = f"DEFECT (conf={fruit['defect_confidence']:.2f})"
        else:
            defect_status = f"healthy (conf={fruit['defect_confidence']:.2f})"

        print(
            f"Fruit {fruit['fruit_index']}: "
            f"maturité={maturity_name} | "
            f"défaut={defect_status} | "
            f"IoU={fruit['iou_score']}"
        )


if __name__ == "__main__":
    main()