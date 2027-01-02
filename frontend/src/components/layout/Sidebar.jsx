import { useState } from "react";

export default function Sidebar({
    workspaces,
    activeWorkspaceId,
    onSelect,
    onCreate,
    onRename,
    onDeleteRequest,
}) {
    const [menuOpenId, setMenuOpenId] = useState(null);
    const [renamingId, setRenamingId] = useState(null);
    const [renameValue, setRenameValue] = useState("");
    const [isCreating, setIsCreating] = useState(false);
    const [newTitle, setNewTitle] = useState("");

    const handleCreateSubmit = async (e) => {
        e.preventDefault();
        const trimmed = newTitle.trim();
        if (!trimmed) return;
        await onCreate(trimmed);
        setNewTitle("");
        setIsCreating(false);
    };

    const startRename = (ws) => {
        setRenamingId(ws.id);
        setRenameValue(ws.title);
        setMenuOpenId(null);
    };

    const handleRenameSubmit = async (e, id) => {
        e.preventDefault();
        const trimmed = renameValue.trim();
        if (!trimmed) {
            setRenamingId(null);
            return;
        }
        await onRename(id, trimmed);
        setRenamingId(null);
    };

    return (
        <aside className="ws-sidebar">
            <div className="ws-sidebar-header">
                <span className="ws-sidebar-label">WORKSPACES</span>
                <button
                    type="button"
                    className="ws-new-btn"
                    onClick={() => setIsCreating(true)}
                >
                    + New Workspace
                </button>
            </div>

            {isCreating && (
                <form className="ws-inline-form" onSubmit={handleCreateSubmit}>
                    <input
                        type="text"
                        placeholder="Workspace name..."
                        value={newTitle}
                        onChange={(e) => setNewTitle(e.target.value)}
                        autoFocus
                        maxLength={150}
                    />
                    <div className="ws-inline-actions">
                        <button type="submit" className="ws-btn-primary">Create</button>
                        <button
                            type="button"
                            className="ws-btn-ghost"
                            onClick={() => {
                                setIsCreating(false);
                                setNewTitle("");
                            }}
                        >
                            Cancel
                        </button>
                    </div>
                </form>
            )}

            <hr className="ws-sidebar-divider" />

            <div className="ws-list">
                {workspaces.length === 0 ? (
                    <div className="ws-sidebar-empty">
                        <p>No workspaces yet.</p>
                        <span>Create your first workspace to start analyzing data.</span>
                    </div>
                ) : (
                    workspaces.map((ws) => (
                        <div
                            key={ws.id}
                            className={`ws-item ${ws.id === activeWorkspaceId ? "active" : ""}`}
                        >
                            {renamingId === ws.id ? (
                                <form
                                    className="ws-rename-form"
                                    onSubmit={(e) => handleRenameSubmit(e, ws.id)}
                                >
                                    <input
                                        type="text"
                                        value={renameValue}
                                        onChange={(e) => setRenameValue(e.target.value)}
                                        onBlur={(e) => handleRenameSubmit(e, ws.id)}
                                        autoFocus
                                        maxLength={150}
                                    />
                                </form>
                            ) : (
                                <>
                                    <button
                                        type="button"
                                        className="ws-item-btn"
                                        onClick={() => onSelect(ws)}
                                    >
                                        {ws.title}
                                    </button>
                                    <div className="ws-item-menu-wrap">
                                        <button
                                            type="button"
                                            className="ws-dots-btn"
                                            onClick={() =>
                                                setMenuOpenId((prev) =>
                                                    prev === ws.id ? null : ws.id
                                                )
                                            }
                                            aria-label="Workspace actions"
                                        >
                                            ⋮
                                        </button>
                                        {menuOpenId === ws.id && (
                                            <div className="ws-context-menu">
                                                <button
                                                    type="button"
                                                    onClick={() => startRename(ws)}
                                                >
                                                    Rename
                                                </button>
                                                <button
                                                    type="button"
                                                    className="danger"
                                                    onClick={() => {
                                                        setMenuOpenId(null);
                                                        onDeleteRequest(ws);
                                                    }}
                                                >
                                                    Delete
                                                </button>
                                            </div>
                                        )}
                                    </div>
                                </>
                            )}
                        </div>
                    ))
                )}
            </div>
        </aside>
    );
}