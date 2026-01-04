import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { MessageSquare, Lock, User, Mail, UserPlus, AlertCircle, CheckCircle } from 'lucide-react';

export default function Register() {
    const [formData, setFormData] = useState({
        username: '',
        email: '',
        password: '',
        confirmPassword: '',
        full_name: '',
    });
    const [error, setError] = useState('');
    const [success, setSuccess] = useState('');
    const [loading, setLoading] = useState(false);

    const { register } = useAuth();
    const navigate = useNavigate();

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setSuccess('');

        if (formData.password !== formData.confirmPassword) {
            setError('Passwords do not match');
            return;
        }

        if (formData.password.length < 6) {
            setError('Password must be at least 6 characters');
            return;
        }

        setLoading(true);

        try {
            await register({
                username: formData.username,
                email: formData.email,
                password: formData.password,
                full_name: formData.full_name || null,
                role: 'viewer', // Default role for new users
            });
            setSuccess('Account created successfully! Redirecting to login...');
            setTimeout(() => navigate('/login'), 2000);
        } catch (err) {
            setError(err.response?.data?.detail || 'Registration failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="login-container">
            <div className="login-card glass-card">
                <div className="login-header">
                    <div className="login-logo">
                        <UserPlus size={32} color="white" />
                    </div>
                    <h1 className="login-title">Create Account</h1>
                    <p className="login-subtitle">Join to query financial data</p>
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

                    {success && (
                        <div className="flex items-center gap-sm mb-md" style={{
                            padding: 'var(--spacing-md)',
                            background: 'rgba(34, 197, 94, 0.1)',
                            borderRadius: 'var(--radius-md)',
                            border: '1px solid rgba(34, 197, 94, 0.3)'
                        }}>
                            <CheckCircle size={18} color="#22c55e" />
                            <span style={{ color: '#86efac', fontSize: 'var(--font-size-sm)' }}>{success}</span>
                        </div>
                    )}

                    <div className="form-group">
                        <label className="form-label">Full Name</label>
                        <div style={{ position: 'relative' }}>
                            <User size={18} style={{
                                position: 'absolute', left: '16px', top: '50%',
                                transform: 'translateY(-50%)', color: 'var(--gray-500)'
                            }} />
                            <input
                                type="text"
                                name="full_name"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="John Doe"
                                value={formData.full_name}
                                onChange={handleChange}
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Username *</label>
                        <div style={{ position: 'relative' }}>
                            <User size={18} style={{
                                position: 'absolute', left: '16px', top: '50%',
                                transform: 'translateY(-50%)', color: 'var(--gray-500)'
                            }} />
                            <input
                                type="text"
                                name="username"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="johndoe"
                                value={formData.username}
                                onChange={handleChange}
                                required
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Email *</label>
                        <div style={{ position: 'relative' }}>
                            <Mail size={18} style={{
                                position: 'absolute', left: '16px', top: '50%',
                                transform: 'translateY(-50%)', color: 'var(--gray-500)'
                            }} />
                            <input
                                type="email"
                                name="email"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="john@example.com"
                                value={formData.email}
                                onChange={handleChange}
                                required
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Password *</label>
                        <div style={{ position: 'relative' }}>
                            <Lock size={18} style={{
                                position: 'absolute', left: '16px', top: '50%',
                                transform: 'translateY(-50%)', color: 'var(--gray-500)'
                            }} />
                            <input
                                type="password"
                                name="password"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="Min. 6 characters"
                                value={formData.password}
                                onChange={handleChange}
                                required
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Confirm Password *</label>
                        <div style={{ position: 'relative' }}>
                            <Lock size={18} style={{
                                position: 'absolute', left: '16px', top: '50%',
                                transform: 'translateY(-50%)', color: 'var(--gray-500)'
                            }} />
                            <input
                                type="password"
                                name="confirmPassword"
                                className="input"
                                style={{ paddingLeft: '48px' }}
                                placeholder="Confirm your password"
                                value={formData.confirmPassword}
                                onChange={handleChange}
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
                                Creating account...
                            </>
                        ) : (
                            'Create Account'
                        )}
                    </button>

                    <p className="text-center text-sm text-muted mt-lg">
                        Already have an account?{' '}
                        <Link to="/login" style={{ color: 'var(--primary-400)' }}>Sign In</Link>
                    </p>
                </form>
            </div>
        </div>
    );
}
