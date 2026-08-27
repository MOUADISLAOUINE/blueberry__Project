// Page Dashboard : statistiques et tendances à partir des données stockées.
// À placer dans frontend/src/pages/Dashboard.jsx

import { useState, useEffect } from "react";
import {
  PieChart, Pie, Cell, Tooltip, Legend,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
  LineChart, Line, ResponsiveContainer,
} from "recharts";
import { getDashboardStats } from "../api";

const STATUS_COLORS = {
  "Accepté": "#00C800",
  "Rejeté": "#FF0000",
  "Détection incomplète": "#FFA500",
};

export default function Dashboard() {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  useEffect(() => {
    getDashboardStats()
      .then((data) => setRecords(data.records))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Chargement...</p>;
  if (error) return <p style={{ color: "red" }}>{error}</p>;
  if (records.length === 0) {
    return <p>Aucune analyse enregistrée pour l'instant. Va sur la page Analyse pour commencer.</p>;
  }

  // --- Filtrage par date (appliqué avant tous les calculs) ---
  const filteredRecords = records.filter((r) => {
    const recordDate = r.created_at.split("T")[0];
    if (startDate && recordDate < startDate) return false;
    if (endDate && recordDate > endDate) return false;
    return true;
  });

  // --- Calculs des statistiques (à partir des données filtrées) ---
  const totalFruits = filteredRecords.length;
  const sessionIds = new Set(filteredRecords.map((r) => r.session_id));
  const totalSessions = sessionIds.size;
  const accepted = filteredRecords.filter((r) => r.status === "Accepté").length;
  const rejected = filteredRecords.filter((r) => r.status === "Rejeté").length;
  const incomplete = filteredRecords.filter((r) => r.status === "Détection incomplète").length;
  const acceptanceRate = totalFruits > 0 ? ((accepted / totalFruits) * 100).toFixed(1) : 0;

  const statusData = [
    { name: "Accepté", value: accepted },
    { name: "Rejeté", value: rejected },
    { name: "Détection incomplète", value: incomplete },
  ].filter((d) => d.value > 0);

  // Causes de rejet (les raisons sont stockées séparées par " | ")
  const reasonsCount = {};
  filteredRecords
    .filter((r) => r.status === "Rejeté" && r.reasons)
    .forEach((r) => {
      r.reasons.split(" | ").forEach((reason) => {
        reasonsCount[reason] = (reasonsCount[reason] || 0) + 1;
      });
    });
  const reasonsData = Object.entries(reasonsCount).map(([reason, count]) => ({ reason, count }));

  // Tendance par jour
  const dailyMap = {};
  filteredRecords.forEach((r) => {
    const date = r.created_at.split("T")[0];
    if (!dailyMap[date]) dailyMap[date] = { total: 0, accepted: 0 };
    dailyMap[date].total += 1;
    if (r.status === "Accepté") dailyMap[date].accepted += 1;
  });
  const dailyData = Object.entries(dailyMap)
    .map(([date, v]) => ({ date, acceptance_rate: ((v.accepted / v.total) * 100).toFixed(1) }))
    .sort((a, b) => a.date.localeCompare(b.date));

  return (
    <div style={{ maxWidth: "1100px", margin: "0 auto" }}>
      <h1>📊 Dashboard de suivi</h1>

      <a
        href="http://localhost:8000/api/export-csv"
        style={{
          display: "inline-block",
          padding: "0.5rem 1rem",
          backgroundColor: "#2e7d32",
          color: "white",
          textDecoration: "none",
          borderRadius: "6px",
          marginBottom: "1rem",
        }}
      >
        ⬇️ Exporter en CSV
      </a>

      <div style={{ display: "flex", gap: "1rem", alignItems: "center", marginBottom: "1.5rem" }}>
        <label>
          Du :{" "}
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
        </label>
        <label>
          Au :{" "}
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </label>
        {(startDate || endDate) && (
          <button onClick={() => { setStartDate(""); setEndDate(""); }}>
            Réinitialiser
          </button>
        )}
      </div>

      <div style={{ display: "flex", gap: "2rem", margin: "1.5rem 0" }}>
        <Metric label="Sessions analysées" value={totalSessions} />
        <Metric label="Fruits analysés" value={totalFruits} />
        <Metric label="Taux d'acceptation" value={`${acceptanceRate}%`} />
        <Metric label="Détection incomplète" value={incomplete} />
      </div>

      <div style={{ display: "flex", gap: "3rem", flexWrap: "wrap" }}>
        <div>
          <h3>Répartition des statuts</h3>
          <PieChart width={350} height={300}>
            <Pie data={statusData} dataKey="value" nameKey="name" outerRadius={100} label>
              {statusData.map((entry) => (
                <Cell key={entry.name} fill={STATUS_COLORS[entry.name]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </div>

        <div>
          <h3>Causes de rejet</h3>
          {reasonsData.length > 0 ? (
            <BarChart width={400} height={300} data={reasonsData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis type="category" dataKey="reason" width={150} />
              <Tooltip />
              <Bar dataKey="count" fill="#FF6B6B" />
            </BarChart>
          ) : (
            <p>Aucun fruit rejeté pour l'instant.</p>
          )}
        </div>
      </div>

      <h3 style={{ marginTop: "2rem" }}>Taux d'acceptation par jour</h3>
      {dailyData.length > 1 ? (
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={dailyData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis unit="%" />
            <Tooltip />
            <Line type="monotone" dataKey="acceptance_rate" stroke="#2e7d32" />
          </LineChart>
        </ResponsiveContainer>
      ) : (
        <p>Pas assez de données pour afficher une tendance (au moins 2 jours différents nécessaires).</p>
      )}
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div style={{ border: "1px solid #ddd", borderRadius: "8px", padding: "1rem", minWidth: "150px" }}>
      <div style={{ fontSize: "0.85rem", color: "#666" }}>{label}</div>
      <div style={{ fontSize: "1.5rem", fontWeight: "bold" }}>{value}</div>
    </div>
  );
}