// Composant racine : gère le routing entre les pages.
// À placer dans frontend/src/App.jsx (remplace le contenu existant)

import { BrowserRouter, Routes, Route } from "react-router-dom";
import Navbar from "./components/navbar";
import Analyse from "./pages/Analyse";

// Video et Dashboard seront ajoutés aux prochaines étapes
import Video from "./pages/video";
import Dashboard from "./pages/dashboard";

function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <div style={{ padding: "0 1rem" }}>
        <Routes>
          <Route path="/" element={<Analyse />} />
          {<Route path="/video" element={<Video />} /> }
          {<Route path="/dashboard" element={<Dashboard />} /> }
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;