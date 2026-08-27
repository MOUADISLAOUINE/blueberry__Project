"""
Moteur de décision : combine maturité, calibre et statut défaut pour
produire une décision finale par fruit.

À placer dans src/decision/decision_engine.py
"""

# Classes de maturité considérées comme acceptables
ACCEPTABLE_MATURITY = {"Mature"}

# Plage de calibre acceptable en mm (à ajuster selon les critères de la ferme)
MIN_CALIBER_MM = 10.0
MAX_CALIBER_MM = 18.0


def decide_fruit_status(maturity_class, caliber_mm, has_defect):
    """
    Détermine le statut final d'un fruit.

    Paramètres :
      - maturity_class : str, classe de maturité (ex: "Mature", "Immature")
      - caliber_mm : float ou None, diamètre calculé en mm (None si calibrage
        pas encore fait)
      - has_defect : True / False / None
          True  = défaut détecté par le modèle
          False = fruit sain, correspondance trouvée
          None  = aucune correspondance trouvée entre les deux modèles
                  (détection incomplète)

    Retourne un dictionnaire avec :
      - status : "Accepté" / "Rejeté" / "Détection incomplète"
      - reasons : liste des raisons (vide si Accepté)
    """

    # --- Cas 1 : détection incomplète (priorité sur tout le reste) ---
    if has_defect is None:
        return {
            "status": "Détection incomplète",
            "reasons": [
                "Aucune correspondance trouvée avec le modèle de défauts "
                "— statut sain/défectueux inconnu pour ce fruit"
            ],
        }

    # --- Cas 2 : évaluation normale, on collecte toutes les raisons de rejet ---
    reasons = []

    if maturity_class not in ACCEPTABLE_MATURITY:
        reasons.append(f"Maturité non conforme ({maturity_class})")

    if caliber_mm is not None:
        if caliber_mm < MIN_CALIBER_MM or caliber_mm > MAX_CALIBER_MM:
            reasons.append(
                f"Calibre hors norme ({caliber_mm:.1f}mm, "
                f"attendu {MIN_CALIBER_MM}-{MAX_CALIBER_MM}mm)"
            )
    # Si caliber_mm est None (calibrage pas encore fait), on ignore ce critère
    # pour l'instant plutôt que de bloquer toute décision.

    if has_defect:
        reasons.append("Défaut détecté")

    if reasons:
        return {"status": "Rejeté", "reasons": reasons}

    return {"status": "Accepté", "reasons": []}