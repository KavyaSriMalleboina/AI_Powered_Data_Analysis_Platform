import { useState } from "react";
import { uploadDataset } from "../../services/api";

function formatFileSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function UploadPanel({ workspaceId, onUploadSuccess }) {
    const [selectedFile, setSelectedFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState("");

    const handleFileChange = (e) => {
        setError("");
        const file = e.target.files?.[0] || null;
        setSelectedFile(file);
    };

    const handleUpload = async () => {
        if (!selectedFile) {
            setError("Please select a CSV file first.");
            return;
        }

        setUploading(true);
        setError("");
        try {
            const dataset = await uploadDataset(workspaceId, selectedFile);
            setSelectedFile(null);
            onUploadSuccess(dataset);
        } catch (err) {
            setError(err.message || "Upload failed. Please try again.");
        } finally {
            setUploading(false);
        }
    };

    return (
        <div className="ds-upload-card">
            <h3>Upload a Dataset</h3>
            <p className="ds-muted">
                Upload a CSV file (max 20 MB) to preview rows and generate a profile.
            </p>

            {error && <div className="ws-error-banner">{error}</div>}

            <div className="ds-upload-controls">
                <input
                    type="file"
                    accept=".csv,text/csv"
                    onChange={handleFileChange}
                    disabled={uploading}
                />

                {selectedFile && (
                    <div className="ds-file-info">
                        <span><strong>File:</strong> {selectedFile.name}</span>
                        <span><strong>Size:</strong> {formatFileSize(selectedFile.size)}</span>
                    </div>
                )}

                <button
                    type="button"
                    className="ws-btn-primary"
                    onClick={handleUpload}
                    disabled={!selectedFile || uploading}
                >
                    {uploading ? "Uploading..." : "Upload CSV"}
                </button>
            </div>
        </div>
    );
}