"""
Module de fusion : associe chaque fruit détecté par le modèle de maturité
(segmentation) à sa classification saine/défectueuse détectée par le
modèle de défauts (détection), en comparant leurs boîtes englobantes par IoU.

À placer dans src/fusion/fusion.py
"""


def compute_iou(box1, box2):
    """
    Calcule l'IoU (intersection / union) entre deux boîtes.
    Chaque box est un tuple (x1, y1, x2, y2) en coordonnées pixels.
    """
    x1_inter = max(box1[0], box2[0])
    y1_inter = max(box1[1], box2[1])
    x2_inter = min(box1[2], box2[2])
    y2_inter = min(box1[3], box2[3])

    inter_width = max(0, x2_inter - x1_inter)
    inter_height = max(0, y2_inter - y1_inter)
    inter_area = inter_width * inter_height

    box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
    box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])

    union_area = box1_area + box2_area - inter_area

    if union_area == 0:
        return 0.0

    return inter_area / union_area


def match_fruits_with_defects(seg_result, det_result, det_model_names,
                                defect_class_name="defect", iou_threshold=0.5):
    """
    Associe chaque fruit du modèle de maturité (seg_result) à son statut
    sain/défectueux du modèle de défauts (det_result), via IoU des boîtes.

    Retourne une liste de dictionnaires, un par fruit, avec :
      - fruit_index : index du fruit dans seg_result
      - maturity_box : coordonnées de la boîte du fruit (modèle maturité)
      - has_defect : True/False/None (None = aucune correspondance trouvée)
      - defect_confidence : score de confiance de la détection associée
      - iou_score : score de chevauchement avec la boîte associée
    """
    fused_results = []

    seg_boxes = seg_result.boxes.xyxy.cpu().numpy()   # boîtes des fruits (maturité)
    det_boxes = det_result.boxes.xyxy.cpu().numpy()   # boîtes des fruits (défauts)
    det_classes = det_result.boxes.cls.cpu().numpy()
    det_confs = det_result.boxes.conf.cpu().numpy()

    for fruit_index, fruit_box in enumerate(seg_boxes):
        best_iou = 0.0
        best_match_index = None

        # Cherche la boîte du modèle de défauts qui chevauche le plus ce fruit
        for det_index, det_box in enumerate(det_boxes):
            iou = compute_iou(fruit_box, det_box)
            if iou > best_iou:
                best_iou = iou
                best_match_index = det_index

        if best_match_index is not None and best_iou >= iou_threshold:
            matched_class_id = int(det_classes[best_match_index])
            matched_class_name = det_model_names[matched_class_id]
            has_defect = (matched_class_name == defect_class_name)
            defect_confidence = float(det_confs[best_match_index])
        else:
            # Aucune correspondance suffisante trouvée : statut inconnu
            has_defect = None
            defect_confidence = None

        fused_results.append({
            "fruit_index": fruit_index,
            "maturity_box": fruit_box.tolist(),
            "has_defect": has_defect,
            "defect_confidence": defect_confidence,
            "iou_score": round(best_iou, 3),
        })

    return fused_results