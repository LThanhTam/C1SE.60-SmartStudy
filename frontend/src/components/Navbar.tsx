import React from 'react';
import { useAuth } from '../context/AuthContext';
import { LogOut, ShieldCheck, UserCheck } from 'lucide-react';

interface NavbarProps {
  currentTab: 'dashboard' | 'admin';
  setCurrentTab: (tab: 'dashboard' | 'admin') => void;
}

export const Navbar: React.FC<NavbarProps> = ({ currentTab, setCurrentTab }) => {
  const { user, logout } = useAuth();

  return (
    <header className="navbar-container">
      <div className="navbar-content">
        <div className="navbar-brand">
          <span className="hero__logo" style={{ fontSize: '20px', letterSpacing: '0.14em' }}>
            SMARTSTUDY
          </span>
          <span className="portal__chip" style={{ fontSize: '10px', padding: '4px 8px', letterSpacing: '0.14em' }}>
            [ CMU-SE 450 ]
          </span>
        </div>

        {user && (
          <div className="navbar-actions">
            <div className="nav-links">
              <button
                className={`nav-tab-btn ${currentTab === 'dashboard' ? 'active' : ''}`}
                onClick={() => setCurrentTab('dashboard')}
              >
                WORKSPACE
              </button>

              {user.role?.name === 'ADMIN' && (
                <button
                  className={`nav-tab-btn ${currentTab === 'admin' ? 'active' : ''}`}
                  onClick={() => setCurrentTab('admin')}
                >
                  <ShieldCheck size={14} style={{ display: 'inline', marginRight: 6 }} />
                  ADMIN PORTAL
                </button>
              )}
            </div>

            <div className="user-profile-badge">
              <div className="user-avatar">
                <UserCheck size={16} />
              </div>
              <div className="user-details">
                <span className="user-name">{user.full_name}</span>
                <span className={`user-role-tag role-${user.role?.name.toLowerCase()}`}>
                  {user.role?.name}
                </span>
              </div>
              <button className="logout-btn" onClick={logout} title="Đăng xuất">
                <LogOut size={16} />
              </button>
            </div>
          </div>
        )}
      </div>
    </header>
  );
};
