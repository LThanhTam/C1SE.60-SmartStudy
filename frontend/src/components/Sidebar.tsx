import React from 'react';
import {
  Shield,
  MessageSquare,
  HelpCircle,
  FileText,
  BarChart3,
  Database,
  Users,
  Sliders,
  LogOut,
  ChevronLeft,
  ChevronRight,
  Plus,
  Trash2,
  TrendingUp
} from 'lucide-react';
import { ThemeToggle } from './ThemeToggle';
import { BrandMark } from './BrandMark';

export interface Course {
  id: number;
  code: string;
  title: string;
  count: number;
  collection: string;
}

export interface ChatSession {
  id: string;
  title: string;
}

export type ActiveModuleType =
  | 'chat'
  | 'quiz'
  | 'docs'
  | 'ingestion'
  | 'analytics'
  | 'students'
  | 'benchmark'
  | 'admin_users';

interface SidebarProps {
  collapsed: boolean;
  onToggleCollapse: () => void;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
  activeModule: ActiveModuleType;
  onSelectModule: (mod: ActiveModuleType) => void;
  user: { name: string; email: string; role: 'STUDENT' | 'LECTURER' | 'ADMIN' };
  onLogout: () => void;
  courses: Course[];
  selectedCourse: Course;
  onSelectCourse: (c: Course) => void;
  onOpenEnrollModal: () => void;
  onOpenCreateCourseModal: () => void;
  chatSessions: ChatSession[];
  activeSessionId: string;
  onSelectSession: (id: string) => void;
  onNewSession: () => void;
  onDeleteSession: (id: string) => void;
  onQuickSwitchRole: (role: 'STUDENT' | 'LECTURER' | 'ADMIN') => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  collapsed,
  onToggleCollapse,
  mobileOpen = false,
  onCloseMobile,
  activeModule,
  onSelectModule,
  user,
  onLogout,
  courses,
  selectedCourse,
  onSelectCourse,
  onOpenEnrollModal,
  onOpenCreateCourseModal,
  chatSessions,
  activeSessionId,
  onSelectSession,
  onNewSession,
  onDeleteSession,
  onQuickSwitchRole
}) => {
  const handleSelectNav = (mod: ActiveModuleType) => {
    onSelectModule(mod);
    if (onCloseMobile) onCloseMobile();
  };

  return (
    <>
      <div
        className={`sidebar-mobile-backdrop ${mobileOpen ? 'open' : ''}`}
        onClick={onCloseMobile}
      />
      <aside className={`app-sidebar ${collapsed ? 'collapsed' : ''} ${mobileOpen ? 'mobile-open' : ''}`}>
      {/* Sidebar Header */}
      <div className="sidebar-header">
        {!collapsed && (
          <div className="brand-badge">
            <BrandMark size={30} />
            <div>
              <span style={{ fontSize: '15px', fontWeight: 600, letterSpacing: '-0.015em', color: 'var(--text-main)', display: 'block', lineHeight: 1.2 }}>
                SmartStudy AI
              </span>
              <span style={{ fontSize: '11.5px', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
                CMU-SE 450
              </span>
            </div>
          </div>
        )}

        {collapsed && (
          <div style={{ margin: '0 auto', color: 'var(--text-main)' }}>
            <BrandMark size={28} />
          </div>
        )}

        <button
          type="button"
          onClick={onToggleCollapse}
          className="btn-academic btn-subtle"
          style={{ width: '28px', height: '28px', padding: 0 }}
          title={collapsed ? 'Mở rộng thanh bên' : 'Thu gọn thanh bên'}
          aria-label={collapsed ? 'Mở rộng thanh bên' : 'Thu gọn thanh bên'}
        >
          {collapsed ? <ChevronRight size={15} /> : <ChevronLeft size={15} />}
        </button>
      </div>

      {/* Sidebar Body */}
      <div style={{ flex: 1, overflowY: 'auto', padding: collapsed ? '12px 6px' : '14px 12px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {/* Role Demo Quick Switcher (Segmented Control) */}
        {!collapsed && (
          <div style={{
            backgroundColor: 'var(--bg-main)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '8px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '7px', padding: '0 2px' }}>
              <span style={{ fontSize: '12px', fontWeight: 500, color: 'var(--text-muted)' }}>
                Chế độ Demo (RBAC)
              </span>
              <span style={{
                fontSize: '11px',
                fontFamily: 'var(--font-mono)',
                fontWeight: 600,
                color: user.role === 'ADMIN' ? 'var(--danger-text)' : user.role === 'LECTURER' ? 'var(--primary)' : 'var(--success-text)'
              }}>
                {user.role}
              </span>
            </div>

            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(3, 1fr)',
              gap: '3px',
              backgroundColor: 'var(--bg-surface)',
              padding: '3px',
              borderRadius: '8px',
              border: '1px solid var(--border-subtle)'
            }}>
              {([
                { id: 'STUDENT', label: 'Sinh viên' },
                { id: 'LECTURER', label: 'Giảng viên' },
                { id: 'ADMIN', label: 'Admin' }
              ] as const).map((item) => {
                const isActive = user.role === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => onQuickSwitchRole(item.id)}
                    style={{
                      padding: '5px 4px',
                      borderRadius: '6px',
                      border: isActive ? '1px solid var(--border-color)' : '1px solid transparent',
                      backgroundColor: isActive ? 'var(--bg-surface-elevated)' : 'transparent',
                      color: isActive ? 'var(--primary)' : 'var(--text-muted)',
                      fontSize: '11.5px',
                      fontWeight: isActive ? 600 : 500,
                      cursor: 'pointer',
                      boxShadow: isActive ? 'var(--shadow-sm)' : 'none',
                      transition: 'all 0.15s ease'
                    }}
                  >
                    {item.label}
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* Course Selection Dropdown */}
        {!collapsed && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px', padding: '0 2px' }}>
              <span style={{ fontSize: '12px', fontWeight: 500, color: 'var(--text-muted)' }}>
                Phân vùng môn học
              </span>
              {user.role === 'STUDENT' ? (
                <button
                  type="button"
                  onClick={onOpenEnrollModal}
                  style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: '12px', fontWeight: 600, cursor: 'pointer', padding: 0 }}
                  title="Tham gia môn học bằng mã"
                >
                  + Ghi danh
                </button>
              ) : (
                <button
                  type="button"
                  onClick={onOpenCreateCourseModal}
                  style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: '12px', fontWeight: 600, cursor: 'pointer', padding: 0 }}
                  title="Tạo môn học mới"
                >
                  + Thêm môn
                </button>
              )}
            </div>

            <select
              className="form-input"
              value={selectedCourse.id}
              onChange={(e) => {
                const found = courses.find((c) => c.id === Number(e.target.value));
                if (found) onSelectCourse(found);
              }}
              style={{ fontSize: '13px', padding: '6px 10px', cursor: 'pointer' }}
            >
              {courses.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.code}: {c.title}
                </option>
              ))}
            </select>
          </div>
        )}

        {/* Navigation Tabs based on Role */}
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
          {/* 1. STUDENT MODULES */}
          {user.role === 'STUDENT' && (
            <>
              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'chat' ? 'active' : ''}`}
                onClick={() => handleSelectNav('chat')}
                title={collapsed ? 'Trợ lý AI Hỏi đáp (RAG Chat)' : undefined}
              >
                <MessageSquare size={16} />
                {!collapsed && <span>Trợ lý AI (RAG Chat)</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'quiz' ? 'active' : ''}`}
                onClick={() => handleSelectNav('quiz')}
                title={collapsed ? 'Ôn tập Trắc nghiệm' : undefined}
              >
                <HelpCircle size={16} />
                {!collapsed && <span>Ôn tập Trắc nghiệm</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'docs' ? 'active' : ''}`}
                onClick={() => handleSelectNav('docs')}
                title={collapsed ? 'Giáo trình & Slide' : undefined}
              >
                <FileText size={16} />
                {!collapsed && <span>Giáo trình & Slide PDF</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'analytics' ? 'active' : ''}`}
                onClick={() => handleSelectNav('analytics')}
                title={collapsed ? 'Tiến độ & Phân tích học tập' : undefined}
              >
                <TrendingUp size={16} />
                {!collapsed && <span>Tiến độ & Phân tích</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'benchmark' ? 'active' : ''}`}
                onClick={() => handleSelectNav('benchmark')}
                title={collapsed ? 'Báo cáo Hiệu năng RAG' : undefined}
              >
                <BarChart3 size={16} />
                {!collapsed && <span>Đo lường Benchmark</span>}
              </button>
            </>
          )}

          {/* 2. LECTURER MODULES */}
          {user.role === 'LECTURER' && (
            <>
              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'chat' ? 'active' : ''}`}
                onClick={() => handleSelectNav('chat')}
                title={collapsed ? 'Trợ lý AI Hỏi đáp' : undefined}
              >
                <MessageSquare size={16} />
                {!collapsed && <span>Trợ lý AI Bài giảng</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'ingestion' ? 'active' : ''}`}
                onClick={() => handleSelectNav('ingestion')}
                title={collapsed ? 'Quản lý Giáo trình & Upload' : undefined}
              >
                <Database size={16} />
                {!collapsed && <span>Quản lý Giáo trình & Upload</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'quiz' ? 'active' : ''}`}
                onClick={() => handleSelectNav('quiz')}
                title={collapsed ? 'Soạn & Sinh Đề thi Quiz' : undefined}
              >
                <HelpCircle size={16} />
                {!collapsed && <span>Đề thi Trắc nghiệm AI</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'analytics' ? 'active' : ''}`}
                onClick={() => handleSelectNav('analytics')}
                title={collapsed ? 'Phân tích Lớp học & Điểm yếu' : undefined}
              >
                <TrendingUp size={16} />
                {!collapsed && <span>Phân tích Lớp học</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'students' ? 'active' : ''}`}
                onClick={() => handleSelectNav('students')}
                title={collapsed ? 'Sinh viên Ghi danh' : undefined}
              >
                <Users size={16} />
                {!collapsed && <span>Sinh viên Ghi danh</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'benchmark' ? 'active' : ''}`}
                onClick={() => handleSelectNav('benchmark')}
                title={collapsed ? 'Báo cáo Benchmark RAG' : undefined}
              >
                <BarChart3 size={16} />
                {!collapsed && <span>Báo cáo Benchmark RAG</span>}
              </button>
            </>
          )}

          {/* 3. ADMIN MODULES */}
          {user.role === 'ADMIN' && (
            <>
              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'admin_users' ? 'active' : ''}`}
                onClick={() => handleSelectNav('admin_users')}
                title={collapsed ? 'Quản trị Người dùng & RBAC' : undefined}
              >
                <Shield size={16} />
                {!collapsed && <span>Quản trị Người dùng & RBAC</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'benchmark' ? 'active' : ''}`}
                onClick={() => handleSelectNav('benchmark')}
                title={collapsed ? 'Cấu hình RAG & Benchmark' : undefined}
              >
                <Sliders size={16} />
                {!collapsed && <span>Cấu hình RAG & Benchmark</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'ingestion' ? 'active' : ''}`}
                onClick={() => handleSelectNav('ingestion')}
                title={collapsed ? 'Giáo trình Toàn trường' : undefined}
              >
                <Database size={16} />
                {!collapsed && <span>Giáo trình Toàn trường</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'analytics' ? 'active' : ''}`}
                onClick={() => handleSelectNav('analytics')}
                title={collapsed ? 'Phân tích Học tập' : undefined}
              >
                <TrendingUp size={16} />
                {!collapsed && <span>Phân tích Học tập</span>}
              </button>

              <button
                type="button"
                className={`nav-tab-btn ${activeModule === 'chat' ? 'active' : ''}`}
                onClick={() => handleSelectNav('chat')}
                title={collapsed ? 'Trợ lý AI Giám sát' : undefined}
              >
                <MessageSquare size={16} />
                {!collapsed && <span>Trợ lý AI (Giám sát)</span>}
              </button>
            </>
          )}
        </nav>

        {/* Chat Sessions History (when in chat module & expanded) */}
        {!collapsed && activeModule === 'chat' && (
          <div style={{
            marginTop: '8px',
            paddingTop: '12px',
            borderTop: '1px solid var(--border-color)',
            display: 'flex',
            flexDirection: 'column',
            gap: '8px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '11px', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                Lịch sử hội thoại ({chatSessions.length})
              </span>
              <button
                type="button"
                onClick={onNewSession}
                className="btn-academic btn-outline"
                style={{ padding: '2px 8px', fontSize: '11px', height: '22px' }}
                title="Tạo phiên hỏi đáp mới"
              >
                <Plus size={11} />
                <span>Mới</span>
              </button>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '3px' }}>
              {chatSessions.map((s) => {
                const isActive = activeSessionId === s.id;
                return (
                  <div
                    key={s.id}
                    onClick={() => onSelectSession(s.id)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      padding: '7px 10px',
                      borderRadius: '6px',
                      backgroundColor: isActive ? 'var(--primary-subtle)' : 'transparent',
                      color: isActive ? 'var(--primary)' : 'var(--text-muted)',
                      fontSize: '12.5px',
                      fontWeight: isActive ? 600 : 400,
                      cursor: 'pointer',
                      transition: 'all 0.15s ease'
                    }}
                  >
                    <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', flex: 1 }}>
                      {s.title}
                    </span>
                    {chatSessions.length > 1 && (
                      <Trash2
                        size={12}
                        onClick={(e) => {
                          e.stopPropagation();
                          onDeleteSession(s.id);
                        }}
                        style={{ opacity: 0.6, flexShrink: 0, marginLeft: '6px' }}
                      />
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* Sidebar Footer with ThemeToggle & User Profile */}
      <div style={{
        padding: collapsed ? '12px 6px' : '14px 16px',
        borderTop: '1px solid var(--border-color)',
        backgroundColor: 'var(--bg-surface)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '10px'
      }}>
        {!collapsed ? (
          <>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0, flex: 1 }}>
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '8px',
                backgroundColor: 'var(--border-color)',
                color: 'var(--text-main)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontWeight: 600,
                fontSize: '13px',
                flexShrink: 0
              }}>
                {user.name.charAt(0)}
              </div>
              <div style={{ minWidth: 0, flex: 1 }}>
                <span style={{ display: 'block', fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {user.name}
                </span>
                <span style={{ display: 'block', fontSize: '11px', color: 'var(--text-dim)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {user.email}
                </span>
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
              <ThemeToggle />
              <button
                type="button"
                onClick={onLogout}
                className="btn-academic btn-subtle"
                style={{ width: '34px', height: '34px', padding: 0 }}
                title="Đăng xuất"
              >
                <LogOut size={15} />
              </button>
            </div>
          </>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px', width: '100%' }}>
            <ThemeToggle />
            <button
              type="button"
              onClick={onLogout}
              className="btn-academic btn-subtle"
              style={{ width: '32px', height: '32px', padding: 0 }}
              title="Đăng xuất"
            >
              <LogOut size={14} />
            </button>
          </div>
        )}
      </div>
    </aside>
    </>
  );
};
