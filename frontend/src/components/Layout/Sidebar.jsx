import { useState, useEffect } from 'react';
import { MessageSquare, Database, Settings, HelpCircle, History } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { financialsAPI } from '../../services/api';

export default function Sidebar() {
    const { user } = useAuth();
    const [accessInfo, setAccessInfo] = useState(null);

    useEffect(() => {
        loadAccessInfo();
    }, []);

    const loadAccessInfo = async () => {
        try {
            const info = await financialsAPI.getAccessibleColumns();
            setAccessInfo(info);
        } catch (err) {
            console.error('Failed to load access info:', err);
        }
    };

    return (
        <div className="chat-sidebar">
            {/* New Chat Button */}
            <button
                className="btn btn-primary w-full mb-md"
                style={{ padding: 'var(--spacing-md)' }}
                onClick={() => window.location.reload()}
            >
                <MessageSquare size={18} />
                New Chat
            </button>

            {/* Quick Actions */}
            <div style={{ marginBottom: 'var(--spacing-xl)' }}>
                <h3
                    style={{
                        fontSize: 'var(--font-size-xs)',
                        textTransform: 'uppercase',
                        color: 'var(--gray-500)',
                        marginBottom: 'var(--spacing-sm)',
                        letterSpacing: '0.05em'
                    }}
                >
                    Quick Queries
                </h3>
                <div className="flex flex-col gap-xs">
                    <QuickQueryButton
                        text="Revenue by Vertical"
                        query="Show total revenue by vertical for the current year"
                    />
                    <QuickQueryButton
                        text="Top Customers"
                        query="Who are the top 10 customers by revenue?"
                    />
                    <QuickQueryButton
                        text="FTE Summary"
                        query="What is the total FTE by business unit?"
                    />
                    <QuickQueryButton
                        text="Quarterly Trends"
                        query="Show revenue trends by quarter"
                    />
                </div>
            </div>

            {/* Data Access Info */}
            <div style={{ marginTop: 'auto' }}>
                <div
                    className="glass-card"
                    style={{
                        padding: 'var(--spacing-md)',
                        background: 'rgba(255,255,255,0.03)'
                    }}
                >
                    <div className="flex items-center gap-sm mb-md">
                        <Database size={16} color="var(--primary-400)" />
                        <span className="text-sm font-medium">Data Access</span>
                    </div>

                    {accessInfo && (
                        <div className="text-sm text-muted">
                            <p>Role: <span style={{ color: 'var(--gray-200)' }}>{accessInfo.role}</span></p>
                            <p>{accessInfo.accessible_columns?.length || 0} columns accessible</p>
                            {accessInfo.restrictions?.max_rows_per_query && (
                                <p>Max rows: {accessInfo.restrictions.max_rows_per_query.toLocaleString()}</p>
                            )}
                        </div>
                    )}
                </div>

                {/* Help */}
                <div
                    className="flex items-center gap-sm mt-md"
                    style={{
                        padding: 'var(--spacing-sm)',
                        color: 'var(--gray-500)',
                        fontSize: 'var(--font-size-sm)'
                    }}
                >
                    <HelpCircle size={14} />
                    <span>Ask natural language questions</span>
                </div>
            </div>
        </div>
    );
}

function QuickQueryButton({ text, query }) {
    const handleClick = () => {
        // This would ideally trigger the chat input, but for now we'll use a simple approach
        const event = new CustomEvent('quickQuery', { detail: query });
        window.dispatchEvent(event);
    };

    return (
        <button
            onClick={handleClick}
            className="btn btn-ghost"
            style={{
                justifyContent: 'flex-start',
                padding: 'var(--spacing-sm) var(--spacing-md)',
                fontSize: 'var(--font-size-sm)'
            }}
        >
            {text}
        </button>
    );
}
