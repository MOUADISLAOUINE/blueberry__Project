"""
Module de visualisation : dessine sur l'image originale, pour chaque fruit,
son ID et sa décision finale (Accepté / Rejeté / Détection incomplète).

À placer dans src/utils/visualization.py
"""

import cv2

# Couleurs en BGR (format OpenCV), alignées sur le thème de l'interface
COLOR_ACCEPTED = (68, 158, 47)      # vert (#2F9E44)
COLOR_REJECTED = (49, 49, 224)      # rouge (#E03131)
COLOR_INCOMPLETE = (0, 140, 240)    # ambre (#F08C00)

STATUS_COLORS = {
    "Accepté": COLOR_ACCEPTED,
    "Rejeté": COLOR_REJECTED,
    "Détection incomplète": COLOR_INCOMPLETE,
}

BOX_THICKNESS = 4
FONT_SCALE = 0.7
FONT_THICKNESS = 2
LABEL_PADDING = 10


def draw_annotated_image(image_path, seg_result, fruit_decisions, output_path):
    """
    Dessine l'image annotée avec ID + statut par fruit, et la sauvegarde.

    Paramètres :
      - image_path : chemin de l'image originale
      - seg_result : résultat du modèle de segmentation (pour les boîtes)
      - fruit_decisions : liste de dicts, un par fruit, avec au minimum
          {"fruit_index": int, "status": str}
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

        # Élargit légèrement la boîte pour qu'elle soit bien visible autour du fruit
        margin = 6
        x1, y1 = max(0, x1 - margin), max(0, y1 - margin)
        x2, y2 = x2 + margin, y2 + margin

        cv2.rectangle(image, (x1, y1), (x2, y2), color, BOX_THICKNESS)

        label = f"ID {fruit_index} - {status}"
        (text_width, text_height), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, FONT_SCALE, FONT_THICKNESS
        )

        label_y_top = max(0, y1 - text_height - 2 * LABEL_PADDING)
        cv2.rectangle(
            image,
            (x1, label_y_top),
            (x1 + text_width + 2 * LABEL_PADDING, y1),
            color,
            -1,
        )
        cv2.putText(
            image, label,
            (x1 + LABEL_PADDING, y1 - LABEL_PADDING),
            cv2.FONT_HERSHEY_SIMPLEX, FONT_SCALE, (255, 255, 255), FONT_THICKNESS,
        )

    cv2.imwrite(output_path, image)
    return output_path