function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatNum(val) {
    if (val === null || val === undefined) return "—";
    return Number(val).toLocaleString(undefined, { maximumFractionDigits: 4 });
}

export default function ProfilePanel({ profile }) {
    if (!profile) return null;

    const numericCols = profile.columns.filter((c) => c.is_numeric && c.statistics);
    const categoricalCols = profile.columns.filter((c) => !c.is_numeric && c.categorical);

    return (
        <section className="ds-section">
            <h3>Dataset Profile</h3>

            <div className="ds-stats-grid">
                <div className="ds-stat-card">
                    <span className="ds-stat-label">Rows</span>
                    <span className="ds-stat-value">{profile.row_count.toLocaleString()}</span>
                </div>
                <div className="ds-stat-card">
                    <span className="ds-stat-label">Columns</span>
                    <span className="ds-stat-value">{profile.column_count}</span>
                </div>
                <div className="ds-stat-card">
                    <span className="ds-stat-label">Missing Values</span>
                    <span className="ds-stat-value">{profile.total_missing_values.toLocaleString()}</span>
                </div>
                <div className="ds-stat-card">
                    <span className="ds-stat-label">Duplicate Rows</span>
                    <span className="ds-stat-value">
                        {profile.duplicate_rows.toLocaleString()} ({profile.duplicate_percentage}%)
                    </span>
                </div>
                <div className="ds-stat-card">
                    <span className="ds-stat-label">Memory Usage</span>
                    <span className="ds-stat-value">{formatBytes(profile.memory_usage_bytes)}</span>
                </div>
            </div>

            <div className="ds-subsection">
                <h4>Column Information</h4>
                <div className="ds-table-scroll">
                    <table className="ds-table">
                        <thead>
                            <tr>
                                <th>Column</th>
                                <th>Type</th>
                                <th>Missing</th>
                                <th>Missing %</th>
                                <th>Unique</th>
                            </tr>
                        </thead>
                        <tbody>
                            {profile.columns.map((col) => (
                                <tr key={col.name}>
                                    <td><strong>{col.name}</strong></td>
                                    <td><code>{col.dtype}</code></td>
                                    <td>{col.missing_count.toLocaleString()}</td>
                                    <td>{col.missing_percentage}%</td>
                                    <td>{col.unique_count.toLocaleString()}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {numericCols.length > 0 && (
                <div className="ds-subsection">
                    <h4>Numerical Statistics</h4>
                    <div className="ds-table-scroll">
                        <table className="ds-table">
                            <thead>
                                <tr>
                                    <th>Column</th>
                                    <th>Mean</th>
                                    <th>Median</th>
                                    <th>Std Dev</th>
                                    <th>Min</th>
                                    <th>25%</th>
                                    <th>75%</th>
                                    <th>Max</th>
                                </tr>
                            </thead>
                            <tbody>
                                {numericCols.map((col) => (
                                    <tr key={col.name}>
                                        <td><strong>{col.name}</strong></td>
                                        <td>{formatNum(col.statistics.mean)}</td>
                                        <td>{formatNum(col.statistics.median)}</td>
                                        <td>{formatNum(col.statistics.std)}</td>
                                        <td>{formatNum(col.statistics.min)}</td>
                                        <td>{formatNum(col.statistics.p25)}</td>
                                        <td>{formatNum(col.statistics.p75)}</td>
                                        <td>{formatNum(col.statistics.max)}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}

            {categoricalCols.length > 0 && (
                <div className="ds-subsection">
                    <h4>Categorical Summaries</h4>
                    <div className="ds-table-scroll">
                        <table className="ds-table">
                            <thead>
                                <tr>
                                    <th>Column</th>
                                    <th>Unique Values</th>
                                    <th>Most Frequent</th>
                                    <th>Frequency</th>
                                </tr>
                            </thead>
                            <tbody>
                                {categoricalCols.map((col) => (
                                    <tr key={col.name}>
                                        <td><strong>{col.name}</strong></td>
                                        <td>{col.categorical.unique_count.toLocaleString()}</td>
                                        <td>{col.categorical.most_frequent ?? "—"}</td>
                                        <td>{col.categorical.most_frequent_count.toLocaleString()}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            )}
        </section>
    );
}