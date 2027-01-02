import { useEffect, useState } from "react";
import Topbar from "../components/layout/Topbar";
import Sidebar from "../components/layout/Sidebar";
import UploadPanel from "../components/dataset/UploadPanel";
import DataPreview from "../components/dataset/DataPreview";
import ProfilePanel from "../components/dataset/ProfilePanel";
import Notebook from "../components/notebook/Notebook";
import {
    getWorkspaces,
    createWorkspace,
    renameWorkspace,
    deleteWorkspace,
    getWorkspaceDataset,
    getDatasetPreview,
    getDatasetProfile,
    deleteDataset,
} from "../services/api";
import "../styles/WorkspacePage.css";

export default function WorkspacePage() {
    const [workspaces, setWorkspaces] = useState([]);
    const [activeWorkspace, setActiveWorkspace] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [pendingDelete, setPendingDelete] = useState(null);

    // Dataset state for the active workspace
    const [dataset, setDataset] = useState(null);
    const [preview, setPreview] = useState(null);
    const [profile, setProfile] = useState(null);
    const [datasetLoading, setDatasetLoading] = useState(false);
    const [activeTab, setActiveTab] = useState("preview");

    useEffect(() => {
        const load = async () => {
            try {
                const data = await getWorkspaces();
                setWorkspaces(data);
                setActiveWorkspace(data[0] || null);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        load();
    }, []);

    // Load dataset metadata, preview, and profile when active workspace changes
    useEffect(() => {
        if (!activeWorkspace) {
            setDataset(null);
            setPreview(null);
            setProfile(null);
            return;
        }

        let cancelled = false;
        const loadDataset = async () => {
            setDatasetLoading(true);
            setError("");
            setDataset(null);
            setPreview(null);
            setProfile(null);

            try {
                const meta = await getWorkspaceDataset(activeWorkspace.id);
                if (cancelled) return;

                setDataset(meta);
                if (meta) {
                    const [previewData, profileData] = await Promise.all([
                        getDatasetPreview(meta.id),
                        getDatasetProfile(meta.id),
                    ]);
                    if (cancelled) return;
                    setPreview(previewData);
                    setProfile(profileData);
                }
            } catch (err) {
                if (!cancelled) setError(err.message);
            } finally {
                if (!cancelled) setDatasetLoading(false);
            }
        };

        loadDataset();
        return () => {
            cancelled = true;
        };
    }, [activeWorkspace?.id]);

    const handleUploadSuccess = async (uploadedDataset) => {
        setDataset(uploadedDataset);
        setDatasetLoading(true);
        setError("");
        try {
            const [previewData, profileData] = await Promise.all([
                getDatasetPreview(uploadedDataset.id),
                getDatasetProfile(uploadedDataset.id),
            ]);
            setPreview(previewData);
            setProfile(profileData);
            setActiveTab("preview");
        } catch (err) {
            setError(err.message);
        } finally {
            setDatasetLoading(false);
        }
    };

    const handleDeleteDataset = async () => {
        if (!dataset) return;
        const confirmed = window.confirm(
            `Delete dataset "${dataset.filename}"? This will remove both the record and stored file.`
        );
        if (!confirmed) return;

        setError("");
        try {
            await deleteDataset(dataset.id);
            setDataset(null);
            setPreview(null);
            setProfile(null);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleCreate = async (title) => {
        setError("");
        try {
            const created = await createWorkspace(title);
            setWorkspaces((prev) => [created, ...prev]);
            setActiveWorkspace(created);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleRename = async (id, title) => {
        setError("");
        try {
            const updated = await renameWorkspace(id, title);
            setWorkspaces((prev) =>
                prev
                    .map((ws) => (ws.id === id ? updated : ws))
                    .sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
            );
            if (activeWorkspace?.id === id) {
                setActiveWorkspace(updated);
            }
        } catch (err) {
            setError(err.message);
        }
    };

    const handleConfirmDelete = async () => {
        if (!pendingDelete) return;
        setError("");
        try {
            await deleteWorkspace(pendingDelete.id);
            const remaining = workspaces.filter((ws) => ws.id !== pendingDelete.id);
            setWorkspaces(remaining);
            if (activeWorkspace?.id === pendingDelete.id) {
                setActiveWorkspace(remaining[0] || null);
            }
        } catch (err) {
            setError(err.message);
        } finally {
            setPendingDelete(null);
        }
    };

    return (
        <div className="ws-shell">
            <Topbar activeWorkspace={activeWorkspace} />

            <div className="ws-body">
                <Sidebar
                    workspaces={workspaces}
                    activeWorkspaceId={activeWorkspace?.id}
                    onSelect={setActiveWorkspace}
                    onCreate={handleCreate}
                    onRename={handleRename}
                    onDeleteRequest={setPendingDelete}
                />

                <main className="ws-main">
                    {error && <div className="ws-error-banner">{error}</div>}

                    {loading ? (
                        <div className="ws-placeholder">Loading workspaces...</div>
                    ) : activeWorkspace ? (
                        <div className="ws-content-wide">
                            <div className="ws-workspace-header">
                                <div>
                                    <h1>{activeWorkspace.title}</h1>
                                    <p className="ws-meta">
                                        Last updated:{" "}
                                        {new Date(activeWorkspace.updated_at).toLocaleString()}
                                    </p>
                                </div>

                                {dataset && (
                                    <div className="ds-header-meta">
                                        <span className="ds-filename-pill">
                                            {dataset.filename} ({dataset.row_count.toLocaleString()} × {dataset.column_count})
                                        </span>
                                        <button
                                            type="button"
                                            className="ws-btn-danger-outline"
                                            onClick={handleDeleteDataset}
                                        >
                                            Delete Dataset
                                        </button>
                                    </div>
                                )}
                            </div>

                            {datasetLoading ? (
                                <div className="ds-loading">Loading dataset...</div>
                            ) : !dataset ? (
                                <UploadPanel
                                    workspaceId={activeWorkspace.id}
                                    onUploadSuccess={handleUploadSuccess}
                                />
                            ) : (
                                <>
                                    <div className="ds-tabs">
                                        <button
                                            type="button"
                                            className={`ds-tab ${activeTab === "preview" ? "active" : ""}`}
                                            onClick={() => setActiveTab("preview")}
                                        >
                                            Preview
                                        </button>
                                        <button
                                            type="button"
                                            className={`ds-tab ${activeTab === "profile" ? "active" : ""}`}
                                            onClick={() => setActiveTab("profile")}
                                        >
                                            Profile
                                        </button>
                                    </div>

                                    {activeTab === "preview" ? (
                                        <DataPreview preview={preview} />
                                    ) : (
                                        <ProfilePanel profile={profile} />
                                    )}
                                </>
                            )}
                            <Notebook workspaceId={activeWorkspace.id} />
                        </div>
                    ) : (
                        <div className="ws-placeholder">
                            <h2>No workspace selected</h2>
                            <p>Create your first workspace in the sidebar to get started.</p>
                        </div>
                    )}
                </main>
            </div>

            {pendingDelete && (
                <div className="ws-modal-backdrop">
                    <div className="ws-modal">
                        <h3>Delete workspace?</h3>
                        <p>
                            Are you sure you want to delete{" "}
                            <strong>{pendingDelete.title}</strong>? This cannot be undone.
                        </p>
                        <div className="ws-modal-actions">
                            <button
                                type="button"
                                className="ws-btn-ghost"
                                onClick={() => setPendingDelete(null)}
                            >
                                Cancel
                            </button>
                            <button
                                type="button"
                                className="ws-btn-danger"
                                onClick={handleConfirmDelete}
                            >
                                Delete
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}