export default function CellOutput({ result }) {
    if (!result) return null;

    const { status, output_type, output_data } = result;

    if (status === "error" || output_type === "error") {
        return (
            <div className="nb-output nb-output-error" role="alert">
                <strong>Error:</strong> {String(output_data)}
            </div>
        );
    }

    if (output_type === "number") {
        return (
            <div className="nb-output nb-output-number">
                {output_data === null || output_data === undefined
                    ? "null"
                    : Number(output_data).toLocaleString(undefined, {
                          maximumFractionDigits: 4,
                      })}
            </div>
        );
    }

    if (output_type === "text") {
        return (
            <pre className="nb-output nb-output-text">{String(output_data)}</pre>
        );
    }

    if (output_type === "table" && output_data?.columns && output_data?.rows) {
        return (
            <div className="nb-output nb-output-table-wrap">
                <table className="ds-table nb-output-table">
                    <thead>
                        <tr>
                            {output_data.columns.map((col) => (
                                <th key={col}>{col}</th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {output_data.rows.map((row, rIdx) => (
                            <tr key={rIdx}>
                                {row.map((cell, cIdx) => (
                                    <td key={cIdx}>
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
        );
    }

    return null;
}