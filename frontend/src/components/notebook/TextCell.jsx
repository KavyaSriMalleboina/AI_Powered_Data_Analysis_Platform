import { useState } from "react";
import ReactMarkdown from "react-markdown";

export default function TextCell({
    cell,
    index,
    total,
    saveStatus,
    onChange,
    onMoveUp,
    onMoveDown,
    onDelete,
}) {
    const [editing, setEditing] = useState(!cell.content);

    return (
        <div className="nb-cell nb-text-cell">
            <div className="nb-cell-toolbar">
                <div className="nb-cell-meta">
                    <span className="nb-cell-type">TEXT</span>
                    {saveStatus && (
                        <span className={`nb-save-status ${saveStatus}`}>
                            {saveStatus === "saving" && "Saving..."}
                            {saveStatus === "saved" && "Saved"}
                            {saveStatus === "error" && "Save failed"}
                        </span>
                    )}
                </div>

                <div className="nb-cell-actions">
                    <button
                        type="button"
                        className="nb-icon-btn"
                        onClick={() => setEditing((prev) => !prev)}
                    >
                        {editing ? "Preview" : "Edit"}
                    </button>
                    <button
                        type="button"
                        className="nb-icon-btn"
                        onClick={onMoveUp}
                        disabled={index === 0}
                        title="Move up"
                    >
                        ↑
                    </button>
                    <button
                        type="button"
                        className="nb-icon-btn"
                        onClick={onMoveDown}
                        disabled={index === total - 1}
                        title="Move down"
                    >
                        ↓
                    </button>
                    <button
                        type="button"
                        className="nb-icon-btn danger"
                        onClick={onDelete}
                        title="Delete cell"
                    >
                        Delete
                    </button>
                </div>
            </div>

            {editing ? (
                <textarea
                    className="nb-textarea"
                    value={cell.content}
                    onChange={(e) => onChange(cell.id, e.target.value)}
                    placeholder="Write notes or Markdown (e.g. # Heading, **bold**, - list)..."
                    rows={Math.max(3, (cell.content.split("\n").length || 1) + 1)}
                />
            ) : (
                <div
                    className="nb-markdown-preview"
                    onDoubleClick={() => setEditing(true)}
                    title="Double-click to edit"
                >
                    {cell.content.trim() ? (
                        <ReactMarkdown>{cell.content}</ReactMarkdown>
                    ) : (
                        <span className="nb-empty-text">Empty text cell. Click Edit to write notes.</span>
                    )}
                </div>
            )}
        </div>
    );
}