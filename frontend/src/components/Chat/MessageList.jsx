import { ChevronDown, ChevronUp, Code } from 'lucide-react';
import { useState } from 'react';
import DataTable from './DataTable';

export default function MessageList({ messages }) {
    return (
        <>
            {messages.map((message) => (
                <Message key={message.id} message={message} />
            ))}
        </>
    );
}

function Message({ message }) {
    const [showSql, setShowSql] = useState(false);
    const [showData, setShowData] = useState(true);

    const isUser = message.type === 'user';

    return (
        <div className={`message ${isUser ? 'message-user' : 'message-assistant'}`}>
            <div className="message-content">
                {/* Message text */}
                <div style={{ whiteSpace: 'pre-wrap' }}>
                    {message.content}
                </div>

                {/* SQL Query (for assistant messages) */}
                {message.sql_query && (
                    <div style={{ marginTop: 'var(--spacing-md)' }}>
                        <button
                            onClick={() => setShowSql(!showSql)}
                            className="flex items-center gap-sm text-sm"
                            style={{
                                background: 'none',
                                border: 'none',
                                color: 'var(--primary-400)',
                                cursor: 'pointer',
                                padding: 'var(--spacing-xs) 0'
                            }}
                        >
                            <Code size={14} />
                            {showSql ? 'Hide' : 'Show'} SQL Query
                            {showSql ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                        </button>

                        {showSql && (
                            <div className="sql-block">
                                {message.sql_query}
                            </div>
                        )}
                    </div>
                )}

                {/* Query Results */}
                {message.query_result && message.query_result.rows?.length > 0 && (
                    <div style={{ marginTop: 'var(--spacing-md)' }}>
                        <button
                            onClick={() => setShowData(!showData)}
                            className="flex items-center gap-sm text-sm"
                            style={{
                                background: 'none',
                                border: 'none',
                                color: 'var(--gray-300)',
                                cursor: 'pointer',
                                padding: 'var(--spacing-xs) 0'
                            }}
                        >
                            {showData ? 'Hide' : 'Show'} Data ({message.query_result.total_count} records)
                            {showData ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
                        </button>

                        {showData && (
                            <DataTable
                                columns={message.query_result.columns}
                                rows={message.query_result.rows}
                                totalCount={message.query_result.total_count}
                            />
                        )}
                    </div>
                )}

                {/* Error */}
                {message.error && (
                    <div
                        style={{
                            marginTop: 'var(--spacing-sm)',
                            padding: 'var(--spacing-sm)',
                            background: 'rgba(239, 68, 68, 0.1)',
                            borderRadius: 'var(--radius-sm)',
                            fontSize: 'var(--font-size-sm)',
                            color: '#fca5a5'
                        }}
                    >
                        Error: {message.error}
                    </div>
                )}
            </div>

            {/* Timestamp */}
            <div
                style={{
                    fontSize: 'var(--font-size-xs)',
                    color: 'var(--gray-500)',
                    marginTop: 'var(--spacing-xs)',
                    textAlign: isUser ? 'right' : 'left'
                }}
            >
                {new Date(message.timestamp).toLocaleTimeString()}
            </div>
        </div>
    );
}
