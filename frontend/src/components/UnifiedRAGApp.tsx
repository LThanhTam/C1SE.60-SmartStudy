import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Sidebar } from './Sidebar';
import type { Course, ChatSession } from './Sidebar';
import { Header } from './Header';
import { NotebookWorkspace } from './NotebookWorkspace';
import { CitationDrawer } from './CitationDrawer';
import type { CitationData } from './CitationDrawer';
import { QuizView } from './QuizView';
import { DocumentsView } from './DocumentsView';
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
import { CheckCircle2 } from 'lucide-react';
import { authApi, courseApi, adminApi, chatApi } from '../services/api';

const SEEDED_CREDENTIALS = {
  STUDENT: { email: 'student1@duytan.edu.vn', password: 'Password@123', name: 'Lê Thanh Tâm (Sinh viên)' },
  LECTURER: { email: 'lecturer1@duytan.edu.vn', password: 'Password@123', name: 'TS. Hong Soon Goo (Giảng viên)' },
  ADMIN: { email: 'admin@smartstudy.edu.vn', password: 'Admin@123456', name: 'Quản trị viên Hệ thống' }
};

const INITIAL_COURSES: Course[] = [
  { id: 1, code: 'CMU-SE 450', title: 'Đồ án Kỹ thuật phần mềm 1 (Capstone 1)', count: 3, collection: 'course_cmu_se_450' },
  { id: 2, code: 'CMU-SE 403', title: 'Kiến trúc & Thiết kế phần mềm nâng cao', count: 2, collection: 'course_cmu_se_403' },
  { id: 3, code: 'CMU-CS 311', title: 'Trí tuệ nhân tạo & Mô hình ngôn ngữ lớn', count: 4, collection: 'course_cmu_cs_311' }
];

const INITIAL_STUDENTS: StudentItem[] = [
  { id: 'st_01', mssv: '28211101234', name: 'Lê Thanh Tâm', email: 'student1@duytan.edu.vn', role: 'Leader / RAG Engineer', date: '05/09/2026', status: 'Đang học' },
  { id: 'st_02', mssv: '28211102345', name: 'Lê Văn Nghĩa', email: 'nghia.le@duytan.edu.vn', role: 'Backend & Database', date: '05/09/2026', status: 'Đang học' },
  { id: 'st_03', mssv: '28211103456', name: 'Lê Thị Diễm Trinh', email: 'trinh.le@duytan.edu.vn', role: 'Frontend & UI/UX', date: '05/09/2026', status: 'Đang học' },
  { id: 'st_04', mssv: '28211104567', name: 'Lê Thị Thanh Nguyệt', email: 'nguyet.le@duytan.edu.vn', role: 'Frontend & API', date: '05/09/2026', status: 'Đang học' },
  { id: 'st_05', mssv: '28211105678', name: 'Kiều Minh Thư', email: 'thu.kieu@duytan.edu.vn', role: 'AI Prompt & QA Tester', date: '05/09/2026', status: 'Đang học' }
];

const INITIAL_ADMIN_USERS: AdminUserItem[] = [
  { id: 'u1', name: 'Lê Thanh Tâm', email: 'student1@duytan.edu.vn', role: 'STUDENT', active: true, createdAt: '2026-09-01' },
  { id: 'u2', name: 'TS. Hong Soon Goo', email: 'lecturer1@duytan.edu.vn', role: 'LECTURER', active: true, createdAt: '2026-08-15' },
  { id: 'u3', name: 'Quản trị viên Hệ thống', email: 'admin@smartstudy.edu.vn', role: 'ADMIN', active: true, createdAt: '2026-08-01' },
  { id: 'u4', name: 'Lê Văn Nghĩa', email: 'nghia.le@duytan.edu.vn', role: 'STUDENT', active: true, createdAt: '2026-09-02' },
  { id: 'u5', name: 'Lê Thị Diễm Trinh', email: 'trinh.le@duytan.edu.vn', role: 'STUDENT', active: true, createdAt: '2026-09-02' }
];

export const UnifiedRAGApp: React.FC = () => {
  const { user: authUser, logout } = useAuth();

  // Active client user representation (supports both real backend user and presentation mode)
  const [clientUser, setClientUser] = useState<{
    name: string;
    email: string;
    role: 'STUDENT' | 'LECTURER' | 'ADMIN';
  } | null>(() => {
    return {
      name: 'Lê Thanh Tâm (Sinh viên)',
      email: 'student1@duytan.edu.vn',
      role: 'STUDENT'
    };
  });

  const activeUser = authUser
    ? {
        name: authUser.full_name,
        email: authUser.email,
        role: (authUser.role?.name || 'STUDENT') as 'STUDENT' | 'LECTURER' | 'ADMIN'
      }
    : clientUser;

  // Layout & Navigation State
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [activeModule, setActiveModule] = useState<
    'chat' | 'quiz' | 'docs' | 'ingestion' | 'students' | 'benchmark' | 'admin_users'
  >('chat');

  // Courses State
  const [courses, setCourses] = useState<Course[]>(INITIAL_COURSES);
  const [selectedCourse, setSelectedCourse] = useState<Course>(INITIAL_COURSES[0]);

  // Chat Sessions State (synced with Backend API)
  const [chatSessions, setChatSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState('');

  // Citation Drawer State
  const [activeCitation, setActiveCitation] = useState<CitationData | null>(null);

  // Modals State
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [showEnrollModal, setShowEnrollModal] = useState(false);
  const [showCreateCourseModal, setShowCreateCourseModal] = useState(false);

  // Enrolled Students & Admin Users
  const [students, setStudents] = useState<StudentItem[]>(INITIAL_STUDENTS);
  const [adminUsers, setAdminUsers] = useState<AdminUserItem[]>(INITIAL_ADMIN_USERS);

  // Global Notification Toast
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  // Initial load: authenticate with seeded student credentials and fetch real courses
  useEffect(() => {
    const token = localStorage.getItem('smartstudy_access_token');
    const initAuthAndCourses = async () => {
      try {
        if (!token) {
          const creds = SEEDED_CREDENTIALS.STUDENT;
          const tokenRes = await authApi.login({ email: creds.email, password: creds.password });
          localStorage.setItem('smartstudy_access_token', tokenRes.access_token);
          localStorage.setItem('smartstudy_refresh_token', tokenRes.refresh_token);
        }
        const realCourses = await courseApi.getCourses();
        if (Array.isArray(realCourses) && realCourses.length > 0) {
          const mapped: Course[] = realCourses.map((c: any) => ({
            id: c.id,
            code: c.course_code,
            title: c.title,
            count: c.total_documents || 1,
            collection: `course_${c.id}`
          }));
          setCourses(mapped);
          setSelectedCourse(mapped[0]);
        }
      } catch {
        // keep fallback courses if offline
      }
    };
    initAuthAndCourses();
  }, []);

  // Fetch real chat sessions when selected course changes
  useEffect(() => {
    if (!selectedCourse?.id) return;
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
  }, [selectedCourse?.id]);

  const handleCreateNewSession = async () => {
    try {
      const newSession = await chatApi.createSession(selectedCourse.id, 'Cuộc trò chuyện mới');
      const sessionItem: ChatSession = { id: String(newSession.id), title: newSession.title };
      setChatSessions((prev) => [sessionItem, ...prev]);
      setActiveSessionId(String(newSession.id));
      showToast('Đã tạo phiên hỏi đáp mới!');
    } catch {
      const fallbackId = `s_${Date.now()}`;
      setChatSessions((prev) => [{ id: fallbackId, title: 'Cuộc trò chuyện mới' }, ...prev]);
      setActiveSessionId(fallbackId);
    }
  };

  const handleDeleteSession = async (id: string) => {
    try {
      if (!id.startsWith('s_')) {
        await chatApi.deleteSession(id);
      }
    } catch {
      // ignore
    }
    setChatSessions((prev) => prev.filter((s) => s.id !== id));
    if (activeSessionId === id) {
      setActiveSessionId('');
    }
  };

  // Fetch real students when students module is active
  useEffect(() => {
    if (activeModule === 'students' && selectedCourse?.id) {
      courseApi.getStudents(selectedCourse.id).then((realStudents) => {
        if (Array.isArray(realStudents)) {
          setStudents(realStudents.map((s: any, idx: number) => ({
            id: String(s.user_id || idx),
            mssv: s.mssv || '28211100000',
            name: s.user_name || s.name || 'Sinh viên',
            email: s.user_email || s.email || 'student@duytan.edu.vn',
            role: 'Sinh viên ghi danh',
            date: new Date(s.enrolled_at || Date.now()).toLocaleDateString('vi-VN'),
            status: 'Đang học'
          })));
        }
      }).catch(() => {});
    }
  }, [activeModule, selectedCourse?.id]);

  // Fetch real admin users when admin_users module is active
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

  // Switch role helper with REAL backend JWT authentication
  const handleQuickSwitchRole = async (targetRole: 'STUDENT' | 'LECTURER' | 'ADMIN') => {
    try {
      const creds = SEEDED_CREDENTIALS[targetRole];
      const tokenRes = await authApi.login({ email: creds.email, password: creds.password });
      localStorage.setItem('smartstudy_access_token', tokenRes.access_token);
      localStorage.setItem('smartstudy_refresh_token', tokenRes.refresh_token);

      setClientUser({
        role: targetRole,
        name: creds.name,
        email: creds.email
      });
      showToast(`Đã chuyển vai trò thật sang ${creds.name} (JWT token cập nhật)`);

      // Refresh courses for the switched role
      const realCourses = await courseApi.getCourses();
      if (Array.isArray(realCourses) && realCourses.length > 0) {
        const mapped: Course[] = realCourses.map((c: any) => ({
          id: c.id,
          code: c.course_code,
          title: c.title,
          count: c.total_documents || 1,
          collection: `course_${c.id}`
        }));
        setCourses(mapped);
        setSelectedCourse(mapped[0]);
      }
    } catch (err: any) {
      showToast('Lỗi đăng nhập đổi vai trò: ' + (err.message || 'Lỗi mạng'));
    }

    // Reset module if current role cannot access it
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

  // If not logged in and not in clientUser presentation mode, show clean academic landing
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
          onLogin={(email, role, name) => {
            setClientUser({ email, role, name });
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
          onRegisterSuccess={(newStudent) => {
            setStudents((prev) => [newStudent, ...prev]);
            setAdminUsers((prev) => [
              {
                id: `u_${Date.now()}`,
                name: newStudent.name,
                email: newStudent.email,
                role: 'STUDENT',
                active: true,
                createdAt: new Date().toISOString().split('T')[0]
              },
              ...prev
            ]);
            setClientUser({
              name: `${newStudent.name} (Sinh viên)`,
              email: newStudent.email,
              role: 'STUDENT'
            });
            showToast(`🎉 Đăng ký thành công! Chào mừng sinh viên ${newStudent.name} (${newStudent.mssv})!`);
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
      {/* Toast Notification */}
      {toastMessage && (
        <div style={{
          position: 'fixed',
          top: '20px',
          right: '24px',
          zIndex: 100,
          backgroundColor: 'var(--success-bg)',
          border: '1px solid var(--success-border)',
          color: 'var(--success-text)',
          borderRadius: '8px',
          padding: '10px 16px',
          fontSize: '13.5px',
          boxShadow: 'var(--shadow-md)',
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          animation: 'fadeIn 0.2s ease'
        }}>
          <CheckCircle2 size={16} />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* 2-Column Clean Layout: Sidebar + Main Workspace */}
      <Sidebar
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
        activeModule={activeModule}
        onSelectModule={setActiveModule}
        user={activeUser}
        onLogout={handleLogout}
        courses={courses}
        selectedCourse={selectedCourse}
        onSelectCourse={setSelectedCourse}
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
        />

        {/* Workspace Modules View */}
        <div style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
          {activeModule === 'chat' && (
            <NotebookWorkspace
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
              activeSessionTitle={chatSessions.find((s) => s.id === activeSessionId)?.title}
              onNewSession={handleCreateNewSession}
              showToast={showToast}
              courseId={selectedCourse.id}
              activeSessionId={activeSessionId}
              onSessionCreated={(newId) => {
                setChatSessions((prev) => [{ id: newId, title: 'Cuộc trò chuyện mới' }, ...prev]);
                setActiveSessionId(newId);
              }}
            />
          )}

          {activeModule === 'quiz' && (
            <QuizView
              courseCode={selectedCourse.code}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
            />
          )}

          {(activeModule === 'docs' || activeModule === 'ingestion') && (
            <DocumentsView
              courseCode={selectedCourse.code}
              courseTitle={selectedCourse.title}
              isLecturerOrAdmin={activeUser.role !== 'STUDENT'}
            />
          )}

          {activeModule === 'students' && (
            <StudentsView
              courseCode={selectedCourse.code}
              students={students}
            />
          )}

          {activeModule === 'admin_users' && (
            <AdminUsersView
              users={adminUsers}
              onToggleStatus={(userId) => {
                setAdminUsers((prev) =>
                  prev.map((u) => (u.id === userId ? { ...u, active: !u.active } : u))
                );
                showToast('Đã cập nhật trạng thái tài khoản!');
              }}
              onChangeRole={(userId, newRole) => {
                setAdminUsers((prev) =>
                  prev.map((u) => (u.id === userId ? { ...u, role: newRole } : u))
                );
                showToast(`Đã phân quyền tài khoản thành công sang ${newRole}!`);
              }}
            />
          )}

          {activeModule === 'benchmark' && (
            <BenchmarkView isAdmin={activeUser.role === 'ADMIN'} />
          )}
        </div>
      </div>

      {/* Citation Slide Drawer (Appears only when user clicks a citation badge) */}
      <CitationDrawer
        citation={activeCitation}
        onClose={() => setActiveCitation(null)}
      />

      {/* Action Modals */}
      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onLogin={(email, role, name) => {
          setClientUser({ email, role, name });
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
        onRegisterSuccess={(newStudent) => {
          setStudents((prev) => [newStudent, ...prev]);
          setAdminUsers((prev) => [
            {
              id: `u_${Date.now()}`,
              name: newStudent.name,
              email: newStudent.email,
              role: 'STUDENT',
              active: true,
              createdAt: new Date().toISOString().split('T')[0]
            },
            ...prev
          ]);
          setClientUser({
            name: `${newStudent.name} (Sinh viên)`,
            email: newStudent.email,
            role: 'STUDENT'
          });
          showToast(`🎉 Đăng ký thành công! Chào mừng sinh viên ${newStudent.name}!`);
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
