import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { MessageSquare, Lock, User, AlertCircle } from 'lucide-react';

export default function Login() {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const { login } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await login(username, password);
            navigate('/');
        } catch (err) {
            setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-container">
            <div className="login-card glass-card">
                <div className="login-header">
                    <div className="login-logo">
                        <MessageSquare size={32} color="white" />
                    </div>
                    <h1 className="login-title">Financial Chatbot</h1>
                    <p className="login-subtitle">Query your financial data using natural language</p>
                </div>

                <form onSubmit={handleSubmit}>
                    {error && (
                        <div className="flex items-center gap-sm mb-md" style={{
                            padding: 'var(--spacing-md)',
                            background: 'rgba(239, 68, 68, 0.1)',
                            borderRadius: 'var(--radius-md)',
                            border: '1px solid rgba(239, 68, 68, 0.3)'
                        }}>
                            <AlertCircle size={18} color="#ef4444" />
                            <span style={{ color: '#fca5a5', fontSize: 'var(--font-size-sm)' }}>{error}</span>
                        </div>
                    )}

                    <div className="form-group">
                        <label className="form-label">Username</label>
                        <div style={{ position: 'relative' }}>
                            <User size={18} style={{
                                position: 'absolute',
                                left: '16px',
                                top: '50%',
                                transform: 'translateY(-50%)',
                                color: 'var(--gray-500)'
                            }} />
                            <input
                                type="text"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="Enter your username"
                                value={username}
                                onChange={(e) => setUsername(e.target.value)}
                                required
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Password</label>
                        <div style={{ position: 'relative' }}>
                            <Lock size={18} style={{
                                position: 'absolute',
                                left: '16px',
                                top: '50%',
                                transform: 'translateY(-50%)',
                                color: 'var(--gray-500)'
                            }} />
                            <input
                                type="password"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="Enter your password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        className="btn btn-primary w-full"
                        disabled={loading}
                        style={{ marginTop: 'var(--spacing-md)', padding: 'var(--spacing-md)' }}
                    >
                        {loading ? (
                            <>
                                <div className="spinner"></div>
                                Signing in...
                            </>
                        ) : (
                            'Sign In'
                        )}
                    </button>

                    <p className="text-center text-sm text-muted mt-lg">
                        Don't have an account?{' '}
                        <Link to="/register" style={{ color: 'var(--primary-400)' }}>Register</Link>
                    </p>
                </form>
            </div>
        </div>
    );
}
