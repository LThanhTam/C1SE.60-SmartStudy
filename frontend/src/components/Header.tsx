import React from 'react';
import { Menu } from 'lucide-react';
import { ThemeToggle } from './ThemeToggle';
import type { Course, ActiveModuleType } from './Sidebar';

interface HeaderProps {
  selectedCourse: Course | null;
  role: 'STUDENT' | 'LECTURER' | 'ADMIN';
  activeModule?: ActiveModuleType;
  userName?: string;
  onOpenProfile?: () => void;
  onToggleMobileSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  selectedCourse,
  role,
  activeModule,
  userName,
  onOpenProfile,
  onToggleMobileSidebar
}) => {
  const roleNameMap = {
    STUDENT: 'Sinh viên',
    LECTURER: 'Giảng viên',
    ADMIN: 'Quản trị viên'
  };

  const isSystemAdminScreen =
    role === 'ADMIN' && (activeModule === 'admin_users' || activeModule === 'rag_config');

  const displayCode = isSystemAdminScreen
    ? 'SYSTEM'
    : selectedCourse
    ? selectedCourse.code
    : 'CHƯA CÓ MÔN';

  const displayTitle =
    activeModule === 'admin_users' && role === 'ADMIN'
      ? 'Quản trị Người dùng & Phân quyền RBAC'
      : activeModule === 'rag_config' && role === 'ADMIN'
      ? 'Cấu hình Siêu tham số RAG Engine'
      : selectedCourse
      ? selectedCourse.title
      : 'Chưa tham gia môn học nào';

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
            {displayCode}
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
            {displayTitle}
          </h1>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexShrink: 0 }}>
        {userName && (
          <button
            type="button"
            onClick={onOpenProfile}
            className="btn-academic btn-outline"
            style={{
              padding: '4px 10px',
              fontSize: '12.5px',
              height: '30px',
              maxWidth: '200px',
              gap: '7px',
            }}
            title="Thông tin tài khoản cá nhân"
          >
            <span style={{
              width: '20px',
              height: '20px',
              borderRadius: '5px',
              backgroundColor: 'var(--primary-subtle)',
              color: 'var(--primary)',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '11px',
              fontWeight: 700,
              flexShrink: 0,
            }}>
              {userName.charAt(0).toUpperCase()}
            </span>
            <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              {userName}
            </span>
          </button>
        )}

        {/* Role Badge */}
        <span style={{
          fontSize: '12px',
          fontWeight: 600,
          padding: '4px 10px',
          borderRadius: '6px',
          whiteSpace: 'nowrap',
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
