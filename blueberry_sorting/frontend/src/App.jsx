// Composant racine : gère le routing et le layout général (sidebar + contenu).
// À placer dans frontend/src/App.jsx (remplace le contenu existant)

import { BrowserRouter, Routes, Route } from "react-router-dom";
import Sidebar from "./components/sidebar";
import Analyse from "./pages/analyse";
import Video from "./pages/video";
import Dashboard from "./pages/dashboard";
import Settings from "./pages/settings";

function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Analyse />} />
            <Route path="/video" element={<Video />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/settings" element={<Settings />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;