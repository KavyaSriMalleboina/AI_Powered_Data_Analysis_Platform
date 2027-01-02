import CellOutput from "./CellOutput";

export default function CodeCell({
    cell,
    index,
    total,
    saveStatus,
    running,
    onChange,
    onRun,
    onMoveUp,
    onMoveDown,
    onDelete,
}) {
    return (
        <div className="nb-cell nb-code-cell">
            <div className="nb-cell-toolbar">
                <div className="nb-cell-meta">
                    <span className="nb-cell-type code">CODE</span>
                    {saveStatus && (
                        <span className={`nb-save-status ${saveStatus}`}>
                            {saveStatus === "saving" && "Saving..."}
                            {saveStatus === "saved" && "Saved"}
                            {saveStatus === "error" && "Save failed"}
                        </span>
                    )}
                    {running ? (
                        <span className="nb-exec-status running">Running...</span>
                    ) : cell.latest_result ? (
                        <span className={`nb-exec-status ${cell.latest_result.status}`}>
                            {cell.latest_result.status === "success" ? "Executed" : "Error"}
                        </span>
                    ) : null}
                </div>

                <div className="nb-cell-actions">
                    <button
                        type="button"
                        className="nb-run-btn"
                        onClick={() => onRun(cell.id, cell.content)}
                        disabled={running}
                    >
                        {running ? "Running..." : "▶ Run"}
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

            <textarea
                className="nb-code-input"
                value={cell.content}
                onChange={(e) => onChange(cell.id, e.target.value)}
                placeholder="df.head()"
                spellCheck={false}
                rows={Math.max(2, (cell.content.split("\n").length || 1) + 1)}
            />

            <CellOutput result={cell.latest_result} />
        </div>
    );
}