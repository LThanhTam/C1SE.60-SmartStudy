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

describe('Sidebar role-scoped menu (course selector + RAG Chat inside Chức năng theo vai trò)', () => {
  it('places Chọn môn học and RAG Chat directly inside STUDENT submenu under Chức năng theo vai trò', async () => {
    const user = userEvent.setup();
    const { onSelectModule, onSelectCourse, onOpenEnrollModal, onRoleAccessDenied, onOpenChangePassword } =
      renderSidebar('STUDENT', 'chat');

    const nav = screen.getByRole('navigation', { name: 'Menu chính' });
    expect(within(nav).queryByText('Menu chính')).not.toBeInTheDocument();
    expect(within(nav).getByText('Chức năng theo vai trò')).toBeInTheDocument();

    const roleGroupContainer = within(nav).getByRole('group', { name: 'Chức năng theo vai trò' });
    expect(roleGroupContainer).toHaveClass('grid', 'grid-cols-3');

    const studentBtn = within(roleGroupContainer).getByRole('button', { name: 'Sinh viên' });
    const lecturerBtn = within(roleGroupContainer).getByRole('button', { name: /Giảng viên/i });
    const adminBtn = within(roleGroupContainer).getByRole('button', { name: /Admin/i });

    expect(studentBtn).toHaveAttribute('data-locked', 'false');
    expect(lecturerBtn).toHaveAttribute('data-locked', 'true');
    expect(adminBtn).toHaveAttribute('data-locked', 'true');

    // Chọn môn học & RAG Chat are inside [data-role-submenu="STUDENT"]
    const studentSubmenu = nav.querySelector('[data-role-submenu="STUDENT"]') as HTMLElement;
    expect(studentSubmenu).not.toBeNull();
    expect(within(studentSubmenu).getByText('Chọn môn học')).toBeInTheDocument();
    const courseSelect = within(studentSubmenu).getByRole('combobox', { name: 'Chọn môn học' });
    await user.selectOptions(courseSelect, '2');
    expect(onSelectCourse).toHaveBeenCalledWith(COURSES[1]);
    expect(within(studentSubmenu).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();

    // No mock role switcher exists
    expect(screen.queryByText(/Chuyển vai trò/i)).not.toBeInTheDocument();

    // Clicking locked roles NEVER opens their submenus and notifies denial
    await user.click(lecturerBtn);
    expect(onRoleAccessDenied).toHaveBeenCalledWith('LECTURER');
    expect(screen.queryByText('Giáo trình & Upload PDF')).not.toBeInTheDocument();

    await user.click(adminBtn);
    expect(onRoleAccessDenied).toHaveBeenCalledWith('ADMIN');
    expect(screen.queryByText('Cấu hình RAG Engine')).not.toBeInTheDocument();

    // Student submenu stays expanded and accessible
    await user.click(studentBtn);
    expect(within(studentSubmenu).getByRole('button', { name: 'Ghi danh môn học' })).toBeInTheDocument();
    expect(within(studentSubmenu).getByRole('button', { name: 'Ôn tập Trắc nghiệm' })).toBeInTheDocument();
    expect(within(studentSubmenu).getByRole('button', { name: 'Lịch sử làm bài' })).toBeInTheDocument();

    await user.click(within(studentSubmenu).getByRole('button', { name: 'Ôn tập Trắc nghiệm' }));
    expect(onSelectModule).toHaveBeenCalledWith('quiz');

    await user.click(within(studentSubmenu).getByRole('button', { name: 'Ghi danh môn học' }));
    expect(onOpenEnrollModal).toHaveBeenCalledTimes(1);

    // Change password button in footer
    await user.click(screen.getByRole('button', { name: 'Đổi mật khẩu' }));
    expect(onOpenChangePassword).toHaveBeenCalledTimes(1);
  });

  it('places Chọn môn học and RAG Chat inside LECTURER submenu and unlocks ONLY Lecturer menu', async () => {
    const user = userEvent.setup();
    const { onSelectModule, onRoleAccessDenied } = renderSidebar('LECTURER', 'ingestion');

    const nav = screen.getByRole('navigation', { name: 'Menu chính' });
    const lecturerSubmenu = nav.querySelector('[data-role-submenu="LECTURER"]') as HTMLElement;
    expect(lecturerSubmenu).not.toBeNull();
    expect(within(lecturerSubmenu).getByRole('combobox', { name: 'Chọn môn học' })).toBeInTheDocument();
    expect(within(lecturerSubmenu).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();
    expect(within(lecturerSubmenu).getByRole('button', { name: 'Quản lý Môn học & Sinh viên' })).toBeInTheDocument();
    expect(within(lecturerSubmenu).getByRole('button', { name: 'Giáo trình & Upload PDF' })).toBeInTheDocument();
    expect(within(lecturerSubmenu).getByRole('button', { name: 'Quản lý Bài kiểm tra' })).toBeInTheDocument();
    expect(within(lecturerSubmenu).getByRole('button', { name: 'Báo cáo môn học' })).toBeInTheDocument();

    expect(within(lecturerSubmenu).getByRole('button', { name: '+ Thêm môn' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: '+ Ghi danh' })).not.toBeInTheDocument();

    // Locked Student & Admin tabs stay locked
    const roleGroupContainer = within(nav).getByRole('group', { name: 'Chức năng theo vai trò' });
    await user.click(within(roleGroupContainer).getByRole('button', { name: /Sinh viên/i }));
    expect(onRoleAccessDenied).toHaveBeenCalledWith('STUDENT');
    expect(screen.queryByText('Ôn tập Trắc nghiệm')).not.toBeInTheDocument();

    await user.click(within(roleGroupContainer).getByRole('button', { name: /Admin/i }));
    expect(onRoleAccessDenied).toHaveBeenCalledWith('ADMIN');
    expect(screen.queryByText('Đo lường RAG Benchmark')).not.toBeInTheDocument();

    await user.click(within(lecturerSubmenu).getByRole('button', { name: 'Quản lý Môn học & Sinh viên' }));
    expect(onSelectModule).toHaveBeenCalledWith('students');
  });

  it('places Chọn môn học and RAG Chat inside ADMIN submenu even on admin_users', async () => {
    const user = userEvent.setup();
    const { onSelectModule, onSelectCourse } = renderSidebar('ADMIN', 'admin_users');

    const nav = screen.getByRole('navigation', { name: 'Menu chính' });
    const adminSubmenu = nav.querySelector('[data-role-submenu="ADMIN"]') as HTMLElement;
    expect(adminSubmenu).not.toBeNull();
    expect(within(adminSubmenu).getByText('Chọn môn học')).toBeInTheDocument();
    const select = within(adminSubmenu).getByRole('combobox', { name: 'Chọn môn học' });
    await user.selectOptions(select, '2');
    expect(onSelectCourse).toHaveBeenCalledWith(COURSES[1]);

    expect(within(adminSubmenu).getByRole('button', { name: 'Trợ lý AI (RAG Chat)' })).toBeInTheDocument();
    expect(within(adminSubmenu).getByRole('button', { name: 'Quản lý Người dùng & Tạo tài khoản GV' })).toBeInTheDocument();
    expect(within(adminSubmenu).getByRole('button', { name: 'Quản lý Môn học & Mã ghi danh' })).toBeInTheDocument();
    expect(within(adminSubmenu).getByRole('button', { name: 'Cấu hình RAG Engine' })).toBeInTheDocument();
    expect(within(adminSubmenu).getByRole('button', { name: 'Đo lường RAG Benchmark' })).toBeInTheDocument();

    await user.click(within(adminSubmenu).getByRole('button', { name: 'Đo lường RAG Benchmark' }));
    expect(onSelectModule).toHaveBeenCalledWith('benchmark');
  });

  it('updates the subtitle under SmartStudy AI logo when selectedCourse changes and falls back when null', () => {
    const { rerender } = renderSidebar('LECTURER', 'quiz', { selectedCourse: COURSES[0] });
    expect(screen.getByText('CMU-SE 450')).toBeInTheDocument();

    rerender(
      <Sidebar
        collapsed={false}
        onToggleCollapse={vi.fn()}
        activeModule="quiz"
        onSelectModule={vi.fn()}
        user={{ name: 'Test User', email: 'test@duytan.edu.vn', role: 'LECTURER' }}
        onLogout={vi.fn()}
        courses={COURSES}
        selectedCourse={COURSES[1]}
        onSelectCourse={vi.fn()}
        onOpenEnrollModal={vi.fn()}
        onOpenCreateCourseModal={vi.fn()}
        chatSessions={[]}
        activeSessionId=""
        onSelectSession={vi.fn()}
        onNewSession={vi.fn()}
        onDeleteSession={vi.fn()}
      />
    );
    expect(screen.getByText('CMU-CS 316')).toBeInTheDocument();
    expect(screen.queryByText('CMU-SE 450')).not.toBeInTheDocument();

    rerender(
      <Sidebar
        collapsed={false}
        onToggleCollapse={vi.fn()}
        activeModule="quiz"
        onSelectModule={vi.fn()}
        user={{ name: 'Test User', email: 'test@duytan.edu.vn', role: 'LECTURER' }}
        onLogout={vi.fn()}
        courses={[]}
        selectedCourse={null}
        onSelectCourse={vi.fn()}
        onOpenEnrollModal={vi.fn()}
        onOpenCreateCourseModal={vi.fn()}
        chatSessions={[]}
        activeSessionId=""
        onSelectSession={vi.fn()}
        onNewSession={vi.fn()}
        onDeleteSession={vi.fn()}
      />
    );
    expect(screen.getByText('Chưa chọn môn')).toBeInTheDocument();
  });
});
