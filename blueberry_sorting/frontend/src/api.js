// Centralise tous les appels au backend FastAPI.
// À placer dans frontend/src/api.js

const API_ORIGIN = "http://localhost:8000";
const API_BASE_URL = `${API_ORIGIN}/api`;

// Construit l'URL complète d'un fichier statique (image/vidéo annotée)
// à partir du chemin relatif renvoyé par l'API (ex: "/static/outputs/image_1.jpg")
export function getStaticUrl(relativePath) {
  return `${API_ORIGIN}${relativePath}`;
}

export async function analyzeImage(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/analyze-image`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error("Échec de l'analyse de l'image");
  }
  return response.json();
}

export async function analyzeVideo(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/analyze-video`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error("Échec du lancement de l'analyse vidéo");
  }
  return response.json();
}

export async function getTaskStatus(taskId) {
  const response = await fetch(`${API_BASE_URL}/task-status/${taskId}`);
  if (!response.ok) {
    throw new Error("Impossible de récupérer le statut de la tâche");
  }
  return response.json();
}

export async function getDashboardStats() {
  const response = await fetch(`${API_BASE_URL}/dashboard-stats`);
  if (!response.ok) {
    throw new Error("Impossible de récupérer les statistiques");
  }
  return response.json();
}

export async function getSettings() {
  const response = await fetch(`${API_BASE_URL}/settings`);
  if (!response.ok) {
    throw new Error("Impossible de récupérer les réglages");
  }
  return response.json();
}

export async function updateSettings(settings) {
  const response = await fetch(`${API_BASE_URL}/settings`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(settings),
  });
  if (!response.ok) {
    throw new Error("Échec de la mise à jour des réglages");
  }
  return response.json();
}