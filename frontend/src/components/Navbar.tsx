import React from 'react';
import { useAuth } from '../context/AuthContext';
import { BookOpen, LogOut, ShieldCheck, UserCheck } from 'lucide-react';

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
          <div className="brand-icon">
            <BookOpen size={24} color="#ffffff" />
          </div>
          <div className="brand-titles">
            <span className="brand-name">SmartStudy AI</span>
            <span className="brand-sub">CMU Capstone 1 (C1SE.60)</span>
          </div>
        </div>

        {user && (
          <div className="navbar-actions">
            <div className="nav-links">
              <button
                className={`nav-tab-btn ${currentTab === 'dashboard' ? 'active' : ''}`}
                onClick={() => setCurrentTab('dashboard')}
              >
                Trang học tập
              </button>

              {user.role?.name === 'ADMIN' && (
                <button
                  className={`nav-tab-btn ${currentTab === 'admin' ? 'active' : ''}`}
                  onClick={() => setCurrentTab('admin')}
                >
                  <ShieldCheck size={16} style={{ display: 'inline', marginRight: 4 }} />
                  Quản trị hệ thống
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
