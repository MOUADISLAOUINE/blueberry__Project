// Sidebar de navigation.
// À placer dans frontend/src/components/Sidebar.jsx
// (renomme/supprime l'ancien Navbar.jsx pour éviter la confusion)

import { Link, useLocation } from "react-router-dom";

const LINKS = [
  { to: "/", label: "Analyse photo", icon: "🔍" },
  { to: "/video", label: "Analyse vidéo", icon: "🎥" },
  { to: "/dashboard", label: "Dashboard", icon: "📊" },
  { to: "/settings", label: "Réglages", icon: "⚙️" },
];

export default function Sidebar() {
  const location = useLocation();

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">🫐 Tri de myrtilles</div>
      {LINKS.map((link) => (
        <Link
          key={link.to}
          to={link.to}
          className={`sidebar-link ${location.pathname === link.to ? "active" : ""}`}
        >
          <span>{link.icon}</span>
          <span>{link.label}</span>
        </Link>
      ))}
    </aside>
  );
}