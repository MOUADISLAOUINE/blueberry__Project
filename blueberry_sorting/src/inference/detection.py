"""
Module d'inférence pour le modèle 2 : détection d'objets (défauts).
À placer dans src/inference/detection.py
"""

from ultralytics import YOLO


def load_detection_model(weights_path: str) -> YOLO:
    """Charge le modèle de détection à partir du fichier de poids .pt"""
    model = YOLO(weights_path)
    return model


def run_detection(model: YOLO, image_path: str, conf: float = 0.37):  ##0,37 c'est la mieu valuer selon f1 curve
    """
    Fait tourner le modèle de détection sur une image.
    Retourne l'objet Result d'Ultralytics, qui contient :
      - result.boxes : les bounding boxes + classe de défaut + confiance
    """
    results = model.predict(source=image_path, conf=conf, verbose=False)
    return results[0]