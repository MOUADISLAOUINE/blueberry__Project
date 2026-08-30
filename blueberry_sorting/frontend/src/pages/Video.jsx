// Page d'analyse vidéo : upload, lancement asynchrone, suivi de l'avancement.
// À placer dans frontend/src/pages/Video.jsx

import { useState, useEffect, useRef } from "react";
import { analyzeVideo, getTaskStatus, getDashboardStats, getStaticUrl } from "../api";
import FileDropzone from "../components/FileDropzone";

const STATUS_CLASS = {
  "Accepté": "status-accepte",
  "Rejeté": "status-rejete",
  "Détection incomplète": "status-incomplet",
};

export default function Video() {
  const [file, setFile] = useState(null);
  const [taskId, setTaskId] = useState(null);
  const [taskStatus, setTaskStatus] = useState(null);
  const [fruits, setFruits] = useState(null);
  const [videoUrl, setVideoUrl] = useState(null);
  const [error, setError] = useState(null);
  const pollingRef = useRef(null);

  const handleFileSelect = (selectedFile) => {
    setFile(selectedFile);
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

  const isProcessing = taskStatus && taskStatus !== "done" && taskStatus !== "error";

  return (
    <div>
      <h1>Analyse d'une vidéo</h1>
      <p style={{ color: "var(--text-muted)", marginTop: 0, marginBottom: "1.5rem" }}>
        Upload une vidéo pour suivre chaque fruit avec un ID stable.
      </p>

      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <FileDropzone
          accept="video/*"
          file={file}
          onFileSelect={handleFileSelect}
          icon="🎥"
          hint="MP4, MOV ou AVI — ou clique pour parcourir"
        />
        <button
          className="btn btn-primary"
          onClick={handleAnalyze}
          disabled={!file || isProcessing}
          style={{ marginTop: "1rem" }}
        >
          Analyser
        </button>
      </div>

      {error && <p style={{ color: "var(--rejected)" }}>{error}</p>}

      {isProcessing && (
        <p style={{ color: "var(--text-muted)" }}>
          ⏳ Traitement en cours (statut : {taskStatus})... Cette page se met à jour automatiquement.
        </p>
      )}

      {taskStatus === "done" && fruits && (
        <div>
          <h2>Résultat — {fruits.length} fruit(s) unique(s) suivi(s)</h2>

          {videoUrl && (
            <video
              src={getStaticUrl(videoUrl)}
              controls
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
          {fruits.map((fruit) => (
            <details key={fruit.fruit_index} className="fruit-detail" data-status={fruit.status}>
              <summary>
                Fruit (ID {fruit.fruit_index}){" "}
                <span className={`status-badge ${STATUS_CLASS[fruit.status]}`}>{fruit.status}</span>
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