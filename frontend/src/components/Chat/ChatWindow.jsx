import { useState, useRef, useEffect } from 'react';
import { Send, Database, Loader2, AlertCircle } from 'lucide-react';
import { chatAPI } from '../../services/api';
import MessageList from './MessageList';

export default function ChatWindow() {
    const [messages, setMessages] = useState([]);
    const [inputValue, setInputValue] = useState('');
    const [loading, setLoading] = useState(false);
    const [llmStatus, setLlmStatus] = useState(null);
    const inputRef = useRef(null);
    const messagesEndRef = useRef(null);

    useEffect(() => {
        checkLLMHealth();
        // Add welcome message
        setMessages([{
            id: 'welcome',
            type: 'assistant',
            content: "Hello! I'm your Financial Data Assistant. Ask me anything about your project financials data. For example:\n\n• \"Show me total revenue by vertical for 2024\"\n• \"What is the gross margin for Customer ABC?\"\n• \"Compare FTE across business units\"\n\nI'll generate the appropriate query and show you the results.",
            timestamp: new Date(),
        }]);
    }, []);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const checkLLMHealth = async () => {
        try {
            const health = await chatAPI.checkHealth();
            setLlmStatus(health);
        } catch (err) {
            setLlmStatus({ status: 'error', llm_available: false });
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!inputValue.trim() || loading) return;

        const userMessage = {
            id: Date.now().toString(),
            type: 'user',
            content: inputValue,
            timestamp: new Date(),
        };

        setMessages(prev => [...prev, userMessage]);
        setInputValue('');
        setLoading(true);

        try {
            const response = await chatAPI.sendMessage(inputValue);

            const assistantMessage = {
                id: response.id,
                type: 'assistant',
                content: response.response,
                sql_query: response.sql_query,
                query_result: response.query_result,
                error: response.error,
                timestamp: new Date(response.timestamp),
            };

            setMessages(prev => [...prev, assistantMessage]);
        } catch (err) {
            const errorMessage = {
                id: Date.now().toString(),
                type: 'assistant',
                content: 'Sorry, I encountered an error processing your request. Please try again.',
                error: err.message,
                timestamp: new Date(),
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setLoading(false);
            inputRef.current?.focus();
        }
    };

    return (
        <div className="chat-main">
            {/* Header */}
            <div className="chat-header">
                <div className="flex items-center gap-md">
                    <Database size={24} color="var(--primary-400)" />
                    <div>
                        <h2 style={{ fontSize: 'var(--font-size-lg)', fontWeight: '600' }}>
                            Financial Data Assistant
                        </h2>
                        <p className="text-sm text-muted">
                            Ask questions about your project financials
                        </p>
                    </div>
                </div>

                {llmStatus && (
                    <div className="flex items-center gap-sm">
                        <div
                            style={{
                                width: '8px',
                                height: '8px',
                                borderRadius: '50%',
                                background: llmStatus.llm_available ? 'var(--success-500)' : 'var(--error-500)'
                            }}
                        />
                        <span className="text-sm text-muted">
                            {llmStatus.llm_available ? `LLM: ${llmStatus.llm_model}` : 'LLM Offline'}
                        </span>
                    </div>
                )}
            </div>

            {/* Warning if LLM is offline */}
            {llmStatus && !llmStatus.llm_available && (
                <div
                    className="flex items-center gap-sm"
                    style={{
                        padding: 'var(--spacing-md) var(--spacing-xl)',
                        background: 'rgba(245, 158, 11, 0.1)',
                        borderBottom: '1px solid rgba(245, 158, 11, 0.3)'
                    }}
                >
                    <AlertCircle size={18} color="#f59e0b" />
                    <span style={{ color: '#fcd34d', fontSize: 'var(--font-size-sm)' }}>
                        The AI assistant is offline. Please ensure Ollama is running with the Mistral model.
                    </span>
                </div>
            )}

            {/* Messages */}
            <div className="chat-messages">
                <MessageList messages={messages} />
                <div ref={messagesEndRef} />

                {loading && (
                    <div className="message message-assistant">
                        <div className="message-content flex items-center gap-sm">
                            <Loader2 size={18} className="spinner" style={{ animation: 'spin 1s linear infinite' }} />
                            <span>Analyzing your question...</span>
                        </div>
                    </div>
                )}
            </div>

            {/* Input */}
            <div className="chat-input-container">
                <form onSubmit={handleSubmit} className="flex gap-md">
                    <input
                        ref={inputRef}
                        type="text"
                        className="input"
                        placeholder="Ask about your financial data..."
                        value={inputValue}
                        onChange={(e) => setInputValue(e.target.value)}
                        disabled={loading}
                        style={{ flex: 1 }}
                    />
                    <button
                        type="submit"
                        className="btn btn-primary"
                        disabled={loading || !inputValue.trim()}
                        style={{ padding: 'var(--spacing-md) var(--spacing-xl)' }}
                    >
                        {loading ? (
                            <Loader2 size={20} style={{ animation: 'spin 1s linear infinite' }} />
                        ) : (
                            <Send size={20} />
                        )}
                    </button>
                </form>
            </div>
        </div>
    );
}
