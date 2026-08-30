// Page Réglages : permet d'ajuster les critères d'acceptation sans toucher au code.
// À placer dans frontend/src/pages/Settings.jsx

import { useState, useEffect } from "react";
import { getSettings, updateSettings } from "../api";

const ALL_MATURITY_CLASSES = ["Immature", "semi-mature", "Mature"];

export default function Settings() {
  const [acceptableMaturity, setAcceptableMaturity] = useState([]);
  const [minCaliber, setMinCaliber] = useState(10);
  const [maxCaliber, setMaxCaliber] = useState(18);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    getSettings()
      .then((data) => {
        setAcceptableMaturity(data.acceptable_maturity);
        setMinCaliber(data.min_caliber_mm);
        setMaxCaliber(data.max_caliber_mm);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  const toggleMaturityClass = (cls) => {
    setSaved(false);
    setAcceptableMaturity((prev) =>
      prev.includes(cls) ? prev.filter((c) => c !== cls) : [...prev, cls]
    );
  };

  const handleSave = async () => {
    setSaving(true);
    setError(null);
    try {
      await updateSettings({
        acceptable_maturity: acceptableMaturity,
        min_caliber_mm: parseFloat(minCaliber),
        max_caliber_mm: parseFloat(maxCaliber),
      });
      setSaved(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <p>Chargement...</p>;

  return (
    <div style={{ maxWidth: "600px" }}>
      <h1>Réglages</h1>
      <p style={{ color: "var(--text-muted)", marginTop: 0, marginBottom: "1.5rem" }}>
        Ajuste les critères utilisés par le moteur de décision pour accepter ou rejeter un fruit.
        Ces réglages s'appliquent à toutes les prochaines analyses (photo et vidéo).
      </p>

      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <h3>Classes de maturité acceptées</h3>
        <p style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>
          Un fruit dont la classe n'est pas cochée sera rejeté pour ce critère.
        </p>
        {ALL_MATURITY_CLASSES.map((cls) => (
          <label key={cls} style={{ display: "block", marginBottom: "0.5rem" }}>
            <input
              type="checkbox"
              checked={acceptableMaturity.includes(cls)}
              onChange={() => toggleMaturityClass(cls)}
              style={{ marginRight: "0.5rem" }}
            />
            {cls}
          </label>
        ))}
      </div>

      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <h3>Plage de calibre acceptable</h3>
        <p style={{ color: "var(--text-muted)", fontSize: "0.9rem" }}>
          S'applique uniquement une fois le calibrage (marqueur de référence) activé.
        </p>
        <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
          <label>
            Min (mm){" "}
            <input
              type="text"
              value={minCaliber}
              onChange={(e) => { setMinCaliber(e.target.value); setSaved(false); }}
              style={{ width: "70px" }}
            />
          </label>
          <label>
            Max (mm){" "}
            <input
              type="text"
              value={maxCaliber}
              onChange={(e) => { setMaxCaliber(e.target.value); setSaved(false); }}
              style={{ width: "70px" }}
            />
          </label>
        </div>
      </div>

      {error && <p style={{ color: "var(--rejected)" }}>{error}</p>}
      {saved && <p style={{ color: "var(--accepted)" }}>Réglages enregistrés.</p>}

      <button className="btn btn-primary" onClick={handleSave} disabled={saving}>
        {saving ? "Enregistrement..." : "Enregistrer"}
      </button>
    </div>
  );
}