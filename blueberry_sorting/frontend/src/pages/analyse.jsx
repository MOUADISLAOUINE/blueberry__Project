// Page d'analyse d'une photo : upload, appel API, affichage du détail par fruit.
// À placer dans frontend/src/pages/Analyse.jsx

import { useState } from "react";
import { analyzeImage, getStaticUrl } from "../api";

const STATUS_COLORS = {
  "Accepté": "#00C800",
  "Rejeté": "#FF0000",
  "Détection incomplète": "#FFA500",
};

const STATUS_ICONS = {
  "Accepté": "✅",
  "Rejeté": "❌",
  "Détection incomplète": "⚠️",
};

export default function Analyse() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setResult(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const data = await analyzeImage(file);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const summary = result
    ? {
        accepted: result.fruits.filter((f) => f.status === "Accepté").length,
        rejected: result.fruits.filter((f) => f.status === "Rejeté").length,
        incomplete: result.fruits.filter((f) => f.status === "Détection incomplète").length,
      }
    : null;

  return (
    <div style={{ maxWidth: "900px", margin: "0 auto" }}>
      <h1>🔍 Analyse d'une photo</h1>

      <input type="file" accept="image/*" onChange={handleFileChange} />
      <button
        onClick={handleAnalyze}
        disabled={!file || loading}
        style={{ marginLeft: "1rem", padding: "0.5rem 1rem" }}
      >
        {loading ? "Analyse en cours..." : "Analyser"}
      </button>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {result && (
        <div style={{ marginTop: "2rem" }}>
          <h2>Résultat — session #{result.session_id}</h2>

          {result.image_url && (
            <img
              src={getStaticUrl(result.image_url)}
              alt="Résultat annoté"
              style={{ maxWidth: "100%", borderRadius: "8px", marginBottom: "1.5rem" }}
            />
          )}

          <div style={{ display: "flex", gap: "2rem", marginBottom: "1.5rem" }}>
            <div>✅ Acceptés : <strong>{summary.accepted}</strong></div>
            <div>❌ Rejetés : <strong>{summary.rejected}</strong></div>
            <div>⚠️ Incomplet : <strong>{summary.incomplete}</strong></div>
          </div>

          <h3>Détail par fruit</h3>
          {result.fruits.map((fruit) => (
            <details
              key={fruit.fruit_index}
              style={{
                border: `2px solid ${STATUS_COLORS[fruit.status]}`,
                borderRadius: "8px",
                padding: "0.75rem",
                marginBottom: "0.5rem",
              }}
            >
              <summary style={{ cursor: "pointer", fontWeight: "bold" }}>
                {STATUS_ICONS[fruit.status]} Fruit {fruit.fruit_index} — {fruit.status}
              </summary>
              <p>Maturité : {fruit.maturity_class}</p>
              <p>Statut défaut : {String(fruit.has_defect)}</p>
              <p>Calibre : {fruit.caliber_mm ?? "Non calculé"}</p>
              {fruit.reasons.length > 0 && (
                <>
                  <p>Raisons :</p>
                  <ul>
                    {fruit.reasons.map((reason, i) => (
                      <li key={i}>{reason}</li>
                    ))}
                  </ul>
                </>
              )}
            </details>
          ))}
        </div>
      )}
    </div>
  );
}