import React, { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import { Sidebar, ROLE_LABEL_VI } from './Sidebar';
import type { Course, ChatSession, ActiveModuleType, RoleType } from './Sidebar';
import { Header } from './Header';
import { NotebookWorkspace } from './NotebookWorkspace';
import { CitationDrawer } from './CitationDrawer';
import type { CitationData } from './CitationDrawer';
import { QuizView } from './QuizView';
import { DocumentsView } from './DocumentsView';
import { AnalyticsView } from './AnalyticsView';
import { StudentsView } from './StudentsView';
import type { StudentItem } from './StudentsView';
import { AdminUsersView } from './AdminUsersView';
import type { AdminUserItem } from './AdminUsersView';
import { BenchmarkView } from './BenchmarkView';
import { LandingView } from './LandingView';
import { AuthModal } from './AuthModal';
import { RegisterModal } from './RegisterModal';
import { EnrollModal } from './EnrollModal';
import { CreateCourseModal } from './CreateCourseModal';
import { ProfileModal, type ProfileModalTab } from './ProfileModal';
import { CheckCircle2, AlertTriangle, UserPlus, BookPlus } from 'lucide-react';
import { courseApi, adminApi, chatApi } from '../services/api';
import type { User } from '../types/auth';

interface ExtendedCourse extends Course {
  enrollmentCode?: string;
  description?: string;
  semester?: string;
}

const ALLOWED_MODULES_BY_ROLE: Record<RoleType, ActiveModuleType[]> = {
  STUDENT: ['chat', 'quiz', 'quiz_history', 'docs'],
  LECTURER: ['chat', 'students', 'ingestion', 'quiz', 'analytics'],
  ADMIN: ['chat', 'admin_users', 'students', 'rag_config', 'benchmark'],
};

const PATH_TO_ROUTE: Record<string, { module: ActiveModuleType; roles: RoleType[] }> = {
  '/chat': { module: 'chat', roles: ['STUDENT', 'LECTURER', 'ADMIN'] },
  '/student/quiz': { module: 'quiz', roles: ['STUDENT'] },
  '/student/history': { module: 'quiz_history', roles: ['STUDENT'] },
  '/student/docs': { module: 'docs', roles: ['STUDENT'] },
  '/lecturer/courses': { module: 'students', roles: ['LECTURER'] },
  '/lecturer/documents': { module: 'ingestion', roles: ['LECTURER'] },
  '/lecturer/quizzes': { module: 'quiz', roles: ['LECTURER'] },
  '/lecturer/analytics': { module: 'analytics', roles: ['LECTURER'] },
  '/admin/users': { module: 'admin_users', roles: ['ADMIN'] },
  '/admin/courses': { module: 'students', roles: ['ADMIN'] },
  '/admin/rag-config': { module: 'rag_config', roles: ['ADMIN'] },
  '/admin/benchmark': { module: 'benchmark', roles: ['ADMIN'] },
};

const getPathForModule = (mod: ActiveModuleType, role: RoleType): string => {
  if (mod === 'chat') return '/chat';
  if (role === 'STUDENT') {
    if (mod === 'quiz') return '/student/quiz';
    if (mod === 'quiz_history') return '/student/history';
    if (mod === 'docs') return '/student/docs';
  }
  if (role === 'LECTURER') {
    if (mod === 'students') return '/lecturer/courses';
    if (mod === 'ingestion') return '/lecturer/documents';
    if (mod === 'quiz') return '/lecturer/quizzes';
    if (mod === 'analytics') return '/lecturer/analytics';
  }
  if (role === 'ADMIN') {
    if (mod === 'admin_users') return '/admin/users';
    if (mod === 'students') return '/admin/courses';
    if (mod === 'rag_config') return '/admin/rag-config';
    if (mod === 'benchmark') return '/admin/benchmark';
  }
  return '/chat';
};

export const UnifiedRAGApp: React.FC = () => {
  const { user: authUser, logout, updateUser } = useAuth();

  const [clientUser, setClientUser] = useState<{
    id?: string;
    name: string;
    email: string;
    role: RoleType;
    created_at?: string;
    student_code?: string | null;
    phone?: string | null;
    department?: string | null;
  } | null>(() => {
    const token = localStorage.getItem('smartstudy_access_token');
    const saved = localStorage.getItem('smartstudy_user');
    if (token && saved) {
      try {
        const parsed = JSON.parse(saved);
        return {
          id: parsed.id ? String(parsed.id) : undefined,
          name: parsed.full_name || 'Người dùng',
          email: parsed.email,
          role: (parsed.role?.name || 'STUDENT') as RoleType,
          created_at: parsed.created_at,
          student_code: parsed.student_code,
          phone: parsed.phone,
          department: parsed.department,
        };
      } catch {
        // ignore
      }
    }
    return null;
  });

  const activeUser = authUser
    ? {
        id: String(authUser.id),
        name: authUser.full_name,
        email: authUser.email,
        role: (authUser.role?.name || 'STUDENT') as RoleType,
        created_at: authUser.created_at,
        student_code: authUser.student_code,
        phone: authUser.phone,
        department: authUser.department,
      }
    : clientUser;

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [activeModule, setActiveModule] = useState<ActiveModuleType>('chat');
  const [isAuthReady, setIsAuthReady] = useState<boolean>(() =>
    Boolean(localStorage.getItem('smartstudy_access_token'))
  );

  const [courses, setCourses] = useState<ExtendedCourse[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<ExtendedCourse | null>(null);
  const [documentsRefreshKey, setDocumentsRefreshKey] = useState<number>(0);

  const [chatSessions, setChatSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState('');
  const [pendingAssistantPrompt, setPendingAssistantPrompt] = useState<string | null>(null);

  const [activeCitation, setActiveCitation] = useState<CitationData | null>(null);

  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [showEnrollModal, setShowEnrollModal] = useState(false);
  const [showCreateCourseModal, setShowCreateCourseModal] = useState(false);
  const [profileModalState, setProfileModalState] = useState<{ open: boolean; tab: ProfileModalTab }>({
    open: false,
    tab: 'profile',
  });

  const [students, setStudents] = useState<StudentItem[]>([]);
  const [adminUsers, setAdminUsers] = useState<AdminUserItem[]>([]);
  const [hasMoreAdminUsers, setHasMoreAdminUsers] = useState(false);
  const [isLoadingMoreUsers, setIsLoadingMoreUsers] = useState(false);

  const [toastState, setToastState] = useState<{ message: string; tone: 'success' | 'warning' } | null>(null);
  const [backendError, setBackendError] = useState<string | null>(null);

  const showToast = useCallback((message: string, tone: 'success' | 'warning' = 'success') => {
    setToastState({ message, tone });
    setTimeout(() => setToastState(null), 3800);
  }, []);

  const showRoleDeniedToast = useCallback(
    (role: RoleType) => {
      const label = ROLE_LABEL_VI[role] || 'Sinh viên';
      showToast(
        `Tài khoản của bạn thuộc vai trò ${label}, không có quyền mở chức năng này.`,
        'warning'
      );
    },
    [showToast]
  );

  const refreshCourses = useCallback(async (keepSelectedId?: number) => {
    try {
      const realCourses = await courseApi.getCourses();
      setBackendError(null);
      if (Array.isArray(realCourses) && realCourses.length > 0) {
        const mapped: ExtendedCourse[] = realCourses.map((c: any) => ({
          id: c.id,
          code: c.course_code,
          title: c.title,
          description: c.description || '',
          semester: c.semester || 'Học kỳ 1 - 2026',
          count: c.total_documents || 0,
          collection: `course_${c.id}`,
          enrollmentCode: c.enrollment_code
        }));
        setCourses(mapped);
        setSelectedCourse((prev) => {
          const targetId = keepSelectedId ?? prev?.id;
          return mapped.find((m) => m.id === targetId) || mapped[0];
        });
      } else {
        setCourses([]);
        setSelectedCourse(null);
      }
    } catch (err: any) {
      if (!err.response) {
        setBackendError('Không thể kết nối tới Backend FastAPI. Vui lòng kiểm tra server đang chạy tại cổng 8000.');
      }
    }
  }, []);

  useEffect(() => {
    const token = localStorage.getItem('smartstudy_access_token');
    if (!token || !activeUser) {
      setIsAuthReady(false);
      return;
    }
    let cancelled = false;
    refreshCourses().finally(() => {
      if (!cancelled) {
        setIsAuthReady(true);
      }
    });
    return () => {
      cancelled = true;
    };
  }, [activeUser?.email, refreshCourses]);

  // URL Route Guard (blocks direct URL access to another role's routes)
  useEffect(() => {
    if (!activeUser?.role) return;

    const enforceRouteForRole = () => {
      const rawPath = window.location.pathname.replace(/\/+$/, '') || '/';
      const matched = PATH_TO_ROUTE[rawPath];
      if (matched) {
        if (!matched.roles.includes(activeUser.role)) {
          window.history.replaceState(null, '', '/chat');
          setActiveModule('chat');
          showRoleDeniedToast(activeUser.role);
        } else {
          setActiveModule(matched.module);
        }
      } else if (!ALLOWED_MODULES_BY_ROLE[activeUser.role].includes(activeModule)) {
        setActiveModule('chat');
      }
    };

    enforceRouteForRole();
    window.addEventListener('popstate', enforceRouteForRole);
    return () => window.removeEventListener('popstate', enforceRouteForRole);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeUser?.role]);

  // Enforce activeModule strictly stays within ALLOWED_MODULES_BY_ROLE[activeUser.role]
  useEffect(() => {
    if (!activeUser?.role) return;
    const allowed = ALLOWED_MODULES_BY_ROLE[activeUser.role];
    if (!allowed.includes(activeModule)) {
      setActiveModule('chat');
      showRoleDeniedToast(activeUser.role);
    }
  }, [activeUser?.role, activeModule, showRoleDeniedToast]);

  // Auto-close mobile drawer when viewport resizes back to desktop
  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth > 960) {
        setMobileSidebarOpen(false);
      }
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  useEffect(() => {
    if (!isAuthReady || !activeUser || !selectedCourse?.id) return;
    let isMounted = true;
    chatApi.getSessions(selectedCourse.id).then((sessions) => {
      if (!isMounted) return;
      if (Array.isArray(sessions) && sessions.length > 0) {
        const mappedSessions: ChatSession[] = sessions.map((s: any) => ({
          id: String(s.id),
          title: s.title || 'Phiên hỏi đáp'
        }));
        setChatSessions(mappedSessions);
        setActiveSessionId(mappedSessions[0].id);
      } else {
        setChatSessions([]);
        setActiveSessionId('');
      }
    }).catch(() => {
      if (isMounted) {
        setChatSessions([]);
        setActiveSessionId('');
      }
    });

    return () => {
      isMounted = false;
    };
  }, [isAuthReady, activeUser?.email, selectedCourse?.id]);

  const handleSelectModule = (mod: ActiveModuleType) => {
    if (!activeUser) return;
    if (!ALLOWED_MODULES_BY_ROLE[activeUser.role].includes(mod)) {
      showRoleDeniedToast(activeUser.role);
      return;
    }
    setActiveModule(mod);
    const nextPath = getPathForModule(mod, activeUser.role);
    if (window.location.pathname !== nextPath) {
      window.history.pushState(null, '', nextPath);
    }
  };

  const handleCreateNewSession = async () => {
    if (!selectedCourse) return;
    try {
      const newSession = await chatApi.createSession(selectedCourse.id, 'Cuộc trò chuyện mới');
      const sessionItem: ChatSession = { id: String(newSession.id), title: newSession.title };
      setChatSessions((prev) => [sessionItem, ...prev]);
      setActiveSessionId(String(newSession.id));
      showToast('Đã tạo phiên hỏi đáp mới!');
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      showToast(typeof detail === 'string' ? detail : 'Không thể tạo phiên hỏi đáp mới.', 'warning');
    }
  };

  const handleDeleteSession = async (id: string) => {
    try {
      await chatApi.deleteSession(id);
      setChatSessions((prev) => prev.filter((s) => s.id !== id));
      if (activeSessionId === id) {
        setActiveSessionId('');
      }
    } catch {
      // ignore
    }
  };

  const refreshCourseStudents = useCallback(async (courseId: number) => {
    try {
      const realStudents = await courseApi.getStudents(courseId);
      if (Array.isArray(realStudents)) {
        setStudents(realStudents.map((s: any, idx: number) => ({
          id: String(s.id || s.user_id || idx),
          mssv: s.mssv || '28211100000',
          name: s.name || s.user_name || 'Sinh viên',
          email: s.email || s.user_email || 'student@duytan.edu.vn',
          role: s.role || 'Sinh viên ghi danh',
          date: s.date || new Date(s.enrolled_at || Date.now()).toLocaleDateString('vi-VN'),
          status: s.status || 'Đang học'
        })));
      }
    } catch {
      setStudents([]);
    }
  }, []);

  useEffect(() => {
    if (activeModule === 'students' && selectedCourse?.id) {
      refreshCourseStudents(selectedCourse.id);
    }
  }, [activeModule, selectedCourse?.id, refreshCourseStudents]);

  const ADMIN_PAGE_SIZE = 50;
  const mapAdminUser = (u: any): AdminUserItem => ({
    id: String(u.id),
    name: u.full_name || u.name,
    email: u.email,
    role: (u.role?.name || u.role || 'STUDENT') as RoleType,
    active: u.is_active ?? true,
    createdAt: u.created_at ? new Date(u.created_at).toISOString().split('T')[0] : '2026-09-01',
  });

  useEffect(() => {
    if (activeModule === 'admin_users' && activeUser?.role === 'ADMIN') {
      adminApi.getUsers(undefined, undefined, 0, ADMIN_PAGE_SIZE).then((realUsers) => {
        if (Array.isArray(realUsers)) {
          setAdminUsers(realUsers.map(mapAdminUser));
          setHasMoreAdminUsers(realUsers.length === ADMIN_PAGE_SIZE);
        }
      }).catch(() => {});
    }
  }, [activeModule, activeUser?.role]);

  const handleLoadMoreAdminUsers = async () => {
    if (isLoadingMoreUsers) return;
    setIsLoadingMoreUsers(true);
    try {
      const more = await adminApi.getUsers(undefined, undefined, adminUsers.length, ADMIN_PAGE_SIZE);
      if (Array.isArray(more)) {
        const mapped = more.map(mapAdminUser);
        setAdminUsers((prev) => [...prev, ...mapped.filter((m) => !prev.some((p) => p.id === m.id))]);
        setHasMoreAdminUsers(more.length === ADMIN_PAGE_SIZE);
      }
    } catch {
      // ignore
    } finally {
      setIsLoadingMoreUsers(false);
    }
  };

  const handleLogout = () => {
    setClientUser(null);
    logout();
    setCourses([]);
    setSelectedCourse(null);
    setChatSessions([]);
    setActiveSessionId('');
    setActiveCitation(null);
    setActiveModule('chat');
    if (window.location.pathname !== '/') {
      window.history.replaceState(null, '', '/');
    }
  };

  const handleProfileUpdated = (updated: User) => {
    updateUser(updated);
    setClientUser({
      id: String(updated.id),
      name: updated.full_name,
      email: updated.email,
      role: (updated.role?.name || activeUser?.role || 'STUDENT') as RoleType,
      created_at: updated.created_at,
      student_code: updated.student_code,
      phone: updated.phone,
      department: updated.department,
    });
  };

  const handleDocumentsMutated = () => {
    setDocumentsRefreshKey((k) => k + 1);
    refreshCourses(selectedCourse?.id);
  };

  const handleAskAssistantFromQuiz = (promptText: string) => {
    setPendingAssistantPrompt(promptText);
    handleSelectModule('chat');
  };

  if (!activeUser) {
    return (
      <>
        <LandingView
          onOpenLogin={() => setShowAuthModal(true)}
          onOpenRegister={() => setShowRegisterModal(true)}
          onOpenEnroll={() => setShowEnrollModal(true)}
        />

        <AuthModal
          isOpen={showAuthModal}
          onClose={() => setShowAuthModal(false)}
          onLogin={async (email, role, name) => {
            setClientUser({ email, role, name });
            setActiveModule('chat');
            window.history.replaceState(null, '', '/chat');
            await refreshCourses();
            setIsAuthReady(true);
            showToast(`Chào mừng ${name} đã đăng nhập thành công!`);
          }}
          onOpenRegister={() => {
            setShowAuthModal(false);
            setShowRegisterModal(true);
          }}
        />

        <RegisterModal
          isOpen={showRegisterModal}
          onClose={() => setShowRegisterModal(false)}
          onRegisterSuccess={async (newStudent) => {
            setClientUser({
              name: `${newStudent.name} (Sinh viên)`,
              email: newStudent.email,
              role: 'STUDENT'
            });
            setActiveModule('chat');
            window.history.replaceState(null, '', '/chat');
            await refreshCourses();
            setIsAuthReady(true);
            showToast(`Đăng ký thành công! Chào mừng sinh viên ${newStudent.name} (${newStudent.mssv})!`);
          }}
          onOpenLogin={() => {
            setShowRegisterModal(false);
            setShowAuthModal(true);
          }}
        />

        <EnrollModal
          isOpen={showEnrollModal}
          onClose={() => setShowEnrollModal(false)}
          onEnrollSuccess={(code) => {
            showToast(`Ghi danh thành công vào môn học với mã ${code}!`);
            setShowAuthModal(true);
          }}
        />
      </>
    );
  }

  return (
    <div className="app-container">
      {toastState && (
        <div
          role="status"
          style={{
            position: 'fixed',
            bottom: '24px',
            right: '24px',
            zIndex: 100,
            backgroundColor: toastState.tone === 'warning' ? 'var(--guardrail-bg)' : 'var(--success-bg)',
            border: `1px solid ${toastState.tone === 'warning' ? 'var(--guardrail-border)' : 'var(--success-border)'}`,
            color: toastState.tone === 'warning' ? 'var(--guardrail-text)' : 'var(--success-text)',
            borderRadius: '10px',
            padding: '10px 16px',
            fontSize: '13.5px',
            boxShadow: 'var(--shadow-lg)',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            maxWidth: '420px',
            animation: 'fadeIn 0.2s ease'
          }}
        >
          {toastState.tone === 'warning' ? <AlertTriangle size={16} style={{ flexShrink: 0 }} /> : <CheckCircle2 size={16} style={{ flexShrink: 0 }} />}
          <span>{toastState.message}</span>
        </div>
      )}

      <Sidebar
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        mobileOpen={mobileSidebarOpen}
        onCloseMobile={() => setMobileSidebarOpen(false)}
        activeModule={activeModule}
        onSelectModule={handleSelectModule}
        user={activeUser}
        onLogout={handleLogout}
        onOpenProfile={(tab = 'profile') => setProfileModalState({ open: true, tab })}
        onOpenChangePassword={() => setProfileModalState({ open: true, tab: 'password' })}
        onRoleAccessDenied={() => showRoleDeniedToast(activeUser.role)}
        courses={courses}
        selectedCourse={selectedCourse}
        onSelectCourse={(c) => setSelectedCourse(c as ExtendedCourse)}
        onOpenEnrollModal={() => setShowEnrollModal(true)}
        onOpenCreateCourseModal={() => setShowCreateCourseModal(true)}
        chatSessions={chatSessions}
        activeSessionId={activeSessionId}
        onSelectSession={setActiveSessionId}
        onNewSession={handleCreateNewSession}
        onDeleteSession={handleDeleteSession}
      />

      <div className="workspace-panel">
        <Header
          selectedCourse={selectedCourse}
          role={activeUser.role}
          activeModule={activeModule}
          userName={activeUser.name}
          onOpenProfile={() => setProfileModalState({ open: true, tab: 'profile' })}
          onToggleMobileSidebar={() => setMobileSidebarOpen((v) => !v)}
        />

        {backendError && (
          <div style={{
            padding: '10px 20px',
            backgroundColor: 'var(--danger-bg)',
            borderBottom: '1px solid var(--danger-border)',
            color: 'var(--danger-text)',
            fontSize: '13px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <AlertTriangle size={16} />
            <span>{backendError}</span>
          </div>
        )}

        <div style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
          {!isAuthReady ? (
            <div style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--text-muted)',
              fontSize: '14px'
            }}>
              Đang xác thực phiên học tập và tải tài liệu môn học...
            </div>
          ) : !selectedCourse && activeModule !== 'admin_users' && activeModule !== 'rag_config' ? (
            <div style={{
              flex: 1,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              padding: '24px'
            }}>
              <div className="empty-guide-card" style={{ maxWidth: '480px', textAlign: 'center' }}>
                <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 8px 0' }}>
                  {activeUser.role === 'STUDENT' ? 'Bạn chưa ghi danh môn học nào' : 'Chưa có môn học nào trong hệ thống'}
                </h2>
                <p style={{ fontSize: '13.5px', color: 'var(--text-muted)', margin: '0 0 18px 0' }}>
                  {activeUser.role === 'STUDENT'
                    ? 'Hãy nhập Mã ghi danh 6 ký tự (VD: SS450A) do Giảng viên cung cấp để tham gia lớp học, xem giáo trình và hỏi đáp với Trợ lý AI.'
                    : 'Hãy tạo môn học mới để hệ thống tự động cấp mã ghi danh 6 ký tự và khởi tạo không gian tài liệu RAG.'}
                </p>
                {activeUser.role === 'STUDENT' ? (
                  <button
                    type="button"
                    onClick={() => setShowEnrollModal(true)}
                    className="btn-academic btn-primary"
                  >
                    <UserPlus size={15} />
                    <span>Ghi danh môn học ngay</span>
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() => setShowCreateCourseModal(true)}
                    className="btn-academic btn-primary"
                  >
                    <BookPlus size={15} />
                    <span>Tạo môn học mới</span>
                  </button>
                )}
              </div>
            </div>
          ) : activeModule === 'chat' && selectedCourse ? (
            <NotebookWorkspace
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              activeSessionTitle={chatSessions.find((s) => s.id === activeSessionId)?.title}
              onNewSession={handleCreateNewSession}
              showToast={(m) => showToast(m)}
              courseId={selectedCourse.id}
              activeSessionId={activeSessionId}
              onSessionCreated={(newId) => {
                setChatSessions((prev) => [{ id: newId, title: 'Cuộc trò chuyện mới' }, ...prev]);
                setActiveSessionId(newId);
              }}
              documentsRefreshKey={documentsRefreshKey}
              onDocumentsMutated={handleDocumentsMutated}
              pendingAssistantPrompt={pendingAssistantPrompt}
              onConsumePendingPrompt={() => setPendingAssistantPrompt(null)}
              onNavigateToQuiz={() => handleSelectModule('quiz')}
              onOpenFullCitation={setActiveCitation}
            />
          ) : null}

          {activeModule === 'analytics' && activeUser.role === 'LECTURER' && selectedCourse && (
            <AnalyticsView
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              isLecturerOrAdmin={true}
              onAskAssistant={undefined}
            />
          )}

          {(activeModule === 'quiz' || activeModule === 'quiz_history') && selectedCourse && (
            <QuizView
              key={`${selectedCourse.id}-${activeModule}`}
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              documentsRefreshKey={documentsRefreshKey}
              initialViewMode={activeModule === 'quiz_history' ? 'history' : 'setup'}
              onOpenCitation={setActiveCitation}
              onAskAssistant={handleAskAssistantFromQuiz}
            />
          )}

          {(activeModule === 'docs' || activeModule === 'ingestion') && selectedCourse && (
            <DocumentsView
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              onDocumentsMutated={handleDocumentsMutated}
            />
          )}

          {activeModule === 'students' && (activeUser.role === 'LECTURER' || activeUser.role === 'ADMIN') && selectedCourse && (
            <StudentsView
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              courseDescription={selectedCourse.description}
              courseSemester={selectedCourse.semester}
              enrollmentCode={selectedCourse.enrollmentCode}
              courses={courses}
              onSelectCourse={(c) => setSelectedCourse(c as ExtendedCourse)}
              students={students}
              onOpenCreateCourse={() => setShowCreateCourseModal(true)}
              onUpdateCourse={async (data) => {
                const updated = await courseApi.updateCourse(selectedCourse.id, data);
                await refreshCourses(updated.id);
                showToast(`Đã cập nhật thông tin môn học ${updated.course_code}!`);
              }}
              onRegenerateCode={async () => {
                const updated = await courseApi.regenerateCode(selectedCourse.id);
                await refreshCourses(updated.id);
                showToast(`Đã tạo mã ghi danh mới: ${updated.enrollment_code}`);
              }}
              onDeleteCourse={async () => {
                const deletedCode = selectedCourse.code;
                await courseApi.deleteCourse(selectedCourse.id);
                await refreshCourses();
                showToast(`Đã xóa môn học ${deletedCode}!`);
              }}
              onRemoveStudent={async (studentId, studentName) => {
                await courseApi.removeStudent(selectedCourse.id, studentId);
                await refreshCourseStudents(selectedCourse.id);
                showToast(`Đã xóa sinh viên "${studentName}" khỏi lớp ${selectedCourse.code}.`);
              }}
            />
          )}

          {activeModule === 'admin_users' && activeUser.role === 'ADMIN' && (
            <AdminUsersView
              users={adminUsers}
              currentUserEmail={activeUser.email}
              hasMore={hasMoreAdminUsers}
              isLoadingMore={isLoadingMoreUsers}
              onLoadMore={handleLoadMoreAdminUsers}
              onToggleStatus={async (userId) => {
                const target = adminUsers.find((u) => u.id === userId);
                if (!target) return;
                try {
                  const updated = await adminApi.updateUserStatus(userId, !target.active);
                  setAdminUsers((prev) =>
                    prev.map((u) => (u.id === userId ? { ...u, active: updated.is_active } : u))
                  );
                  showToast('Đã cập nhật trạng thái tài khoản trên cơ sở dữ liệu!');
                } catch (err: any) {
                  showToast('Lỗi cập nhật trạng thái: ' + (err.response?.data?.detail || err.message), 'warning');
                }
              }}
              onChangeRole={async (userId, newRole) => {
                try {
                  const updated = await adminApi.updateUserRole(userId, newRole);
                  const resolvedRole = (updated.role?.name || newRole) as RoleType;
                  setAdminUsers((prev) =>
                    prev.map((u) => (u.id === userId ? { ...u, role: resolvedRole } : u))
                  );
                  showToast(`Đã phân quyền tài khoản thành công sang ${resolvedRole}!`);
                } catch (err: any) {
                  showToast('Lỗi đổi vai trò: ' + (err.response?.data?.detail || err.message), 'warning');
                }
              }}
              onCreateUser={async (payload) => {
                const created = await adminApi.createUser(payload);
                const newItem: AdminUserItem = {
                  id: String(created.id),
                  name: created.full_name,
                  email: created.email,
                  role: (created.role?.name || payload.role) as RoleType,
                  active: created.is_active ?? true,
                  createdAt: created.created_at
                    ? new Date(created.created_at).toISOString().split('T')[0]
                    : new Date().toISOString().split('T')[0],
                };
                setAdminUsers((prev) => [newItem, ...prev.filter((u) => u.id !== newItem.id)]);
                showToast(`Đã tạo tài khoản ${newItem.role}: ${newItem.email}!`);
                return created;
              }}
              onResetPassword={async (userId, newPassword) => {
                const res = await adminApi.resetUserPassword(userId, newPassword);
                showToast(res.message || 'Đã đặt lại mật khẩu thành công!');
              }}
            />
          )}

          {(activeModule === 'benchmark' || activeModule === 'rag_config') && activeUser.role === 'ADMIN' && (
            <BenchmarkView
              isAdmin={true}
              canRunBenchmark={true}
              courseId={selectedCourse?.id}
              courseCode={selectedCourse?.code}
              courseTitle={selectedCourse?.title}
              viewMode={activeModule === 'rag_config' ? 'config' : 'benchmark'}
            />
          )}
        </div>
      </div>

      <CitationDrawer
        citation={activeCitation}
        onClose={() => setActiveCitation(null)}
      />

      <ProfileModal
        isOpen={profileModalState.open}
        initialTab={profileModalState.tab}
        user={{
          id: activeUser.id,
          full_name: activeUser.name,
          email: activeUser.email,
          role: { name: activeUser.role },
          created_at: activeUser.created_at,
          student_code: activeUser.student_code,
          phone: activeUser.phone,
          department: activeUser.department,
        }}
        onClose={() => setProfileModalState((prev) => ({ ...prev, open: false }))}
        onProfileUpdated={handleProfileUpdated}
        onSuccess={(msg) => showToast(msg)}
      />

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onLogin={async (email, role, name) => {
          setClientUser({ email, role, name });
          setActiveModule('chat');
          window.history.replaceState(null, '', '/chat');
          await refreshCourses();
          setIsAuthReady(true);
          showToast(`Chào mừng ${name} đã đăng nhập!`);
        }}
        onOpenRegister={() => {
          setShowAuthModal(false);
          setShowRegisterModal(true);
        }}
      />

      <RegisterModal
        isOpen={showRegisterModal}
        onClose={() => setShowRegisterModal(false)}
        onRegisterSuccess={async (newStudent) => {
          setClientUser({
            name: `${newStudent.name} (Sinh viên)`,
            email: newStudent.email,
            role: 'STUDENT'
          });
          setActiveModule('chat');
          window.history.replaceState(null, '', '/chat');
          await refreshCourses();
          setIsAuthReady(true);
          showToast(`Đăng ký thành công! Chào mừng sinh viên ${newStudent.name}!`);
        }}
        onOpenLogin={() => {
          setShowRegisterModal(false);
          setShowAuthModal(true);
        }}
      />

      <EnrollModal
        isOpen={showEnrollModal}
        onClose={() => setShowEnrollModal(false)}
        onEnrollSuccess={async (code, enrolledCourse) => {
          await refreshCourses(enrolledCourse?.id);
          setDocumentsRefreshKey((k) => k + 1);
          const label = enrolledCourse?.course_code
            ? `${enrolledCourse.course_code} (Mã ${code})`
            : `mã ${code}`;
          showToast(`Ghi danh thành công vào môn học ${label}!`);
        }}
      />

      <CreateCourseModal
        isOpen={showCreateCourseModal}
        onClose={() => setShowCreateCourseModal(false)}
        onCreateSuccess={(newCourse) => {
          setCourses((prev) => [...prev, newCourse]);
          setSelectedCourse(newCourse);
          showToast(`Đã tạo thành công môn học ${newCourse.code}!`);
        }}
      />
    </div>
  );
};
