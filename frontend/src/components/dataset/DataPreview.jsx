export default function DataPreview({ preview }) {
    if (!preview) return null;

    return (
        <section className="ds-section">
            <div className="ds-section-header">
                <h3>Data Preview</h3>
                <span className="ds-badge">
                    Showing {preview.rows.length} of {preview.total_rows.toLocaleString()} rows
                    {" • "}
                    {preview.total_columns} columns
                </span>
            </div>

            <div className="ds-table-scroll">
                <table className="ds-table">
                    <thead>
                        <tr>
                            <th className="ds-row-index">#</th>
                            {preview.columns.map((col) => (
                                <th key={col}>{col}</th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {preview.rows.map((row, rowIdx) => (
                            <tr key={rowIdx}>
                                <td className="ds-row-index">{rowIdx + 1}</td>
                                {row.map((cell, colIdx) => (
                                    <td key={colIdx}>
                                        {cell === null || cell === undefined ? (
                                            <span className="ds-null">null</span>
                                        ) : (
                                            String(cell)
                                        )}
                                    </td>
                                ))}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </section>
    );
}