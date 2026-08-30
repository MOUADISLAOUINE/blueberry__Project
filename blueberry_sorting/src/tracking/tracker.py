"""
Module de tracking pour vidéo : suit chaque fruit d'une frame à l'autre
grâce à un ID stable (tracker ByteTrack intégré à Ultralytics), fusionne
avec le modèle de défauts à chaque frame, et calcule une décision finale
par fruit unique une fois toute la vidéo traitée.

À placer dans src/tracking/tracker.py
"""

import cv2
from src.fusion.fusion import compute_iou
from src.decision.decision_engine import decide_fruit_status


def process_video(video_path, seg_model, det_model, output_video_path,
                   defect_class_name="defect", iou_threshold=0.5, conf=0.4,
                   acceptable_maturity=None, min_caliber_mm=None, max_caliber_mm=None):
    """
    Traite une vidéo entière : suit chaque fruit avec un ID stable,
    associe son statut défaut à chaque frame, et calcule une décision
    finale par fruit unique.

    Retourne (final_results, output_video_path) :
      final_results = liste de dicts, un par fruit unique (track_id), avec
      track_id, maturity_class, has_defect, status, reasons.
    """
    fruit_data = {}  # track_id -> observations accumulées sur toutes les frames

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    fourcc = cv2.VideoWriter_fourcc(*"avc1")
    writer = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

    if not writer.isOpened():
        # Certains systèmes ne supportent pas avc1 -- on retente avec mp4v en secours
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))

    # stream=True : traite la vidéo frame par frame sans tout charger en mémoire
    # persist=True : garde en mémoire les ID d'une frame à l'autre
    seg_stream = seg_model.track(
        source=video_path, persist=True, tracker="bytetrack.yaml",
        conf=conf, stream=True, verbose=False,
    )

    for seg_result in seg_stream:
        frame = seg_result.orig_img.copy()

        if seg_result.boxes.id is None:
            # Aucun fruit suivi sur cette frame
            writer.write(frame)
            continue

        track_ids = seg_result.boxes.id.cpu().numpy().astype(int)
        seg_boxes = seg_result.boxes.xyxy.cpu().numpy()
        seg_classes = seg_result.boxes.cls.cpu().numpy()

        # Détection des défauts sur cette même frame (association par IoU,
        # comme pour une image fixe -- pas besoin de tracker ce modèle-ci)
        det_result = det_model.predict(source=frame, conf=conf, verbose=False)[0]
        det_boxes = det_result.boxes.xyxy.cpu().numpy()
        det_classes = det_result.boxes.cls.cpu().numpy()

        for i, track_id in enumerate(track_ids):
            fruit_box = seg_boxes[i]
            maturity_class = seg_model.names[int(seg_classes[i])]

            best_iou = 0.0
            best_match = None
            for j, det_box in enumerate(det_boxes):
                iou = compute_iou(fruit_box, det_box)
                if iou > best_iou:
                    best_iou = iou
                    best_match = j

            has_defect = None
            if best_match is not None and best_iou >= iou_threshold:
                matched_class = det_model.names[int(det_classes[best_match])]
                has_defect = (matched_class == defect_class_name)

            if track_id not in fruit_data:
                fruit_data[track_id] = {"maturity_votes": [], "defect_votes": []}
            fruit_data[track_id]["maturity_votes"].append(maturity_class)
            fruit_data[track_id]["defect_votes"].append(has_defect)

            # Annotation provisoire sur la frame (ID uniquement, mis à jour à la volée)
            x1, y1, x2, y2 = fruit_box.astype(int)
            margin = 6
            x1, y1 = max(0, x1 - margin), max(0, y1 - margin)
            x2, y2 = x2 + margin, y2 + margin

            cv2.rectangle(frame, (x1, y1), (x2, y2), (47, 158, 68), 4)
            label = f"ID {track_id}"
            (text_width, text_height), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2
            )
            label_y_top = max(0, y1 - text_height - 16)
            cv2.rectangle(
                frame, (x1, label_y_top), (x1 + text_width + 16, y1), (47, 158, 68), -1
            )
            cv2.putText(
                frame, label, (x1 + 8, y1 - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2,
            )

        writer.write(frame)

    writer.release()

    # Décision finale par fruit unique, à partir du vote majoritaire de ses observations
    final_results = []
    for track_id, data in fruit_data.items():
        maturity_class = max(
            set(data["maturity_votes"]), key=data["maturity_votes"].count
        )

        defect_votes = [v for v in data["defect_votes"] if v is not None]
        has_defect = (
            max(set(defect_votes), key=defect_votes.count) if defect_votes else None
        )

        decision = decide_fruit_status(
            maturity_class=maturity_class,
            caliber_mm=None,
            has_defect=has_defect,
            acceptable_maturity=acceptable_maturity,
            min_caliber_mm=min_caliber_mm,
            max_caliber_mm=max_caliber_mm,
        )

        final_results.append({
            "track_id": int(track_id),
            "maturity_class": maturity_class,
            "has_defect": has_defect,
            "status": decision["status"],
            "reasons": decision["reasons"],
        })

    return final_results, output_video_path