"""
Moteur de décision : combine maturité, calibre et statut défaut pour
produire une décision finale par fruit.

À placer dans src/decision/decision_engine.py
"""

# Valeurs par défaut, utilisées seulement si aucun réglage n'est fourni
# (ex: scripts de test en ligne de commande, sans passer par la base).
DEFAULT_ACCEPTABLE_MATURITY = {"Mature"}
DEFAULT_MIN_CALIBER_MM = 10.0
DEFAULT_MAX_CALIBER_MM = 18.0


def decide_fruit_status(
    maturity_class,
    caliber_mm,
    has_defect,
    acceptable_maturity=None,
    min_caliber_mm=None,
    max_caliber_mm=None,
):
    """
    Détermine le statut final d'un fruit.

    Paramètres :
      - maturity_class : str, classe de maturité (ex: "Mature", "Immature")
      - caliber_mm : float ou None, diamètre calculé en mm
      - has_defect : True / False / None
      - acceptable_maturity : liste/set des classes acceptées (optionnel,
        utilise DEFAULT_ACCEPTABLE_MATURITY si non fourni)
      - min_caliber_mm / max_caliber_mm : plage acceptable en mm (optionnel)

    Retourne un dictionnaire avec :
      - status : "Accepté" / "Rejeté" / "Détection incomplète"
      - reasons : liste des raisons (vide si Accepté)
    """
    acceptable_maturity = set(acceptable_maturity) if acceptable_maturity else DEFAULT_ACCEPTABLE_MATURITY
    min_caliber_mm = min_caliber_mm if min_caliber_mm is not None else DEFAULT_MIN_CALIBER_MM
    max_caliber_mm = max_caliber_mm if max_caliber_mm is not None else DEFAULT_MAX_CALIBER_MM

    if has_defect is None:
        return {
            "status": "Détection incomplète",
            "reasons": [
                "Aucune correspondance trouvée avec le modèle de défauts "
                "— statut sain/défectueux inconnu pour ce fruit"
            ],
        }

    reasons = []

    if maturity_class not in acceptable_maturity:
        reasons.append(f"Maturité non conforme ({maturity_class})")

    if caliber_mm is not None:
        if caliber_mm < min_caliber_mm or caliber_mm > max_caliber_mm:
            reasons.append(
                f"Calibre hors norme ({caliber_mm:.1f}mm, "
                f"attendu {min_caliber_mm}-{max_caliber_mm}mm)"
            )

    if has_defect:
        reasons.append("Défaut détecté")

    if reasons:
        return {"status": "Rejeté", "reasons": reasons}

    return {"status": "Accepté", "reasons": []}