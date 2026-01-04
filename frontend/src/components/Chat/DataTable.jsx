export default function DataTable({ columns, rows, totalCount }) {
    if (!rows || rows.length === 0) {
        return (
            <div
                style={{
                    padding: 'var(--spacing-lg)',
                    textAlign: 'center',
                    color: 'var(--gray-400)'
                }}
            >
                No data available
            </div>
        );
    }

    // Format cell values
    const formatValue = (value, column) => {
        if (value === null || value === undefined) return '-';

        // Format numbers
        if (typeof value === 'number') {
            // Check if it might be a currency/revenue column
            if (column.toLowerCase().includes('revenue') ||
                column.toLowerCase().includes('cost') ||
                column.toLowerCase().includes('margin') ||
                column.toLowerCase().includes('income')) {
                return new Intl.NumberFormat('en-US', {
                    style: 'currency',
                    currency: 'USD',
                    maximumFractionDigits: 0
                }).format(value);
            }
            // Format FTE and other decimals
            if (column.toLowerCase().includes('fte')) {
                return value.toFixed(1);
            }
            return new Intl.NumberFormat('en-US').format(value);
        }

        return String(value);
    };

    return (
        <div className="data-table-container">
            <table className="data-table">
                <thead>
                    <tr>
                        {columns.map((col) => (
                            <th key={col}>{col.replace(/_/g, ' ')}</th>
                        ))}
                    </tr>
                </thead>
                <tbody>
                    {rows.slice(0, 50).map((row, idx) => (
                        <tr key={idx}>
                            {columns.map((col) => (
                                <td key={col}>{formatValue(row[col], col)}</td>
                            ))}
                        </tr>
                    ))}
                </tbody>
            </table>

            {totalCount > 50 && (
                <div
                    style={{
                        padding: 'var(--spacing-md)',
                        textAlign: 'center',
                        color: 'var(--gray-400)',
                        fontSize: 'var(--font-size-sm)',
                        borderTop: '1px solid var(--glass-border)'
                    }}
                >
                    Showing 50 of {totalCount.toLocaleString()} records
                </div>
            )}
        </div>
    );
}
