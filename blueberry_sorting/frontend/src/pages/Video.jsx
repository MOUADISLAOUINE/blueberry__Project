// Page d'analyse vidéo : upload, lancement asynchrone, suivi de l'avancement.
// À placer dans frontend/src/pages/Video.jsx

import { useState, useEffect, useRef } from "react";
import { analyzeVideo, getTaskStatus, getDashboardStats, getStaticUrl } from "../api";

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

export default function Video() {
  const [file, setFile] = useState(null);
  const [taskId, setTaskId] = useState(null);
  const [taskStatus, setTaskStatus] = useState(null); // "pending" | "processing" | "done" | "error"
  const [fruits, setFruits] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);
  const [error, setError] = useState(null);
  const pollingRef = useRef(null);

  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setTaskId(null);
    setTaskStatus(null);
    setFruits(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setError(null);
    try {
      const data = await analyzeVideo(file);
      setTaskId(data.task_id);
      setTaskStatus(data.status);
    } catch (err) {
      setError(err.message);
    }
  };

  // Vérifie l'avancement de la tâche toutes les 3 secondes tant qu'elle n'est pas terminée
  useEffect(() => {
    if (!taskId || taskStatus === "done" || taskStatus === "error") {
      return;
    }

    pollingRef.current = setInterval(async () => {
      try {
        const task = await getTaskStatus(taskId);
        setTaskStatus(task.status);

        if (task.status === "done") {
          clearInterval(pollingRef.current);
          setVideoUrl(task.video_url);
          // Récupère le détail des fruits de la session créée par la tâche
          const stats = await getDashboardStats();
          const sessionFruits = stats.records.filter(
            (r) => r.session_id === task.result_session_id
          );
          setFruits(sessionFruits);
        } else if (task.status === "error") {
          clearInterval(pollingRef.current);
          setError(task.error_message || "Erreur pendant le traitement de la vidéo");
        }
      } catch (err) {
        clearInterval(pollingRef.current);
        setError(err.message);
      }
    }, 3000);

    return () => clearInterval(pollingRef.current);
  }, [taskId, taskStatus]);

  const summary = fruits
    ? {
        accepted: fruits.filter((f) => f.status === "Accepté").length,
        rejected: fruits.filter((f) => f.status === "Rejeté").length,
        incomplete: fruits.filter((f) => f.status === "Détection incomplète").length,
      }
    : null;

  return (
    <div style={{ maxWidth: "900px", margin: "0 auto" }}>
      <h1>🎥 Analyse d'une vidéo</h1>

      <input type="file" accept="video/*" onChange={handleFileChange} />
      <button
        onClick={handleAnalyze}
        disabled={!file || (taskStatus && taskStatus !== "done" && taskStatus !== "error")}
        style={{ marginLeft: "1rem", padding: "0.5rem 1rem" }}
      >
        Analyser
      </button>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {taskStatus && taskStatus !== "done" && taskStatus !== "error" && (
        <p style={{ marginTop: "1rem" }}>
          ⏳ Traitement en cours (statut : {taskStatus})... Cette page se met à jour automatiquement.
        </p>
      )}

      {taskStatus === "done" && fruits && (
        <div style={{ marginTop: "2rem" }}>
          <h2>Résultat — {fruits.length} fruit(s) unique(s) suivi(s)</h2>

          {videoUrl && (
            <video
              src={getStaticUrl(videoUrl)}
              controls
              style={{ maxWidth: "100%", borderRadius: "8px", marginBottom: "1.5rem" }}
            />
          )}

          <div style={{ display: "flex", gap: "2rem", marginBottom: "1.5rem" }}>
            <div>✅ Acceptés : <strong>{summary.accepted}</strong></div>
            <div>❌ Rejetés : <strong>{summary.rejected}</strong></div>
            <div>⚠️ Incomplet : <strong>{summary.incomplete}</strong></div>
          </div>

          <h3>Détail par fruit</h3>
          {fruits.map((fruit) => (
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
                {STATUS_ICONS[fruit.status]} Fruit (ID {fruit.fruit_index}) — {fruit.status}
              </summary>
              <p>Maturité : {fruit.maturity_class}</p>
              <p>Statut défaut : {String(fruit.has_defect)}</p>
              {fruit.reasons && (
                <>
                  <p>Raisons :</p>
                  <ul>
                    {fruit.reasons.split(" | ").filter(Boolean).map((reason, i) => (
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