// Page d'analyse d'une photo : upload, appel API, affichage du détail par fruit.
// À placer dans frontend/src/pages/Analyse.jsx

import { useState } from "react";
import { analyzeImage, getStaticUrl } from "../api";
import FileDropzone from "../components/FileDropzone";

const STATUS_CLASS = {
  "Accepté": "status-accepte",
  "Rejeté": "status-rejete",
  "Détection incomplète": "status-incomplet",
};

export default function Analyse() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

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
    <div>
      <h1>Analyse d'une photo</h1>
      <p style={{ color: "var(--text-muted)", marginTop: 0, marginBottom: "1.5rem" }}>
        Upload une photo de myrtilles pour lancer le tri automatique.
      </p>

      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <FileDropzone
          accept="image/*"
          file={file}
          onFileSelect={(f) => { setFile(f); setResult(null); setError(null); }}
          icon="🫐"
          hint="JPG ou PNG — ou clique pour parcourir"
        />
        <button
          className="btn btn-primary"
          onClick={handleAnalyze}
          disabled={!file || loading}
          style={{ marginTop: "1rem" }}
        >
          {loading ? "Analyse en cours..." : "Analyser"}
        </button>
      </div>

      {error && <p style={{ color: "var(--rejected)" }}>{error}</p>}

      {result && (
        <div>
          <h2>Résultat — session #{result.session_id}</h2>

          {result.image_url && (
            <img
              src={getStaticUrl(result.image_url)}
              alt="Résultat annoté"
              style={{ maxWidth: "100%", borderRadius: "var(--radius)", marginBottom: "1.5rem", boxShadow: "var(--shadow)" }}
            />
          )}

          <div style={{ display: "flex", gap: "1rem", marginBottom: "1.5rem", flexWrap: "wrap" }}>
            <div className="stat-card">
              <div className="stat-label">Acceptés</div>
              <div className="stat-value" style={{ color: "var(--accepted)" }}>{summary.accepted}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Rejetés</div>
              <div className="stat-value" style={{ color: "var(--rejected)" }}>{summary.rejected}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Détection incomplète</div>
              <div className="stat-value" style={{ color: "var(--incomplete)" }}>{summary.incomplete}</div>
            </div>
          </div>

          <h3>Détail par fruit</h3>
          {result.fruits.map((fruit) => (
            <details key={fruit.fruit_index} className="fruit-detail" data-status={fruit.status}>
              <summary>
                Fruit {fruit.fruit_index}{" "}
                <span className={`status-badge ${STATUS_CLASS[fruit.status]}`}>{fruit.status}</span>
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