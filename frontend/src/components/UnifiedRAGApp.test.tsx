import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ThemeProvider } from '../context/ThemeContext';
import { AuthProvider } from '../context/AuthContext';
import { UnifiedRAGApp } from './UnifiedRAGApp';
import { adminApi, apiClient, authApi, chatApi, courseApi, documentApi, userApi } from '../services/api';
import type { RoleName, User } from '../types/auth';

const buildUser = (role: RoleName, overrides: Partial<User> = {}): User => ({
  id: `${role.toLowerCase()}-1`,
  email: `${role.toLowerCase()}@duytan.edu.vn`,
  full_name:
    role === 'ADMIN'
      ? 'Quản trị viên Hệ thống'
      : role === 'LECTURER'
      ? 'TS. Hong Soon Goo'
      : 'Lê Thanh Tâm',
  role_id: role === 'ADMIN' ? 1 : role === 'LECTURER' ? 2 : 3,
  is_active: true,
  created_at: '2026-09-01T00:00:00Z',
  role: { id: role === 'ADMIN' ? 1 : role === 'LECTURER' ? 2 : 3, name: role },
  ...overrides,
});

const renderAppWithRoleSession = (role: RoleName, initialPath = '/chat') => {
  window.history.replaceState(null, '', initialPath);
  const user = buildUser(role);
  localStorage.setItem('smartstudy_access_token', `token-${role}`);
  localStorage.setItem('smartstudy_refresh_token', `refresh-${role}`);
  localStorage.setItem('smartstudy_user', JSON.stringify(user));

  vi.spyOn(authApi, 'getMe').mockResolvedValue(user);
  vi.spyOn(courseApi, 'getCourses').mockResolvedValue([
    {
      id: 1,
      course_code: 'CMU-SE 450',
      title: 'Capstone Project 1 - Kỹ thuật phần mềm',
      total_documents: 2,
      enrollment_code: 'SS450A',
    },
  ]);
  vi.spyOn(chatApi, 'getSessions').mockResolvedValue([]);
  vi.spyOn(documentApi, 'getDocuments').mockResolvedValue([]);
  vi.spyOn(adminApi, 'getUsers').mockResolvedValue([user]);
  vi.spyOn(adminApi, 'getRagConfig').mockResolvedValue({
    cosine_threshold: 0.5,
    top_k: 4,
    chunk_size: 600,
    chunk_overlap: 100,
  });
  vi.spyOn(courseApi, 'getStudents').mockResolvedValue([]);

  return render(
    <ThemeProvider>
      <AuthProvider>
        <UnifiedRAGApp />
      </AuthProvider>
    </ThemeProvider>
  );
};

describe('UnifiedRAGApp strict RBAC sidebar, route guard, and auth integration', () => {
  const originalAdapter = apiClient.defaults.adapter;

  beforeEach(() => {
    localStorage.clear();
    window.history.replaceState(null, '', '/');
    document.documentElement.classList.remove('dark');
    document.documentElement.style.colorScheme = '';
    apiClient.defaults.adapter = async (config) => {
      throw new Error(`Unexpected unmocked API call: ${config.method} ${config.url}`);
    };
  });

  afterEach(() => {
    apiClient.defaults.adapter = originalAdapter;
    vi.restoreAllMocks();
    localStorage.clear();
    window.history.replaceState(null, '', '/');
    document.documentElement.classList.remove('dark');
  });

  it('shows LandingView when unauthenticated (no hardcoded auto-login)', async () => {
    render(
      <ThemeProvider>
        <AuthProvider>
          <UnifiedRAGApp />
        </AuthProvider>
      </ThemeProvider>
    );

    const loginButtons = await screen.findAllByRole('button', { name: 'Bắt đầu ngay' });
    expect(loginButtons.length).toBeGreaterThan(0);
  });

  it('opens STUDENT in shared RAG Chat with 3 role groups, blocks locked roles, and supports ThemeToggle', async () => {
    const user = userEvent.setup();
    renderAppWithRoleSession('STUDENT');

    expect(
      await screen.findByText('Không gian hỏi đáp bám sát bài giảng (Grounded Workspace)')
    ).toBeInTheDocument();

    const sidebar = document.querySelector('aside.app-sidebar') as HTMLElement;
    const nav = within(sidebar).getByRole('navigation');
    expect(within(nav).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();

    // Clicking locked Admin role keeps menu locked and triggers permission toast
    const roleGroup = within(nav).getByRole('group', { name: 'Chức năng theo vai trò' });
    const adminGroup = within(roleGroup).getByRole('button', { name: /Admin/i });
    await user.click(adminGroup);
    expect(
      await screen.findByText(/Tài khoản của bạn thuộc vai trò Sinh viên, không có quyền mở chức năng này/i)
    ).toBeInTheDocument();
    expect(within(nav).queryByText('Quản lý Người dùng & Tạo tài khoản GV')).not.toBeInTheDocument();

    const themeBtn = screen.getByRole('button', { name: 'Chuyển đổi giao diện Sáng / Tối' });
    expect(document.documentElement.classList.contains('dark')).toBe(true);
    await user.click(themeBtn);
    expect(document.documentElement.classList.contains('dark')).toBe(false);
    await user.click(themeBtn);
    expect(document.documentElement.classList.contains('dark')).toBe(true);
  });

  it('enforces URL Route Guard by redirecting STUDENT away from /admin/users back to /chat', async () => {
    renderAppWithRoleSession('STUDENT', '/admin/users');

    expect(
      await screen.findByText('Không gian hỏi đáp bám sát bài giảng (Grounded Workspace)')
    ).toBeInTheDocument();

    expect(window.location.pathname).toBe('/chat');
    expect(
      await screen.findByText(/Tài khoản của bạn thuộc vai trò Sinh viên, không có quyền mở chức năng này/i)
    ).toBeInTheDocument();
  });

  it('allows ADMIN to navigate into admin_users via role menu while keeping Chọn môn học and RAG Chat in Menu chính', async () => {
    const user = userEvent.setup();
    renderAppWithRoleSession('ADMIN');

    expect(
      await screen.findByText('Không gian hỏi đáp bám sát bài giảng (Grounded Workspace)')
    ).toBeInTheDocument();

    const appSidebar = document.querySelector('aside.app-sidebar') as HTMLElement;
    const roleGroup = within(appSidebar).getByRole('group', { name: 'Chức năng theo vai trò' });
    const adminGroup = within(roleGroup).getByRole('button', { name: /Admin/i });
    await user.click(adminGroup);
    await user.click(within(appSidebar).getByRole('button', { name: 'Quản lý Người dùng & Tạo tài khoản GV' }));

    expect(
      await screen.findByRole('heading', { name: 'Quản trị Người dùng & Phân quyền RBAC' })
    ).toBeInTheDocument();
    const header = document.querySelector('header.workspace-topbar') as HTMLElement;
    expect(within(header).getByText('SYSTEM')).toBeInTheDocument();
    const nav = within(appSidebar).getByRole('navigation', { name: 'Menu chính' });
    expect(within(nav).getByRole('combobox', { name: 'Chọn môn học' })).toBeInTheDocument();
    expect(within(nav).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();
  });

  it('logs out to LandingView and logs back in as LECTURER cleanly via AuthModal', async () => {
    const user = userEvent.setup();
    renderAppWithRoleSession('STUDENT');

    await screen.findByText('Không gian hỏi đáp bám sát bài giảng (Grounded Workspace)');
    await user.click(screen.getByTitle('Đăng xuất'));

    const loginTriggers = await screen.findAllByRole('button', { name: 'Bắt đầu ngay' });
    expect(loginTriggers.length).toBeGreaterThan(0);

    const lecturerUser = buildUser('LECTURER');
    vi.spyOn(authApi, 'login').mockResolvedValueOnce({
      access_token: 'lec-token',
      refresh_token: 'lec-refresh',
      token_type: 'bearer',
      user: lecturerUser,
    });
    vi.spyOn(authApi, 'getMe').mockResolvedValue(lecturerUser);

    await user.click(loginTriggers[0]);
    const dialog = screen.getByRole('dialog');
    expect(within(dialog).queryByRole('combobox')).not.toBeInTheDocument();

    await user.type(within(dialog).getByPlaceholderText('ten@duytan.edu.vn'), lecturerUser.email);
    await user.type(within(dialog).getByPlaceholderText('••••••••••••'), 'Password@123');
    await user.click(within(dialog).getByRole('button', { name: 'Đăng Nhập Vào Không Gian Học' }));

    await waitFor(() => {
      const header = document.querySelector('header.workspace-topbar') as HTMLElement;
      expect(within(header).getByText('Giảng viên')).toBeInTheDocument();
    });

    const appSidebar = document.querySelector('aside.app-sidebar') as HTMLElement;
    const roleGroup = within(appSidebar).getByRole('group', { name: 'Chức năng theo vai trò' });
    await user.click(within(roleGroup).getByRole('button', { name: 'Giảng viên' }));
    await user.click(within(appSidebar).getByRole('button', { name: 'Giáo trình & Upload PDF' }));

    expect(
      await screen.findByRole('heading', { name: 'Quản Lý Giáo Trình & Lập Chỉ Mục PDF' })
    ).toBeInTheDocument();
  });

  it('updates Sidebar and Header immediately when user updates profile in ProfileModal without reload', async () => {
    const user = userEvent.setup();
    renderAppWithRoleSession('STUDENT');
    await screen.findByText('Không gian hỏi đáp bám sát bài giảng (Grounded Workspace)');

    const originalStudent = buildUser('STUDENT');
    const updatedStudent = buildUser('STUDENT', {
      full_name: 'Lê Thanh Tâm (K29)',
      phone: '0905123456',
      department: 'Kỹ thuật Phần mềm CMU',
    });

    vi.spyOn(userApi, 'getMe').mockResolvedValueOnce(originalStudent);
    vi.spyOn(userApi, 'updateMe').mockResolvedValueOnce(updatedStudent);

    const sidebar = document.querySelector('aside.app-sidebar') as HTMLElement;
    await user.click(within(sidebar).getByRole('button', { name: 'Tài khoản' }));

    const dialog = await screen.findByRole('dialog');
    const nameInput = within(dialog).getByLabelText('Họ và tên *');
    await user.clear(nameInput);
    await user.type(nameInput, 'Lê Thanh Tâm (K29)');
    await user.click(within(dialog).getByRole('button', { name: 'Lưu thay đổi' }));

    await waitFor(() => {
      expect(within(sidebar).getByText('Lê Thanh Tâm (K29)')).toBeInTheDocument();
      const header = document.querySelector('header.workspace-topbar') as HTMLElement;
      expect(within(header).getByText('Lê Thanh Tâm (K29)')).toBeInTheDocument();
    });

    const stored = JSON.parse(localStorage.getItem('smartstudy_user') || '{}');
    expect(stored.full_name).toBe('Lê Thanh Tâm (K29)');
  });

  it('shows empty state for unenrolled STUDENT and switches directly to newly enrolled course with docs reload', async () => {
    const user = userEvent.setup();
    window.history.replaceState(null, '', '/chat');
    const stuUser = buildUser('STUDENT');
    localStorage.setItem('smartstudy_access_token', 'token-STUDENT');
    localStorage.setItem('smartstudy_refresh_token', 'refresh-STUDENT');
    localStorage.setItem('smartstudy_user', JSON.stringify(stuUser));

    const enrolledCourse = {
      id: 3,
      course_code: 'CMU-SE 433',
      title: 'Software Process Quality Management',
      total_documents: 1,
      enrollment_code: 'KQI5LJ',
    };

    vi.spyOn(authApi, 'getMe').mockResolvedValue(stuUser);
    vi.spyOn(courseApi, 'getCourses')
      .mockResolvedValueOnce([])
      .mockResolvedValueOnce([enrolledCourse]);
    vi.spyOn(courseApi, 'enroll').mockResolvedValueOnce(enrolledCourse);
    vi.spyOn(chatApi, 'getSessions').mockResolvedValue([]);
    const getDocsSpy = vi.spyOn(documentApi, 'getDocuments').mockResolvedValue([
      {
        id: 50,
        course_id: 3,
        file_name: 'Lecture_01.pdf',
        total_pages: 20,
        total_chunks: 24,
        status: 'INDEXED',
        lifecycle_status: 'indexed',
      },
    ]);

    render(
      <ThemeProvider>
        <AuthProvider>
          <UnifiedRAGApp />
        </AuthProvider>
      </ThemeProvider>
    );

    expect(await screen.findByText('Bạn chưa ghi danh môn học nào')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Ghi danh môn học ngay' }));
    const dialog = await screen.findByRole('dialog');
    await user.type(within(dialog).getByLabelText('Mã Ghi Danh 6 Ký Tự *'), '  kqi5lj  ');
    await user.click(within(dialog).getByRole('button', { name: 'Xác Nhận Tham Gia Môn Học' }));

    await waitFor(() => {
      const header = document.querySelector('header.workspace-topbar') as HTMLElement;
      expect(within(header).getByText('CMU-SE 433')).toBeInTheDocument();
      expect(getDocsSpy).toHaveBeenCalledWith(3);
    });
  });
});
