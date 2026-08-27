"""
Script de test : vérifie que les deux modèles se chargent correctement
et produisent une sortie exploitable sur une image de test.

À placer à la racine du projet (blueberry_sorting/test_models.py)
Lancer avec : python test_models.py
"""

from src.inference.segmentation import load_segmentation_model, run_segmentation
from src.inference.detection import load_detection_model, run_detection

# --- À adapter selon tes fichiers ---
SEG_MODEL_PATH = "../models/model_3_maturite/weights/best.pt"
DET_MODEL_PATH = "../models/model_1_D&S/weights/best.pt"
TEST_IMAGE = "../data/test/M5.webp"  # remplace par le nom réel


def main():
    print("Chargement du modèle de segmentation...")
    seg_model = load_segmentation_model(SEG_MODEL_PATH)
    print("OK - classes disponibles :", seg_model.names)

    print("\nChargement du modèle de détection...")
    det_model = load_detection_model(DET_MODEL_PATH)
    print("OK - classes disponibles :", det_model.names)

    # --- Test du modèle de segmentation ---
    print("\n--- Test segmentation (maturité) ---")
    seg_result = run_segmentation(seg_model, TEST_IMAGE)

    if seg_result.masks is not None:
        print(f"{len(seg_result.masks)} fruit(s) détecté(s)")
        for i, box in enumerate(seg_result.boxes):
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            print(f"  Fruit {i}: classe={seg_model.names[cls_id]}, confiance={conf:.2f}")
    else:
        print("Aucun masque détecté - vérifie l'image ou baisse le seuil de confiance")

    seg_result.save(filename="data/test/output_segmentation.jpg")
    print("Image annotée sauvegardée : data/test/output_segmentation.jpg")

    # --- Test du modèle de détection ---
    print("\n--- Test détection (défauts) ---")
    det_result = run_detection(det_model, TEST_IMAGE)

    if len(det_result.boxes) > 0:
        print(f"{len(det_result.boxes)} défaut(s) détecté(s)")
        for i, box in enumerate(det_result.boxes):
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            print(f"  Défaut {i}: classe={det_model.names[cls_id]}, confiance={conf:.2f}")
    else:
        print("Aucun défaut détecté sur cette image")

    det_result.save(filename="data/test/output_detection.jpg")
    print("Image annotée sauvegardée : data/test/output_detection.jpg")


if __name__ == "__main__":
    main()