"""
Page Dashboard : statistiques et tendances sur l'ensemble des analyses.

À placer dans pages/2_Dashboard.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from src.database.db import get_all_fruit_records

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
st.title("📊 Dashboard de suivi")

records = get_all_fruit_records()

if not records:
    st.info("Aucune analyse enregistrée pour l'instant. Va sur la page Analyse pour commencer.")
    st.stop()

df = pd.DataFrame(records)
df["created_at"] = pd.to_datetime(df["created_at"])
df["date"] = df["created_at"].dt.date

# --- KPIs généraux ---
total_fruits = len(df)
total_sessions = df["session_id"].nunique()
accepted = (df["status"] == "Accepté").sum()
rejected = (df["status"] == "Rejeté").sum()
incomplete = (df["status"] == "Détection incomplète").sum()
acceptance_rate = (accepted / total_fruits * 100) if total_fruits > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Sessions analysées", total_sessions)
col2.metric("Fruits analysés", total_fruits)
col3.metric("Taux d'acceptation", f"{acceptance_rate:.1f}%")
col4.metric("Détection incomplète", incomplete)

st.divider()

# --- Répartition des statuts ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Répartition des statuts")
    status_counts = df["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    color_map = {
        "Accepté": "#00C800",
        "Rejeté": "#FF0000",
        "Détection incomplète": "#FFA500",
    }
    fig_status = px.pie(
        status_counts, names="status", values="count",
        color="status", color_discrete_map=color_map,
    )
    st.plotly_chart(fig_status, use_container_width=True)

with col_right:
    st.subheader("Causes de rejet")
    rejected_df = df[df["status"] == "Rejeté"].copy()
    if not rejected_df.empty:
        # Chaque fruit peut avoir plusieurs raisons séparées par " | "
        all_reasons = rejected_df["reasons"].dropna().str.split(" \\| ").explode()
        reasons_counts = all_reasons.value_counts().reset_index()
        reasons_counts.columns = ["reason", "count"]
        fig_reasons = px.bar(reasons_counts, x="count", y="reason", orientation="h")
        st.plotly_chart(fig_reasons, use_container_width=True)
    else:
        st.info("Aucun fruit rejeté pour l'instant.")

st.divider()

# --- Tendance dans le temps ---
st.subheader("Taux d'acceptation par jour")
daily = df.groupby("date").apply(
    lambda g: pd.Series({
        "acceptance_rate": (g["status"] == "Accepté").sum() / len(g) * 100,
        "total_fruits": len(g),
    })
).reset_index()

if len(daily) > 1:
    fig_trend = px.line(daily, x="date", y="acceptance_rate", markers=True)
    fig_trend.update_layout(yaxis_title="Taux d'acceptation (%)")
    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.info("Pas assez de données pour afficher une tendance (au moins 2 jours différents nécessaires).")

st.divider()

# --- Historique des sessions ---
st.subheader("Historique des sessions")
sessions_summary = df.groupby("session_id").agg(
    date=("created_at", "first"),
    source_type=("source_type", "first"),
    source_name=("source_name", "first"),
    nb_fruits=("fruit_index", "count"),
    nb_acceptes=("status", lambda x: (x == "Accepté").sum()),
    nb_rejetes=("status", lambda x: (x == "Rejeté").sum()),
).reset_index().sort_values("date", ascending=False)

st.dataframe(sessions_summary, use_container_width=True)