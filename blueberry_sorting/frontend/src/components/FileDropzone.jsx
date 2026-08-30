// Zone d'upload moderne (drag & drop + clic), réutilisable pour image ou vidéo.
// À placer dans frontend/src/components/FileDropzone.jsx

import { useState, useRef } from "react";

export default function FileDropzone({ accept, file, onFileSelect, icon = "📁", hint }) {
  const [isDragOver, setIsDragOver] = useState(false);
  const inputRef = useRef(null);

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    const droppedFile = e.dataTransfer.files?.[0];
    if (droppedFile) onFileSelect(droppedFile);
  };

  const handleChange = (e) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) onFileSelect(selectedFile);
  };

  return (
    <div
      className={`dropzone ${isDragOver ? "dropzone-active" : ""}`}
      onClick={() => inputRef.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
      onDragLeave={() => setIsDragOver(false)}
      onDrop={handleDrop}
    >
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        onChange={handleChange}
        style={{ display: "none" }}
      />

      {file ? (
        <>
          <div className="dropzone-icon">✅</div>
          <div className="dropzone-filename">{file.name}</div>
          <div className="dropzone-hint">Clique ou dépose un autre fichier pour remplacer</div>
        </>
      ) : (
        <>
          <div className="dropzone-icon">{icon}</div>
          <div className="dropzone-title">Dépose ton fichier ici</div>
          <div className="dropzone-hint">{hint || "ou clique pour parcourir"}</div>
        </>
      )}
    </div>
  );
}