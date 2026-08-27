"""
Module de visualisation : dessine sur l'image originale, pour chaque fruit,
son ID et sa décision finale (Accepté / Rejeté / Détection incomplète).

À placer dans src/utils/visualization.py
"""

import cv2

# Couleurs en BGR (format OpenCV)
COLOR_ACCEPTED = (0, 200, 0)       # vert
COLOR_REJECTED = (0, 0, 255)       # rouge
COLOR_INCOMPLETE = (0, 165, 255)   # orange

STATUS_COLORS = {
    "Accepté": COLOR_ACCEPTED,
    "Rejeté": COLOR_REJECTED,
    "Détection incomplète": COLOR_INCOMPLETE,
}


def draw_annotated_image(image_path, seg_result, fruit_decisions, output_path):
    """
    Dessine l'image annotée avec ID + statut par fruit, et la sauvegarde.

    Paramètres :
      - image_path : chemin de l'image originale
      - seg_result : résultat du modèle de segmentation (pour les boîtes)
      - fruit_decisions : liste de dicts, un par fruit, avec au minimum
          {"fruit_index": int, "status": str}
          (status doit être "Accepté", "Rejeté" ou "Détection incomplète")
      - output_path : chemin de sauvegarde de l'image annotée
    """
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Impossible de lire l'image : {image_path}")

    seg_boxes = seg_result.boxes.xyxy.cpu().numpy()

    for decision in fruit_decisions:
        fruit_index = decision["fruit_index"]
        status = decision["status"]
        x1, y1, x2, y2 = seg_boxes[fruit_index].astype(int)

        color = STATUS_COLORS.get(status, (200, 200, 200))

        # Rectangle autour du fruit
        cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)

        # Texte : ID + statut (abrégé pour rester lisible)
        label = f"ID {fruit_index} - {status}"
        (text_width, text_height), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2
        )

        # Fond plein derrière le texte pour la lisibilité
        cv2.rectangle(
            image,
            (x1, y1 - text_height - 8),
            (x1 + text_width + 4, y1),
            color,
            -1,
        )
        cv2.putText(
            image, label, (x1 + 2, y1 - 4),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2,
        )

    cv2.imwrite(output_path, image)
    return output_path