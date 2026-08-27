"""
Page d'analyse : upload d'une image, exécution du pipeline complet,
affichage de l'image annotée et détail par fruit.

À placer dans pages/1_Analyse.py
"""

import streamlit as st
import tempfile
import os

from src.inference.segmentation import load_segmentation_model, run_segmentation
from src.inference.detection import load_detection_model, run_detection
from src.fusion.fusion import match_fruits_with_defects
from src.decision.decision_engine import decide_fruit_status
from src.utils.visualization import draw_annotated_image
from src.database.db import save_analysis_results

st.set_page_config(page_title="Analyse", page_icon="🔍", layout="wide")
st.title("🔍 Analyse d'une photo")

# --- À adapter selon tes fichiers ---
SEG_MODEL_PATH = "../models/model_2_maturite/weights/best.pt"
DET_MODEL_PATH = "../models/model_1_D&S/weights/best.pt"


@st.cache_resource
def get_models():
    """Charge les deux modèles une seule fois (mis en cache par Streamlit)."""
    seg_model = load_segmentation_model(SEG_MODEL_PATH)
    det_model = load_detection_model(DET_MODEL_PATH)
    return seg_model, det_model


seg_model, det_model = get_models()

uploaded_file = st.file_uploader(
    "Upload une photo de myrtilles", type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    # Sauvegarde temporaire du fichier uploadé (les modèles ont besoin d'un chemin)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        image_path = tmp_file.name

    with st.spinner("Analyse en cours..."):
        seg_result = run_segmentation(seg_model, image_path)
        det_result = run_detection(det_model, image_path)

        fused = match_fruits_with_defects(
            seg_result=seg_result,
            det_result=det_result,
            det_model_names=det_model.names,
            defect_class_name="defect",
            iou_threshold=0.5,
        )

        fruit_decisions = []
        fruit_records = []

        for fruit in fused:
            maturity_cls_id = int(seg_result.boxes.cls[fruit["fruit_index"]])
            maturity_class = seg_model.names[maturity_cls_id]
            caliber_mm = None  # calibrage pas encore actif

            decision = decide_fruit_status(
                maturity_class=maturity_class,
                caliber_mm=caliber_mm,
                has_defect=fruit["has_defect"],
            )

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

        output_path = image_path.replace(".jpg", "_annotated.jpg")
        draw_annotated_image(
            image_path=image_path,
            seg_result=seg_result,
            fruit_decisions=fruit_decisions,
            output_path=output_path,
        )

        session_id = save_analysis_results(
            source_type="photo",
            source_name=uploaded_file.name,
            fruit_decisions=fruit_records,
        )

    st.success(f"Analyse terminée — {len(fruit_records)} fruit(s) détecté(s) — session #{session_id}")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.image(output_path, caption="Résultat annoté", use_container_width=True)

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
        with st.expander(f"{icon} Fruit {fruit['fruit_index']} — {fruit['status']}"):
            st.write(f"**Maturité :** {fruit['maturity_class']}")
            st.write(f"**Statut défaut :** {fruit['has_defect']}")
            st.write(f"**Calibre :** {fruit['caliber_mm'] if fruit['caliber_mm'] else 'Non calculé'}")
            if fruit["reasons"]:
                st.write("**Raisons :**")
                for reason in fruit["reasons"]:
                    st.write(f"- {reason}")

    # Nettoyage des fichiers temporaires
    os.remove(image_path)
    os.remove(output_path)