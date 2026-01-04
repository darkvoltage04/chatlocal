import { useAuth } from '../../contexts/AuthContext';
import { MessageSquare, LogOut, User, Shield } from 'lucide-react';

export default function Header() {
    const { user, logout } = useAuth();

    const getRoleBadgeClass = (role) => {
        const classes = {
            admin: 'role-admin',
            manager: 'role-manager',
            analyst: 'role-analyst',
            viewer: 'role-viewer',
        };
        return classes[role] || 'role-viewer';
    };

    return (
        <header
            style={{
                padding: 'var(--spacing-md) var(--spacing-xl)',
                borderBottom: '1px solid var(--glass-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                background: 'rgba(0, 0, 0, 0.2)'
            }}
        >
            <div className="flex items-center gap-md">
                <div
                    style={{
                        width: '40px',
                        height: '40px',
                        background: 'var(--gradient-primary)',
                        borderRadius: 'var(--radius-lg)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                    }}
                >
                    <MessageSquare size={20} color="white" />
                </div>
                <div>
                    <h1 style={{ fontSize: 'var(--font-size-lg)', fontWeight: '600' }}>
                        Financial Chatbot
                    </h1>
                </div>
            </div>

            {user && (
                <div className="flex items-center gap-lg">
                    <div className="flex items-center gap-sm">
                        <User size={18} color="var(--gray-400)" />
                        <span className="font-medium">{user.full_name || user.username}</span>
                        <span className={`role-badge ${getRoleBadgeClass(user.role)}`}>
                            <Shield size={12} style={{ marginRight: '4px' }} />
                            {user.role}
                        </span>
                    </div>

                    <button
                        onClick={logout}
                        className="btn btn-ghost"
                        title="Sign out"
                    >
                        <LogOut size={18} />
                        Sign Out
                    </button>
                </div>
            )}
        </header>
    );
}
