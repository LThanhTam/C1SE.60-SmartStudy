import { describe, it, expect, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Sidebar } from './Sidebar';
import type { ActiveModuleType, Course, RoleType } from './Sidebar';

const COURSES: Course[] = [
  { id: 1, code: 'CMU-SE 450', title: 'Capstone Project 1', count: 3, collection: 'course_1' },
  { id: 2, code: 'CMU-CS 316', title: 'Software Architecture', count: 2, collection: 'course_2' },
];

const renderSidebar = (
  role: RoleType,
  activeModule: ActiveModuleType,
  overrides: Partial<React.ComponentProps<typeof Sidebar>> = {}
) => {
  const onSelectModule = vi.fn();
  const onSelectCourse = vi.fn();
  const onOpenEnrollModal = vi.fn();
  const onOpenChangePassword = vi.fn();
  const onRoleAccessDenied = vi.fn();

  const utils = render(
    <Sidebar
      collapsed={false}
      onToggleCollapse={vi.fn()}
      activeModule={activeModule}
      onSelectModule={onSelectModule}
      user={{ name: 'Test User', email: 'test@duytan.edu.vn', role }}
      onLogout={vi.fn()}
      onOpenChangePassword={onOpenChangePassword}
      onRoleAccessDenied={onRoleAccessDenied}
      courses={COURSES}
      selectedCourse={COURSES[0]}
      onSelectCourse={onSelectCourse}
      onOpenEnrollModal={onOpenEnrollModal}
      onOpenCreateCourseModal={vi.fn()}
      chatSessions={[]}
      activeSessionId=""
      onSelectSession={vi.fn()}
      onNewSession={vi.fn()}
      onDeleteSession={vi.fn()}
      {...overrides}
    />
  );

  return {
    ...utils,
    onSelectModule,
    onSelectCourse,
    onOpenEnrollModal,
    onOpenChangePassword,
    onRoleAccessDenied,
  };
};

describe('Sidebar strict 3-role horizontal segmented tabs and shared RAG Chatbot', () => {
  it('always shows shared RAG Chat and horizontal 3-role row for STUDENT, unlocking ONLY Student menu', async () => {
    const user = userEvent.setup();
    const { onSelectModule, onOpenEnrollModal, onRoleAccessDenied, onOpenChangePassword } =
      renderSidebar('STUDENT', 'chat');

    const nav = screen.getByRole('navigation');
    // Shared chatbot + 3 horizontal role tabs
    expect(within(nav).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();
    const roleGroupContainer = within(nav).getByRole('group', { name: 'Chức năng theo vai trò' });
    expect(roleGroupContainer).toHaveClass('grid', 'grid-cols-3');

    const studentBtn = within(roleGroupContainer).getByRole('button', { name: 'Sinh viên' });
    const lecturerBtn = within(roleGroupContainer).getByRole('button', { name: /Giảng viên/i });
    const adminBtn = within(roleGroupContainer).getByRole('button', { name: /Admin/i });

    expect(studentBtn).toHaveAttribute('data-locked', 'false');
    expect(lecturerBtn).toHaveAttribute('data-locked', 'true');
    expect(adminBtn).toHaveAttribute('data-locked', 'true');

    // No mock role switcher exists
    expect(screen.queryByText(/Chuyển vai trò/i)).not.toBeInTheDocument();

    // Clicking locked roles NEVER opens their submenus and notifies denial
    await user.click(lecturerBtn);
    expect(onRoleAccessDenied).toHaveBeenCalledWith('LECTURER');
    expect(screen.queryByText('Giáo trình & Upload PDF')).not.toBeInTheDocument();

    await user.click(adminBtn);
    expect(onRoleAccessDenied).toHaveBeenCalledWith('ADMIN');
    expect(screen.queryByText('Cấu hình RAG Engine')).not.toBeInTheDocument();

    // Clicking Student tab expands Student submenu
    await user.click(studentBtn);
    expect(screen.getByRole('button', { name: 'Ghi danh môn học' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Ôn tập Trắc nghiệm' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Lịch sử làm bài' })).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Ôn tập Trắc nghiệm' }));
    expect(onSelectModule).toHaveBeenCalledWith('quiz');

    await user.click(screen.getByRole('button', { name: 'Ghi danh môn học' }));
    expect(onOpenEnrollModal).toHaveBeenCalledTimes(1);

    // Change password button in footer
    await user.click(screen.getByRole('button', { name: 'Đổi mật khẩu' }));
    expect(onOpenChangePassword).toHaveBeenCalledTimes(1);
  });

  it('keeps shared RAG Chat visible for LECTURER and unlocks ONLY Lecturer menu', async () => {
    const user = userEvent.setup();
    const { onSelectModule, onRoleAccessDenied } = renderSidebar('LECTURER', 'ingestion');

    const nav = screen.getByRole('navigation');
    expect(within(nav).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Quản lý Môn học & Sinh viên' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Giáo trình & Upload PDF' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Quản lý Bài kiểm tra' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Báo cáo môn học' })).toBeInTheDocument();

    expect(screen.getByRole('button', { name: '+ Thêm môn' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: '+ Ghi danh' })).not.toBeInTheDocument();

    // Locked Student & Admin tabs stay locked
    const roleGroupContainer = within(nav).getByRole('group', { name: 'Chức năng theo vai trò' });
    await user.click(within(roleGroupContainer).getByRole('button', { name: /Sinh viên/i }));
    expect(onRoleAccessDenied).toHaveBeenCalledWith('STUDENT');
    expect(screen.queryByText('Ôn tập Trắc nghiệm')).not.toBeInTheDocument();

    await user.click(within(roleGroupContainer).getByRole('button', { name: /Admin/i }));
    expect(onRoleAccessDenied).toHaveBeenCalledWith('ADMIN');
    expect(screen.queryByText('Đo lường RAG Benchmark')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Quản lý Môn học & Sinh viên' }));
    expect(onSelectModule).toHaveBeenCalledWith('students');
  });

  it('keeps shared RAG Chat visible for ADMIN, unlocks ONLY Admin menu, and hides course selector on admin_users/rag_config', async () => {
    const user = userEvent.setup();
    const { onSelectModule } = renderSidebar('ADMIN', 'admin_users');

    const nav = screen.getByRole('navigation');
    expect(within(nav).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Quản lý Người dùng & Tạo tài khoản GV' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Quản lý Môn học & Mã ghi danh' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Cấu hình RAG Engine' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Đo lường RAG Benchmark' })).toBeInTheDocument();

    // Course selector hidden on system-wide admin_users
    expect(screen.queryByText('Phân vùng môn học')).not.toBeInTheDocument();
    expect(screen.queryByRole('combobox')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Đo lường RAG Benchmark' }));
    expect(onSelectModule).toHaveBeenCalledWith('benchmark');
  });

  it('shows course selector for ADMIN on benchmark/chat modules', async () => {
    const user = userEvent.setup();
    const { onSelectCourse } = renderSidebar('ADMIN', 'benchmark');

    expect(screen.getByText('Phân vùng môn học')).toBeInTheDocument();
    const select = screen.getByRole('combobox');
    await user.selectOptions(select, '2');
    expect(onSelectCourse).toHaveBeenCalledWith(COURSES[1]);
  });
});
