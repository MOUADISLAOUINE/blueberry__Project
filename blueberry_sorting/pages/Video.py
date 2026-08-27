"""
Page d'analyse vidéo : upload d'une vidéo, tracking des fruits,
décision finale par fruit unique, enregistrement en base.

À placer dans pages/3_Video.py
"""

import streamlit as st
import tempfile
import os

from src.inference.segmentation import load_segmentation_model
from src.inference.detection import load_detection_model
from src.tracking.tracker import process_video
from src.database.db import save_analysis_results

st.set_page_config(page_title="Analyse vidéo", page_icon="🎥", layout="wide")
st.title("🎥 Analyse d'une vidéo")

SEG_MODEL_PATH = "../models/model_2_maturite/weights/best.pt"
DET_MODEL_PATH = "../models/model_1_D&S/weights/best.pt"


@st.cache_resource
def get_models():
    seg_model = load_segmentation_model(SEG_MODEL_PATH)
    det_model = load_detection_model(DET_MODEL_PATH)
    return seg_model, det_model


seg_model, det_model = get_models()

uploaded_video = st.file_uploader("Upload une vidéo", type=["mp4", "mov", "avi"])

if uploaded_video is not None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp_file:
        tmp_file.write(uploaded_video.getvalue())
        video_path = tmp_file.name

    output_video_path = video_path.replace(".mp4", "_annotated.mp4")

    with st.spinner("Traitement de la vidéo en cours... (peut prendre du temps selon la durée)"):
        fruit_records_raw, saved_video_path = process_video(
            video_path=video_path,
            seg_model=seg_model,
            det_model=det_model,
            output_video_path=output_video_path,
            defect_class_name="defect",
            iou_threshold=0.5,
        )

        # Adapte les clés pour save_analysis_results (attend "fruit_index")
        fruit_records = [
            {
                "fruit_index": r["track_id"],
                "maturity_class": r["maturity_class"],
                "has_defect": r["has_defect"],
                "caliber_mm": None,
                "status": r["status"],
                "reasons": r["reasons"],
            }
            for r in fruit_records_raw
        ]

        session_id = save_analysis_results(
            source_type="video",
            source_name=uploaded_video.name,
            fruit_decisions=fruit_records,
        )

    st.success(
        f"Vidéo traitée — {len(fruit_records)} fruit(s) unique(s) suivi(s) — session #{session_id}"
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        st.video(saved_video_path)

    with col2:
        st.subheader("Résumé")
        accepted = sum(1 for f in fruit_records if f["status"] == "Accepté")
        rejected = sum(1 for f in fruit_records if f["status"] == "Rejeté")
        incomplete = sum(1 for f in fruit_records if f["status"] == "Détection incomplète")

        st.metric("Acceptés", accepted)
        st.metric("Rejetés", rejected)
        st.metric("Détection incomplète", incomplete)

    st.subheader("Détail par fruit")
    for fruit in fruit_records:
        icon = {"Accepté": "✅", "Rejeté": "❌", "Détection incomplète": "⚠️"}[fruit["status"]]
        with st.expander(f"{icon} Fruit (ID {fruit['fruit_index']}) — {fruit['status']}"):
            st.write(f"**Maturité :** {fruit['maturity_class']}")
            st.write(f"**Statut défaut :** {fruit['has_defect']}")
            if fruit["reasons"]:
                st.write("**Raisons :**")
                for reason in fruit["reasons"]:
                    st.write(f"- {reason}")

    os.remove(video_path)