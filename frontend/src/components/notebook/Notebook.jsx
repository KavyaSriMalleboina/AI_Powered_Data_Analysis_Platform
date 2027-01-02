import { useEffect, useRef, useState } from "react";
import TextCell from "./TextCell";
import CodeCell from "./CodeCell";
import {
    getCells,
    createCell,
    updateCell,
    deleteCell,
    reorderCells,
    runCell,
} from "../../services/api";

export default function Notebook({ workspaceId }) {
    const [cells, setCells] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [saveStatuses, setSaveStatuses] = useState({});
    const [runningIds, setRunningIds] = useState({});

    // Track debounce timers and latest request ID per cell
    const timersRef = useRef({});
    const seqRef = useRef({});

    useEffect(() => {
        if (!workspaceId) {
            setCells([]);
            return;
        }

        let cancelled = false;
        const loadCells = async () => {
            setLoading(true);
            setError("");
            setSaveStatuses({});
            try {
                const data = await getCells(workspaceId);
                if (!cancelled) setCells(data);
            } catch (err) {
                if (!cancelled) setError(err.message);
            } finally {
                if (!cancelled) setLoading(false);
            }
        };

        loadCells();

        return () => {
            cancelled = true;
            Object.values(timersRef.current).forEach(clearTimeout);
            timersRef.current = {};
        };
    }, [workspaceId]);

    const handleAddCell = async (cellType) => {
        setError("");
        try {
            const created = await createCell(workspaceId, cellType, "");
            setCells((prev) => [...prev, created]);
        } catch (err) {
            setError(err.message);
        }
    };

    const handleRunCell = async (cellId, code) => {
        if (timersRef.current[cellId]) {
            clearTimeout(timersRef.current[cellId]);
            delete timersRef.current[cellId];
        }

        setRunningIds((prev) => ({ ...prev, [cellId]: true }));
        setError("");

        try {
            const result = await runCell(cellId, code);
            setCells((prev) =>
                prev.map((c) =>
                    c.id === cellId
                        ? { ...c, content: code, latest_result: result }
                        : c
                )
            );
            setSaveStatuses((prev) => ({ ...prev, [cellId]: "saved" }));
        } catch (err) {
            setCells((prev) =>
                prev.map((c) =>
                    c.id === cellId
                        ? {
                              ...c,
                              latest_result: {
                                  status: "error",
                                  output_type: "error",
                                  output_data: err.message,
                              },
                          }
                        : c
                )
            );
        } finally {
            setRunningIds((prev) => ({ ...prev, [cellId]: false }));
        }
    };

    const handleContentChange = (cellId, newContent) => {
        setCells((prev) =>
            prev.map((c) => (c.id === cellId ? { ...c, content: newContent } : c))
        );
        setSaveStatuses((prev) => ({ ...prev, [cellId]: "saving" }));

        if (timersRef.current[cellId]) {
            clearTimeout(timersRef.current[cellId]);
        }

        const nextSeq = (seqRef.current[cellId] || 0) + 1;
        seqRef.current[cellId] = nextSeq;

        timersRef.current[cellId] = setTimeout(async () => {
            try {
                const updated = await updateCell(cellId, newContent);
                if (seqRef.current[cellId] === nextSeq) {
                    setCells((prev) =>
                        prev.map((c) =>
                            c.id === cellId ? { ...c, updated_at: updated.updated_at } : c
                        )
                    );
                    setSaveStatuses((prev) => ({ ...prev, [cellId]: "saved" }));
                }
            } catch {
                if (seqRef.current[cellId] === nextSeq) {
                    setSaveStatuses((prev) => ({ ...prev, [cellId]: "error" }));
                }
            }
        }, 650);
    };

    const handleDeleteCell = async (cellId) => {
        if (timersRef.current[cellId]) {
            clearTimeout(timersRef.current[cellId]);
            delete timersRef.current[cellId];
        }

        setError("");
        try {
            await deleteCell(cellId);
            setCells((prev) =>
                prev
                    .filter((c) => c.id !== cellId)
                    .map((c, idx) => ({ ...c, position: idx + 1 }))
            );
        } catch (err) {
            setError(err.message);
        }
    };

    const handleMove = async (fromIndex, toIndex) => {
        if (toIndex < 0 || toIndex >= cells.length) return;

        const reordered = [...cells];
        const [moved] = reordered.splice(fromIndex, 1);
        reordered.splice(toIndex, 0, moved);

        setCells(reordered.map((c, idx) => ({ ...c, position: idx + 1 })));
        setError("");

        try {
            const updated = await reorderCells(
                workspaceId,
                reordered.map((c) => c.id)
            );
            setCells(updated);
        } catch (err) {
            setError(err.message);
            const fallback = await getCells(workspaceId).catch(() => null);
            if (fallback) setCells(fallback);
        }
    };

    return (
        <section className="nb-section">
            <div className="nb-header">
                <h3>Notebook</h3>
                <span className="ds-badge">
                    {cells.length} {cells.length === 1 ? "cell" : "cells"}
                </span>
            </div>

            {error && <div className="ws-error-banner">{error}</div>}

            {loading ? (
                <div className="ds-loading">Loading notebook...</div>
            ) : (
                <>
                    <div className="nb-list">
                        {cells.length === 0 ? (
                            <div className="nb-empty">
                                No cells yet. Add a text cell for notes or a code cell for analysis.
                            </div>
                        ) : (
                            cells.map((cell, index) =>
                                cell.cell_type === "text" ? (
                                    <TextCell
                                        key={cell.id}
                                        cell={cell}
                                        index={index}
                                        total={cells.length}
                                        saveStatus={saveStatuses[cell.id]}
                                        onChange={handleContentChange}
                                        onMoveUp={() => handleMove(index, index - 1)}
                                        onMoveDown={() => handleMove(index, index + 1)}
                                        onDelete={() => handleDeleteCell(cell.id)}
                                    />
                                ) : (
                                    <CodeCell
                                        key={cell.id}
                                        cell={cell}
                                        index={index}
                                        total={cells.length}
                                        saveStatus={saveStatuses[cell.id]}
                                        running={Boolean(runningIds[cell.id])}
                                        onChange={handleContentChange}
                                        onRun={handleRunCell}
                                        onMoveUp={() => handleMove(index, index - 1)}
                                        onMoveDown={() => handleMove(index, index + 1)}
                                        onDelete={() => handleDeleteCell(cell.id)}
                                    />
                                )
                            )
                        )}
                    </div>

                    <div className="nb-add-bar">
                        <button
                            type="button"
                            className="ws-btn-ghost"
                            onClick={() => handleAddCell("text")}
                        >
                            + Add Text Cell
                        </button>
                        <button
                            type="button"
                            className="ws-btn-primary"
                            onClick={() => handleAddCell("code")}
                        >
                            + Add Code Cell
                        </button>
                    </div>
                </>
            )}
        </section>
    );
}