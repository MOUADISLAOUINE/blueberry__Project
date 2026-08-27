"""
Module d'inférence pour le modèle 1 : segmentation d'instances (maturité).
À placer dans src/inference/segmentation.py
"""

from ultralytics import YOLO


def load_segmentation_model(weights_path: str) -> YOLO:
    """Charge le modèle de segmentation à partir du fichier de poids .pt"""
    model = YOLO(weights_path)
    return model


def run_segmentation(model: YOLO, image_path: str, conf: float = 0.41): ##0.41 c'est la mieu valuer selon f1 curve
    """
    Fait tourner le modèle de segmentation sur une image.
    Retourne l'objet Result d'Ultralytics, qui contient :
      - result.masks : les masques de segmentation par fruit
      - result.boxes : les bounding boxes + classe + confiance par fruit
    """
    results = model.predict(source=image_path, conf=conf, verbose=False)
    
    return results[0]