import React, { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import { Sidebar } from './Sidebar';
import type { Course, ChatSession, ActiveModuleType } from './Sidebar';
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
import { CheckCircle2, AlertTriangle } from 'lucide-react';
import { authApi, courseApi, adminApi, chatApi } from '../services/api';

const SEEDED_CREDENTIALS = {
  STUDENT: { email: 'student1@duytan.edu.vn', password: 'Password@123', name: 'Lê Thanh Tâm (Sinh viên)' },
  LECTURER: { email: 'lecturer1@duytan.edu.vn', password: 'Password@123', name: 'TS. Hong Soon Goo (Giảng viên)' },
  ADMIN: { email: 'admin@smartstudy.edu.vn', password: 'Admin@123456', name: 'Quản trị viên Hệ thống' }
};

interface ExtendedCourse extends Course {
  enrollmentCode?: string;
}

const PLACEHOLDER_COURSE: ExtendedCourse = {
  id: 1,
  code: 'CMU-SE 450',
  title: 'Capstone Project 1 - Kỹ thuật phần mềm',
  count: 0,
  collection: 'course_1',
  enrollmentCode: 'SS450A'
};

export const UnifiedRAGApp: React.FC = () => {
  const { user: authUser, logout } = useAuth();

  const [clientUser, setClientUser] = useState<{
    id?: string;
    name: string;
    email: string;
    role: 'STUDENT' | 'LECTURER' | 'ADMIN';
  } | null>(() => {
    const saved = localStorage.getItem('smartstudy_user');
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        return {
          id: parsed.id ? String(parsed.id) : undefined,
          name: parsed.full_name || 'Người dùng',
          email: parsed.email,
          role: (parsed.role?.name || 'STUDENT') as 'STUDENT' | 'LECTURER' | 'ADMIN'
        };
      } catch {
        // ignore
      }
    }
    return {
      name: 'Lê Thanh Tâm (Sinh viên)',
      email: 'student1@duytan.edu.vn',
      role: 'STUDENT'
    };
  });

  const activeUser = authUser
    ? {
        id: String(authUser.id),
        name: authUser.full_name,
        email: authUser.email,
        role: (authUser.role?.name || 'STUDENT') as 'STUDENT' | 'LECTURER' | 'ADMIN'
      }
    : clientUser;

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false);
  const [activeModule, setActiveModule] = useState<ActiveModuleType>('chat');
  const [isAuthReady, setIsAuthReady] = useState<boolean>(() =>
    Boolean(localStorage.getItem('smartstudy_access_token'))
  );

  const [courses, setCourses] = useState<ExtendedCourse[]>([PLACEHOLDER_COURSE]);
  const [selectedCourse, setSelectedCourse] = useState<ExtendedCourse>(PLACEHOLDER_COURSE);
  const [documentsRefreshKey, setDocumentsRefreshKey] = useState<number>(0);

  const [chatSessions, setChatSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState('');
  const [pendingAssistantPrompt, setPendingAssistantPrompt] = useState<string | null>(null);

  const [activeCitation, setActiveCitation] = useState<CitationData | null>(null);

  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [showEnrollModal, setShowEnrollModal] = useState(false);
  const [showCreateCourseModal, setShowCreateCourseModal] = useState(false);

  const [students, setStudents] = useState<StudentItem[]>([]);
  const [adminUsers, setAdminUsers] = useState<AdminUserItem[]>([]);

  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [backendError, setBackendError] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const refreshCourses = useCallback(async (keepSelectedId?: number) => {
    try {
      const realCourses = await courseApi.getCourses();
      setBackendError(null);
      if (Array.isArray(realCourses) && realCourses.length > 0) {
        const mapped: ExtendedCourse[] = realCourses.map((c: any) => ({
          id: c.id,
          code: c.course_code,
          title: c.title,
          count: c.total_documents || 0,
          collection: `course_${c.id}`,
          enrollmentCode: c.enrollment_code
        }));
        setCourses(mapped);
        setSelectedCourse((prev) => {
          const targetId = keepSelectedId ?? prev?.id;
          return mapped.find((m) => m.id === targetId) || mapped[0];
        });
      }
    } catch (err: any) {
      if (!err.response) {
        setBackendError('Không thể kết nối tới Backend FastAPI. Vui lòng kiểm tra server đang chạy tại cổng 8000.');
      }
    }
  }, []);

  useEffect(() => {
    const initAuthAndCourses = async () => {
      const token = localStorage.getItem('smartstudy_access_token');
      try {
        if (!token && activeUser) {
          const creds = SEEDED_CREDENTIALS[activeUser.role] || SEEDED_CREDENTIALS.STUDENT;
          const tokenRes = await authApi.login({ email: creds.email, password: creds.password });
          localStorage.setItem('smartstudy_access_token', tokenRes.access_token);
          localStorage.setItem('smartstudy_refresh_token', tokenRes.refresh_token);
          localStorage.setItem('smartstudy_user', JSON.stringify(tokenRes.user));
          setClientUser({
            id: String(tokenRes.user.id),
            name: tokenRes.user.full_name || creds.name,
            email: tokenRes.user.email,
            role: (tokenRes.user.role?.name || activeUser.role) as 'STUDENT' | 'LECTURER' | 'ADMIN'
          });
        } else if (token && !activeUser?.id) {
          try {
            const me = await authApi.getMe();
            localStorage.setItem('smartstudy_user', JSON.stringify(me));
            setClientUser((prev) => prev ? { ...prev, id: String(me.id) } : prev);
          } catch {
            // ignore
          }
        }
        await refreshCourses();
        setDocumentsRefreshKey((k) => k + 1);
      } catch (err: any) {
        if (!err.response) {
          setBackendError('Không thể kết nối tới Backend FastAPI. Vui lòng khởi chạy uvicorn app.main:app --port 8000.');
        }
      } finally {
        setIsAuthReady(true);
      }
    };
    initAuthAndCourses();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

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
    if (!isAuthReady || !selectedCourse?.id) return;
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
  }, [isAuthReady, selectedCourse?.id]);

  const handleCreateNewSession = async () => {
    try {
      const newSession = await chatApi.createSession(selectedCourse.id, 'Cuộc trò chuyện mới');
      const sessionItem: ChatSession = { id: String(newSession.id), title: newSession.title };
      setChatSessions((prev) => [sessionItem, ...prev]);
      setActiveSessionId(String(newSession.id));
      showToast('Đã tạo phiên hỏi đáp mới!');
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      showToast(typeof detail === 'string' ? detail : 'Không thể tạo phiên hỏi đáp mới.');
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

  useEffect(() => {
    if (activeModule === 'students' && selectedCourse?.id) {
      courseApi.getStudents(selectedCourse.id).then((realStudents) => {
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
      }).catch(() => {
        setStudents([]);
      });
    }
  }, [activeModule, selectedCourse?.id]);

  useEffect(() => {
    if (activeModule === 'admin_users') {
      adminApi.getUsers().then((realUsers) => {
        if (Array.isArray(realUsers)) {
          setAdminUsers(realUsers.map((u: any) => ({
            id: String(u.id),
            name: u.full_name || u.name,
            email: u.email,
            role: (u.role?.name || u.role || 'STUDENT') as any,
            active: u.is_active ?? true,
            createdAt: u.created_at ? new Date(u.created_at).toISOString().split('T')[0] : '2026-09-01'
          })));
        }
      }).catch(() => {});
    }
  }, [activeModule]);

  const handleQuickSwitchRole = async (targetRole: 'STUDENT' | 'LECTURER' | 'ADMIN') => {
    try {
      const creds = SEEDED_CREDENTIALS[targetRole];
      const tokenRes = await authApi.login({ email: creds.email, password: creds.password });
      localStorage.setItem('smartstudy_access_token', tokenRes.access_token);
      localStorage.setItem('smartstudy_refresh_token', tokenRes.refresh_token);
      localStorage.setItem('smartstudy_user', JSON.stringify(tokenRes.user));

      setClientUser({
        id: String(tokenRes.user.id),
        role: targetRole,
        name: creds.name,
        email: creds.email
      });
      setBackendError(null);
      showToast(`Đã xác thực JWT sang vai trò ${creds.name}`);

      await refreshCourses();
      setDocumentsRefreshKey((k) => k + 1);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      showToast('Lỗi đăng nhập đổi vai trò: ' + (typeof detail === 'string' ? detail : err.message || 'Lỗi mạng'));
    }

    if (targetRole === 'STUDENT' && (activeModule === 'ingestion' || activeModule === 'students' || activeModule === 'admin_users')) {
      setActiveModule('chat');
    } else if (targetRole === 'LECTURER' && activeModule === 'admin_users') {
      setActiveModule('chat');
    }
  };

  const handleLogout = () => {
    setClientUser(null);
    logout();
    setActiveCitation(null);
  };

  const handleDocumentsMutated = () => {
    setDocumentsRefreshKey((k) => k + 1);
    refreshCourses(selectedCourse.id);
  };

  const handleAskAssistantFromQuiz = (promptText: string) => {
    setPendingAssistantPrompt(promptText);
    setActiveModule('chat');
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
            await refreshCourses();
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
            await refreshCourses();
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
      {toastMessage && (
        <div style={{
          position: 'fixed',
          bottom: '24px',
          right: '24px',
          zIndex: 100,
          backgroundColor: 'var(--success-bg)',
          border: '1px solid var(--success-border)',
          color: 'var(--success-text)',
          borderRadius: '10px',
          padding: '10px 16px',
          fontSize: '13.5px',
          boxShadow: 'var(--shadow-lg)',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          animation: 'fadeIn 0.2s ease'
        }}>
          <CheckCircle2 size={16} />
          <span>{toastMessage}</span>
        </div>
      )}

      <Sidebar
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        mobileOpen={mobileSidebarOpen}
        onCloseMobile={() => setMobileSidebarOpen(false)}
        activeModule={activeModule}
        onSelectModule={setActiveModule}
        user={activeUser}
        onLogout={handleLogout}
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
        onQuickSwitchRole={handleQuickSwitchRole}
      />

      <div className="workspace-panel">
        <Header
          selectedCourse={selectedCourse}
          role={activeUser.role}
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
          ) : activeModule === 'chat' && (
            <NotebookWorkspace
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              currentUserId={activeUser.id}
              activeSessionTitle={chatSessions.find((s) => s.id === activeSessionId)?.title}
              onNewSession={handleCreateNewSession}
              showToast={showToast}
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
              onNavigateToQuiz={() => setActiveModule('quiz')}
              onOpenFullCitation={setActiveCitation}
            />
          )}

          {activeModule === 'analytics' && (
            <AnalyticsView
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              onAskAssistant={handleAskAssistantFromQuiz}
            />
          )}

          {activeModule === 'quiz' && (
            <QuizView
              key={selectedCourse.id}
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              documentsRefreshKey={documentsRefreshKey}
              onOpenCitation={setActiveCitation}
              onAskAssistant={handleAskAssistantFromQuiz}
            />
          )}

          {(activeModule === 'docs' || activeModule === 'ingestion') && (
            <DocumentsView
              courseId={selectedCourse.id}
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              currentUserId={activeUser.id}
              onDocumentsMutated={handleDocumentsMutated}
            />
          )}

          {activeModule === 'students' && (
            <StudentsView
              courseCode={selectedCourse.code}
              enrollmentCode={selectedCourse.enrollmentCode}
              students={students}
            />
          )}

          {activeModule === 'admin_users' && (
            <AdminUsersView
              users={adminUsers}
              currentUserEmail={activeUser.email}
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
                  showToast('Lỗi cập nhật trạng thái: ' + (err.response?.data?.detail || err.message));
                }
              }}
              onChangeRole={async (userId, newRole) => {
                try {
                  const updated = await adminApi.updateUserRole(userId, newRole);
                  const resolvedRole = (updated.role?.name || newRole) as 'STUDENT' | 'LECTURER' | 'ADMIN';
                  setAdminUsers((prev) =>
                    prev.map((u) => (u.id === userId ? { ...u, role: resolvedRole } : u))
                  );
                  showToast(`Đã phân quyền tài khoản thành công sang ${resolvedRole}!`);
                } catch (err: any) {
                  showToast('Lỗi đổi vai trò: ' + (err.response?.data?.detail || err.message));
                }
              }}
            />
          )}

          {activeModule === 'benchmark' && (
            <BenchmarkView
              isAdmin={activeUser.role === 'ADMIN'}
              canRunBenchmark={activeUser.role !== 'STUDENT'}
              courseId={selectedCourse.id}
            />
          )}
        </div>
      </div>

      <CitationDrawer
        citation={activeCitation}
        onClose={() => setActiveCitation(null)}
      />

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onLogin={async (email, role, name) => {
          setClientUser({ email, role, name });
          await refreshCourses();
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
          await refreshCourses();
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
          showToast(`Ghi danh thành công vào môn học với mã ${code}!`);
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
