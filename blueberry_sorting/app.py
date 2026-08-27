"""
Page d'accueil de l'application.
À placer à la racine du projet : blueberry_sorting/app.py
Lancer avec : streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="Tri de myrtilles", page_icon="🫐", layout="wide")

st.title("🫐 Application de tri des myrtilles")

st.markdown("""
Bienvenue sur l'application de tri qualité des myrtilles par vision par ordinateur.

**Utilise le menu à gauche pour naviguer :**
- **Analyse** — upload une photo et visualise le résultat du tri, fruit par fruit
- **Dashboard** — statistiques et tendances sur l'ensemble des analyses effectuées

Chaque fruit analysé reçoit un statut : **Accepté**, **Rejeté**, ou **Détection incomplète**
(si les deux modèles n'ont pas pu être mis en correspondance pour ce fruit).
""")