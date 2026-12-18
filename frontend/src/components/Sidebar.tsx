import React from 'react';
import {
  Shield,
  MessageSquare,
  HelpCircle,
  FileText,
  BarChart3,
  Database,
  Users,
  LogOut,
  ChevronLeft,
  ChevronRight,
  Plus,
  Trash2,
  TrendingUp,
  Lock,
  KeyRound,
  GraduationCap,
  BookOpen,
  History,
  Sliders,
  UserPlus,
  Settings,
  User as UserIcon,
  X
} from 'lucide-react';
import { BrandMark } from './BrandMark';

export interface Course {
  id: number;
  code: string;
  title: string;
  count: number;
  collection: string;
  enrollmentCode?: string;
}

export interface ChatSession {
  id: string;
  title: string;
}

export type RoleType = 'STUDENT' | 'LECTURER' | 'ADMIN';

export type ActiveModuleType =
  | 'chat'
  | 'quiz'
  | 'quiz_history'
  | 'docs'
  | 'ingestion'
  | 'analytics'
  | 'students'
  | 'rag_config'
  | 'benchmark'
  | 'admin_users';

export const ROLE_LABEL_VI: Record<RoleType, string> = {
  STUDENT: 'Sinh viên',
  LECTURER: 'Giảng viên',
  ADMIN: 'Quản trị viên',
};

interface SidebarProps {
  collapsed: boolean;
  onToggleCollapse: () => void;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
  activeModule: ActiveModuleType;
  onSelectModule: (mod: ActiveModuleType) => void;
  user: { name: string; email: string; role: RoleType };
  onLogout: () => void;
  onOpenProfile?: (tab?: 'profile' | 'password') => void;
  onOpenChangePassword?: () => void;
  onRoleAccessDenied?: (targetRole: RoleType) => void;
  courses: Course[];
  selectedCourse: Course | null;
  onSelectCourse: (c: Course) => void;
  onOpenEnrollModal: () => void;
  onOpenCreateCourseModal: () => void;
  chatSessions: ChatSession[];
  activeSessionId: string;
  onSelectSession: (id: string) => void;
  onNewSession: () => void;
  onDeleteSession: (id: string) => void;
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
  onOpenProfile,
  onOpenChangePassword,
  onRoleAccessDenied,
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
}) => {
  const handleSelectNav = (mod: ActiveModuleType) => {
    onSelectModule(mod);
    if (onCloseMobile) onCloseMobile();
  };

  const handleRoleGroupClick = (targetRole: RoleType) => {
    if (targetRole !== user.role) {
      if (onRoleAccessDenied) {
        onRoleAccessDenied(targetRole);
      }
    }
  };

  const currentRoleVi = ROLE_LABEL_VI[user.role] || 'Sinh viên';
  const deniedTooltip = `Tài khoản của bạn thuộc vai trò ${currentRoleVi}, không có quyền mở chức năng này.`;

  const roleGroups: Array<{
    key: RoleType;
    shortLabel: string;
    fullLabel: string;
    icon: React.ReactNode;
  }> = [
    { key: 'STUDENT', shortLabel: 'Sinh viên', fullLabel: 'Sinh viên', icon: <GraduationCap size={14} /> },
    { key: 'LECTURER', shortLabel: 'Giảng viên', fullLabel: 'Giảng viên', icon: <BookOpen size={14} /> },
    { key: 'ADMIN', shortLabel: 'Admin', fullLabel: 'Quản trị viên (Admin)', icon: <Shield size={14} /> },
  ];

  const isCollapsed = collapsed && !mobileOpen;

  const handleOpenProfileTab = (tab: 'profile' | 'password') => {
    if (onCloseMobile) onCloseMobile();
    if (tab === 'password' && onOpenChangePassword && !onOpenProfile) {
      onOpenChangePassword();
      return;
    }
    if (onOpenProfile) {
      onOpenProfile(tab);
      return;
    }
    if (tab === 'password' && onOpenChangePassword) {
      onOpenChangePassword();
    }
  };

  return (
    <>
      <div
        className={`sidebar-mobile-backdrop ${mobileOpen ? 'open' : ''}`}
        onClick={onCloseMobile}
      />
      <aside className={`app-sidebar ${isCollapsed ? 'collapsed' : ''} ${mobileOpen ? 'mobile-open' : ''}`}>
        {/* Sidebar Header */}
        <div className="sidebar-header">
          {!isCollapsed && (
            <div className="brand-badge" style={{ minWidth: 0, flex: 1 }}>
              <BrandMark size={30} />
              <div style={{ minWidth: 0 }}>
                <span style={{ fontSize: '15px', fontWeight: 600, letterSpacing: '-0.015em', color: 'var(--text-main)', display: 'block', lineHeight: 1.2 }}>
                  SmartStudy AI
                </span>
                <span
                  title={selectedCourse ? `${selectedCourse.code}: ${selectedCourse.title}` : undefined}
                  style={{
                    fontSize: '11.5px',
                    fontFamily: 'var(--font-mono)',
                    color: 'var(--text-muted)',
                    display: 'block',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                    whiteSpace: 'nowrap',
                  }}
                >
                  {selectedCourse ? selectedCourse.code : 'Chưa chọn môn'}
                </span>
              </div>
            </div>
          )}

          {isCollapsed && (
            <div style={{ margin: '0 auto', color: 'var(--text-main)' }}>
              <BrandMark size={28} />
            </div>
          )}

          {mobileOpen && onCloseMobile ? (
            <button
              type="button"
              onClick={onCloseMobile}
              className="btn-academic btn-subtle"
              style={{ width: '28px', height: '28px', padding: 0 }}
              title="Đóng thanh điều hướng"
              aria-label="Đóng thanh điều hướng"
            >
              <X size={16} />
            </button>
          ) : (
            <button
              type="button"
              onClick={onToggleCollapse}
              className="btn-academic btn-subtle"
              style={{ width: '28px', height: '28px', padding: 0 }}
              title={isCollapsed ? 'Mở rộng thanh bên' : 'Thu gọn thanh bên'}
              aria-label={isCollapsed ? 'Mở rộng thanh bên' : 'Thu gọn thanh bên'}
            >
              {isCollapsed ? <ChevronRight size={15} /> : <ChevronLeft size={15} />}
            </button>
          )}
        </div>

        {/* Sidebar Body */}
        <div style={{ flex: 1, overflowY: 'auto', padding: isCollapsed ? '12px 6px' : '14px 12px', display: 'flex', flexDirection: 'column', gap: '14px' }}>
          {/* Main Menu: 3 Strict Role-Gated Sections with Course Selector & RAG Chat inside active role */}
          <nav style={{ display: 'flex', flexDirection: 'column', gap: '10px' }} aria-label="Menu chính">
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {!isCollapsed ? (
                <>
                  <div style={{ fontSize: '11px', fontWeight: 600, color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.04em', padding: '0 6px' }}>
                    Chức năng theo vai trò
                  </div>

                  {/* Single Horizontal Row: Sinh viên | Giảng viên | Admin */}
                  <div className="role-segmented-tabs grid grid-cols-3 gap-1" role="group" aria-label="Chức năng theo vai trò">
                    {roleGroups.map((group) => {
                      const isOwnRole = user.role === group.key;
                      return (
                        <button
                          key={group.key}
                          type="button"
                          onClick={() => handleRoleGroupClick(group.key)}
                          aria-expanded={isOwnRole}
                          aria-disabled={!isOwnRole}
                          data-role-group={group.key}
                          data-locked={!isOwnRole ? 'true' : 'false'}
                          title={!isOwnRole ? deniedTooltip : group.fullLabel}
                          className={`role-tab-pill ${isOwnRole ? 'is-own is-expanded' : 'is-locked'}`}
                        >
                          <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {group.shortLabel}
                          </span>
                          {!isOwnRole && (
                            <Lock size={10} aria-label="Đã khóa" style={{ flexShrink: 0 }} />
                          )}
                        </button>
                      );
                    })}
                  </div>

                  {/* Submenu ONLY rendered directly below the horizontal bar for user.role */}
                  <div
                    data-role-submenu={user.role}
                    style={{
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '4px',
                      paddingLeft: '10px',
                      marginLeft: '4px',
                      borderLeft: '2px solid var(--border-color)',
                    }}
                  >
                    {/* 1. Chọn môn học inside role submenu */}
                    <div style={{
                      padding: '8px 9px',
                      borderRadius: '8px',
                      backgroundColor: 'var(--bg-main)',
                      border: '1px solid var(--border-color)',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '5px',
                      marginBottom: '2px',
                    }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0 2px' }}>
                        <span style={{ fontSize: '11.5px', fontWeight: 600, color: 'var(--text-muted)' }}>
                          Chọn môn học
                        </span>
                        {user.role === 'STUDENT' ? (
                          <button
                            type="button"
                            onClick={() => {
                              onOpenEnrollModal();
                              if (onCloseMobile) onCloseMobile();
                            }}
                            style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: '11.5px', fontWeight: 600, cursor: 'pointer', padding: 0 }}
                            title="Tham gia môn học bằng mã"
                          >
                            + Ghi danh
                          </button>
                        ) : (
                          <button
                            type="button"
                            onClick={() => {
                              onOpenCreateCourseModal();
                              if (onCloseMobile) onCloseMobile();
                            }}
                            style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: '11.5px', fontWeight: 600, cursor: 'pointer', padding: 0 }}
                            title="Tạo môn học mới"
                          >
                            + Thêm môn
                          </button>
                        )}
                      </div>

                      {courses.length > 0 && selectedCourse ? (
                        <select
                          aria-label="Chọn môn học"
                          className="form-input"
                          value={selectedCourse.id}
                          onChange={(e) => {
                            const found = courses.find((c) => c.id === Number(e.target.value));
                            if (found) onSelectCourse(found);
                          }}
                          style={{ fontSize: '12.5px', padding: '5px 8px', cursor: 'pointer' }}
                        >
                          {courses.map((c) => (
                            <option key={c.id} value={c.id}>
                              {c.code}: {c.title}
                            </option>
                          ))}
                        </select>
                      ) : (
                        <div style={{
                          padding: '6px 8px',
                          borderRadius: '6px',
                          backgroundColor: 'var(--bg-surface)',
                          border: '1px dashed var(--border-color)',
                          fontSize: '11.5px',
                          color: 'var(--text-muted)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: '6px',
                        }}>
                          <span>Chưa tham gia môn học nào</span>
                          <button
                            type="button"
                            onClick={() => {
                              if (user.role === 'STUDENT') onOpenEnrollModal();
                              else onOpenCreateCourseModal();
                              if (onCloseMobile) onCloseMobile();
                            }}
                            style={{
                              background: 'none',
                              border: 'none',
                              color: 'var(--primary)',
                              fontSize: '11.5px',
                              fontWeight: 600,
                              cursor: 'pointer',
                              padding: 0,
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {user.role === 'STUDENT' ? 'Ghi danh' : 'Tạo môn'}
                          </button>
                        </div>
                      )}
                    </div>

                    {/* 2. Trợ lý AI (RAG Chat) inside role submenu */}
                    <button
                      type="button"
                      className={`nav-tab-btn ${activeModule === 'chat' ? 'active' : ''}`}
                      onClick={() => handleSelectNav('chat')}
                      style={{ fontSize: '12.5px', padding: '7px 10px' }}
                    >
                      <MessageSquare size={14} />
                      <span>Trợ lý AI (RAG Chat)</span>
                    </button>

                    {/* 3. Role-specific modules */}
                    {user.role === 'STUDENT' && (
                      <>
                        <button
                          type="button"
                          className="nav-tab-btn"
                          onClick={() => {
                            onOpenEnrollModal();
                            if (onCloseMobile) onCloseMobile();
                          }}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <UserPlus size={14} />
                          <span>Ghi danh môn học</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'quiz' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('quiz')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <HelpCircle size={14} />
                          <span>Ôn tập Trắc nghiệm</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'quiz_history' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('quiz_history')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <History size={14} />
                          <span>Lịch sử làm bài</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'docs' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('docs')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <FileText size={14} />
                          <span>Giáo trình môn học</span>
                        </button>
                      </>
                    )}

                    {user.role === 'LECTURER' && (
                      <>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'students' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('students')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <Users size={14} />
                          <span>Quản lý Môn học & Sinh viên</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'ingestion' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('ingestion')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <Database size={14} />
                          <span>Giáo trình & Upload PDF</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'quiz' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('quiz')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <HelpCircle size={14} />
                          <span>Quản lý Bài kiểm tra</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'analytics' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('analytics')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <TrendingUp size={14} />
                          <span>Báo cáo môn học</span>
                        </button>
                      </>
                    )}

                    {user.role === 'ADMIN' && (
                      <>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'admin_users' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('admin_users')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <Shield size={14} />
                          <span>Quản lý Người dùng & Tạo tài khoản GV</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'students' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('students')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <Users size={14} />
                          <span>Quản lý Môn học & Mã ghi danh</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'rag_config' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('rag_config')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <Sliders size={14} />
                          <span>Cấu hình RAG Engine</span>
                        </button>
                        <button
                          type="button"
                          className={`nav-tab-btn ${activeModule === 'benchmark' ? 'active' : ''}`}
                          onClick={() => handleSelectNav('benchmark')}
                          style={{ fontSize: '12.5px', padding: '7px 10px' }}
                        >
                          <BarChart3 size={14} />
                          <span>Đo lường RAG Benchmark</span>
                        </button>
                      </>
                    )}
                  </div>
                </>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '4px' }}>
                  <button
                    type="button"
                    className="nav-tab-btn"
                    onClick={onToggleCollapse}
                    title={`Chọn môn học${selectedCourse ? ` (${selectedCourse.code})` : ''}`}
                    aria-label="Chọn môn học"
                    style={{ justifyContent: 'center', padding: '8px' }}
                  >
                    <BookOpen size={16} />
                  </button>
                  <button
                    type="button"
                    className={`nav-tab-btn ${activeModule === 'chat' ? 'active' : ''}`}
                    onClick={() => handleSelectNav('chat')}
                    title="Trợ lý AI (RAG Chat)"
                    style={{ justifyContent: 'center', padding: '8px' }}
                  >
                    <MessageSquare size={16} />
                  </button>
                  {roleGroups.map((group) => {
                    const isOwnRole = user.role === group.key;
                    return (
                      <button
                        key={group.key}
                        type="button"
                        onClick={() => handleRoleGroupClick(group.key)}
                        aria-disabled={!isOwnRole}
                        data-role-group={group.key}
                        data-locked={!isOwnRole ? 'true' : 'false'}
                        title={!isOwnRole ? deniedTooltip : group.fullLabel}
                        className="nav-tab-btn"
                        style={{
                          justifyContent: 'center',
                          padding: '8px',
                          opacity: isOwnRole ? 1 : 0.45,
                          cursor: isOwnRole ? 'pointer' : 'not-allowed',
                          backgroundColor: isOwnRole ? 'var(--primary-subtle)' : 'transparent',
                          color: isOwnRole ? 'var(--primary)' : 'var(--text-dim)',
                        }}
                      >
                        {group.icon}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          </nav>

          {/* Chat Sessions History (when in chat module & expanded) */}
          {!isCollapsed && activeModule === 'chat' && (
            <div style={{
              marginTop: '4px',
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
                  onClick={() => {
                    onNewSession();
                    if (onCloseMobile) onCloseMobile();
                  }}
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
                      onClick={() => {
                        onSelectSession(s.id);
                        if (onCloseMobile) onCloseMobile();
                      }}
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

        {/* Sidebar Footer with User Profile, Account Modal, Change Password & Logout */}
        <div style={{
          padding: isCollapsed ? '12px 6px' : '12px 14px',
          paddingBottom: 'max(12px, env(safe-area-inset-bottom))',
          borderTop: '1px solid var(--border-color)',
          backgroundColor: 'var(--bg-surface)',
          display: 'flex',
          flexDirection: 'column',
          gap: '8px'
        }}>
          {!isCollapsed ? (
            <>
              <button
                type="button"
                className="sidebar-account-card"
                onClick={() => handleOpenProfileTab('profile')}
                title="Mở hồ sơ tài khoản cá nhân"
                aria-label="Mở hồ sơ tài khoản cá nhân"
              >
                <div style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '8px',
                  backgroundColor: 'var(--primary-subtle)',
                  border: '1px solid var(--citation-border)',
                  color: 'var(--primary)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: 700,
                  fontSize: '13px',
                  flexShrink: 0
                }}>
                  {user.name.charAt(0).toUpperCase()}
                </div>
                <div style={{ minWidth: 0, flex: 1 }}>
                  <span style={{ display: 'block', fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {user.name}
                  </span>
                  <span style={{ display: 'block', fontSize: '11px', color: 'var(--text-dim)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {user.email}
                  </span>
                </div>
                <Settings size={14} style={{ color: 'var(--text-dim)', flexShrink: 0 }} />
              </button>

              <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                {(onOpenProfile || onOpenChangePassword) && (
                  <button
                    type="button"
                    onClick={() => handleOpenProfileTab('profile')}
                    className="btn-academic btn-outline"
                    style={{ flex: 1, padding: '5px 8px', fontSize: '12px', height: '30px' }}
                    title="Tài khoản cá nhân"
                  >
                    <UserIcon size={13} />
                    <span>Tài khoản</span>
                  </button>
                )}
                {(onOpenChangePassword || onOpenProfile) && (
                  <button
                    type="button"
                    onClick={() => handleOpenProfileTab('password')}
                    className="btn-academic btn-outline"
                    style={{ flex: 1, padding: '5px 8px', fontSize: '12px', height: '30px' }}
                    title="Đổi mật khẩu"
                  >
                    <KeyRound size={13} />
                    <span>Đổi mật khẩu</span>
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => {
                    if (onCloseMobile) onCloseMobile();
                    onLogout();
                  }}
                  className="btn-academic btn-subtle"
                  style={{ width: '32px', height: '30px', padding: 0, flexShrink: 0 }}
                  title="Đăng xuất"
                  aria-label="Đăng xuất"
                >
                  <LogOut size={14} />
                </button>
              </div>
            </>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '6px', width: '100%' }}>
              {onOpenProfile && (
                <button
                  type="button"
                  onClick={() => handleOpenProfileTab('profile')}
                  className="btn-academic btn-subtle"
                  style={{ width: '32px', height: '32px', padding: 0 }}
                  title="Tài khoản cá nhân"
                  aria-label="Tài khoản cá nhân"
                >
                  <UserIcon size={14} />
                </button>
              )}
              {(onOpenChangePassword || onOpenProfile) && (
                <button
                  type="button"
                  onClick={() => handleOpenProfileTab('password')}
                  className="btn-academic btn-subtle"
                  style={{ width: '32px', height: '32px', padding: 0 }}
                  title="Đổi mật khẩu"
                  aria-label="Đổi mật khẩu"
                >
                  <KeyRound size={14} />
                </button>
              )}
              <button
                type="button"
                onClick={() => {
                  if (onCloseMobile) onCloseMobile();
                  onLogout();
                }}
                className="btn-academic btn-subtle"
                style={{ width: '32px', height: '32px', padding: 0 }}
                title="Đăng xuất"
                aria-label="Đăng xuất"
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
