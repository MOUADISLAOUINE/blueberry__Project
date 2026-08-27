// Menu de navigation entre les pages.
// À placer dans frontend/src/components/Navbar.jsx

import { Link, useLocation } from "react-router-dom";

export default function Navbar() {
  const location = useLocation();

  const linkStyle = (path) => ({
    marginRight: "1.5rem",
    textDecoration: "none",
    fontWeight: location.pathname === path ? "bold" : "normal",
    color: location.pathname === path ? "#2e7d32" : "#333",
  });

  return (
    <nav style={{ padding: "1rem", borderBottom: "1px solid #ddd", marginBottom: "2rem" }}>
      <span style={{ fontSize: "1.3rem", marginRight: "2rem" }}>🫐 Tri de myrtilles</span>
      <Link to="/" style={linkStyle("/")}>Analyse photo</Link>
      <Link to="/video" style={linkStyle("/video")}>Analyse vidéo</Link>
      <Link to="/dashboard" style={linkStyle("/dashboard")}>Dashboard</Link>
    </nav>
  );
}