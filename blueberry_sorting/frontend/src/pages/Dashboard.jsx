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
  "Accepté": "#2F9E44",
  "Rejeté": "#E03131",
  "Détection incomplète": "#F08C00",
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
  if (error) return <p style={{ color: "var(--rejected)" }}>{error}</p>;
  if (records.length === 0) {
    return <p>Aucune analyse enregistrée pour l'instant. Va sur la page Analyse pour commencer.</p>;
  }

  const filteredRecords = records.filter((r) => {
    const recordDate = r.created_at.split("T")[0];
    if (startDate && recordDate < startDate) return false;
    if (endDate && recordDate > endDate) return false;
    return true;
  });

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

  const reasonsCount = {};
  filteredRecords
    .filter((r) => r.status === "Rejeté" && r.reasons)
    .forEach((r) => {
      r.reasons.split(" | ").forEach((reason) => {
        reasonsCount[reason] = (reasonsCount[reason] || 0) + 1;
      });
    });
  const reasonsData = Object.entries(reasonsCount).map(([reason, count]) => ({ reason, count }));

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
    <div>
      <h1>Dashboard de suivi</h1>
      <p style={{ color: "var(--text-muted)", marginTop: 0, marginBottom: "1.5rem" }}>
        Vue d'ensemble des sessions de tri et des tendances de qualité.
      </p>

      <div style={{ display: "flex", gap: "1rem", alignItems: "center", marginBottom: "1.5rem", flexWrap: "wrap" }}>
        <a href="http://localhost:8000/api/export-csv" className="btn btn-primary" style={{ textDecoration: "none" }}>
          ⬇ Exporter en CSV
        </a>
        <label style={{ fontSize: "0.9rem", color: "var(--text-muted)" }}>
          Du{" "}
          <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
        </label>
        <label style={{ fontSize: "0.9rem", color: "var(--text-muted)" }}>
          Au{" "}
          <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
        </label>
        {(startDate || endDate) && (
          <button className="btn btn-secondary" onClick={() => { setStartDate(""); setEndDate(""); }}>
            Réinitialiser
          </button>
        )}
      </div>

      <div style={{ display: "flex", gap: "1rem", marginBottom: "1.5rem", flexWrap: "wrap" }}>
        <Metric label="Sessions analysées" value={totalSessions} />
        <Metric label="Fruits analysés" value={totalFruits} />
        <Metric label="Taux d'acceptation" value={`${acceptanceRate}%`} />
        <Metric label="Détection incomplète" value={incomplete} />
      </div>

      <div style={{ display: "flex", gap: "1.5rem", flexWrap: "wrap", marginBottom: "1.5rem" }}>
        <div className="card">
          <h3>Répartition des statuts</h3>
          <PieChart width={340} height={280}>
            <Pie data={statusData} dataKey="value" nameKey="name" outerRadius={95} label>
              {statusData.map((entry) => (
                <Cell key={entry.name} fill={STATUS_COLORS[entry.name]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </div>

        <div className="card">
          <h3>Causes de rejet</h3>
          {reasonsData.length > 0 ? (
            <BarChart width={380} height={280} data={reasonsData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis type="number" />
              <YAxis type="category" dataKey="reason" width={150} />
              <Tooltip />
              <Bar dataKey="count" fill="var(--bloom)" radius={[0, 4, 4, 0]} />
            </BarChart>
          ) : (
            <p style={{ color: "var(--text-muted)" }}>Aucun fruit rejeté pour l'instant.</p>
          )}
        </div>
      </div>

      <div className="card">
        <h3>Taux d'acceptation par jour</h3>
        {dailyData.length > 1 ? (
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={dailyData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="date" />
              <YAxis unit="%" />
              <Tooltip />
              <Line type="monotone" dataKey="acceptance_rate" stroke="var(--bloom)" strokeWidth={2} dot={{ fill: "var(--bloom)" }} />
            </LineChart>
          </ResponsiveContainer>
        ) : (
          <p style={{ color: "var(--text-muted)" }}>
            Pas assez de données pour afficher une tendance (au moins 2 jours différents nécessaires).
          </p>
        )}
      </div>
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div className="stat-card">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
    </div>
  );
}