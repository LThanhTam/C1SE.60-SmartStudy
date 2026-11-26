import React from 'react';
import { Menu } from 'lucide-react';
import { ThemeToggle } from './ThemeToggle';
import type { Course } from './Sidebar';

interface HeaderProps {
  selectedCourse: Course;
  role: 'STUDENT' | 'LECTURER' | 'ADMIN';
  onToggleMobileSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  selectedCourse,
  role,
  onToggleMobileSidebar
}) => {
  const roleNameMap = {
    STUDENT: 'Sinh viên',
    LECTURER: 'Giảng viên',
    ADMIN: 'Quản trị viên'
  };

  return (
    <header className="workspace-topbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: '14px', minWidth: 0 }}>
        {onToggleMobileSidebar && (
          <button
            type="button"
            onClick={onToggleMobileSidebar}
            className="btn-academic btn-subtle mobile-menu-btn"
            style={{ width: '32px', height: '32px', padding: 0 }}
            title="Mở thanh điều hướng"
            aria-label="Mở thanh điều hướng"
          >
            <Menu size={16} />
          </button>
        )}

        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0 }}>
          <div style={{
            fontFamily: 'var(--font-mono)',
            fontSize: '13px',
            fontWeight: 700,
            color: 'var(--primary)',
            backgroundColor: 'var(--primary-subtle)',
            border: '1px solid var(--citation-border)',
            padding: '3px 8px',
            borderRadius: '6px',
            whiteSpace: 'nowrap'
          }}>
            {selectedCourse.code}
          </div>

          <h1 style={{
            fontSize: '15px',
            fontWeight: 600,
            color: 'var(--text-main)',
            margin: 0,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap'
          }}>
            {selectedCourse.title}
          </h1>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        {/* Collection & Engine metadata (Desktop) */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          fontSize: '11.5px',
          fontFamily: 'var(--font-mono)',
          color: 'var(--text-muted)'
        }}>
          <span style={{
            padding: '3px 8px',
            borderRadius: '4px',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            display: 'none'
          }} className="sm:inline-block">
            Collection: {selectedCourse.collection}
          </span>

          <span style={{
            padding: '3px 8px',
            borderRadius: '4px',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)'
          }}>
            Top-K=4 • Cosine &ge; 0.55
          </span>
        </div>

        {/* Role Badge */}
        <span style={{
          fontSize: '11.5px',
          fontWeight: 600,
          padding: '3px 8px',
          borderRadius: '6px',
          backgroundColor: role === 'ADMIN' ? 'var(--danger-bg)' : role === 'LECTURER' ? 'var(--primary-subtle)' : 'var(--success-bg)',
          color: role === 'ADMIN' ? 'var(--danger-text)' : role === 'LECTURER' ? 'var(--primary)' : 'var(--success-text)',
          border: `1px solid ${role === 'ADMIN' ? 'var(--danger-border)' : role === 'LECTURER' ? 'var(--citation-border)' : 'var(--success-border)'}`
        }}>
          {roleNameMap[role]}
        </span>

        <ThemeToggle />
      </div>
    </header>
  );
};
