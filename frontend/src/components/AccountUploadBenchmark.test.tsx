import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ProfileModal } from './ProfileModal';
import { AdminUsersView, type AdminUserItem } from './AdminUsersView';
import { DocumentsView } from './DocumentsView';
import { authApi, documentApi, userApi } from '../services/api';

describe('Account management & PDF upload state verification', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('ProfileModal password tab validates inputs, surfaces wrong password error, and succeeds on valid submit', async () => {
    const user = userEvent.setup();
    const onSuccess = vi.fn();

    vi.spyOn(userApi, 'getMe').mockResolvedValue({
      id: 'u-1',
      email: 'student1@duytan.edu.vn',
      full_name: 'Sinh Viên',
      role_id: 3,
      is_active: true,
      created_at: '2026-09-01T00:00:00Z',
      role: { id: 3, name: 'STUDENT' },
    });
    vi.spyOn(authApi, 'changePassword')
      .mockRejectedValueOnce({ response: { data: { detail: 'Mật khẩu hiện tại không chính xác.' } } })
      .mockResolvedValueOnce({ status: 'success', message: 'Đổi mật khẩu thành công.' });

    render(
      <ProfileModal
        isOpen={true}
        initialTab="password"
        user={{ id: 'u-1', full_name: 'Sinh Viên', email: 'student1@duytan.edu.vn', role: { name: 'STUDENT' } }}
        onClose={vi.fn()}
        onProfileUpdated={vi.fn()}
        onSuccess={onSuccess}
      />
    );

    await user.type(screen.getByLabelText('Mật khẩu hiện tại *'), 'WrongPass1');
    await user.type(screen.getByLabelText('Mật khẩu mới *'), 'NewPass@2026');
    await user.type(screen.getByLabelText('Xác nhận mật khẩu mới *'), 'NewPass@2026');
    await user.click(screen.getByRole('button', { name: 'Cập nhật mật khẩu' }));

    expect(await screen.findByText('Mật khẩu hiện tại không chính xác.')).toBeInTheDocument();

    const curInput = screen.getByLabelText('Mật khẩu hiện tại *');
    await user.clear(curInput);
    await user.type(curInput, 'OldPass@2026');
    await user.click(screen.getByRole('button', { name: 'Cập nhật mật khẩu' }));

    await waitFor(() => {
      expect(onSuccess).toHaveBeenCalledWith('Đổi mật khẩu thành công.');
    });
  });

  it('AdminUsersView opens Create Lecturer modal and submits new lecturer cleanly', async () => {
    const user = userEvent.setup();
    const initialUsers: AdminUserItem[] = [
      {
        id: 'adm-1',
        name: 'System Admin',
        email: 'admin@smartstudy.edu.vn',
        role: 'ADMIN',
        active: true,
        createdAt: '2026-09-01',
      },
    ];
    const onCreateUser = vi.fn().mockResolvedValue({
      id: 'lec-new',
      email: 'gv.moi@duytan.edu.vn',
      full_name: 'TS. Giảng Viên Mới',
      role_id: 2,
      is_active: true,
      created_at: '2026-12-05T00:00:00Z',
      role: { id: 2, name: 'LECTURER' },
      generated_password: null,
    });

    render(
      <AdminUsersView
        users={initialUsers}
        currentUserEmail="admin@smartstudy.edu.vn"
        onToggleStatus={vi.fn()}
        onChangeRole={vi.fn()}
        onCreateUser={onCreateUser}
        onResetPassword={vi.fn()}
      />
    );

    await user.click(screen.getByRole('button', { name: /\+ Tạo tài khoản Giảng viên/i }));
    const dialog = screen.getByRole('dialog');

    await user.type(within(dialog).getByLabelText('Họ và Tên *'), 'TS. Giảng Viên Mới');
    await user.type(within(dialog).getByLabelText('Email Trường *'), 'gv.moi@duytan.edu.vn');
    await user.type(within(dialog).getByLabelText(/Mật Khẩu Ban Đầu/i), 'Lecturer@2026');
    await user.click(within(dialog).getByRole('button', { name: 'Tạo Tài Khoản' }));

    await waitFor(() => {
      expect(onCreateUser).toHaveBeenCalledWith({
        full_name: 'TS. Giảng Viên Mới',
        email: 'gv.moi@duytan.edu.vn',
        password: 'Lecturer@2026',
        role: 'LECTURER',
        is_active: true,
      });
    });

    expect(await screen.findByText(/Đã tạo tài khoản/i)).toBeInTheDocument();
  });

  it('DocumentsView immediately clears uploading queue in finally and displays indexed badge on uploaded PDF', async () => {
    const user = userEvent.setup();
    const onDocumentsMutated = vi.fn();

    const uploadedDoc = {
      id: 99,
      course_id: 1,
      uploader_id: 'lec-1',
      title: 'Lecture 3',
      file_name: 'Lecture_3.pdf',
      file_size: 1024 * 500,
      mime_type: 'application/pdf',
      total_pages: 12,
      total_chunks: 24,
      status: 'INDEXED',
      lifecycle_status: 'indexed',
      created_at: '2026-12-05T10:00:00Z',
    };

    const getDocsSpy = vi
      .spyOn(documentApi, 'getDocuments')
      .mockResolvedValueOnce([])
      .mockResolvedValueOnce([uploadedDoc]);
    vi.spyOn(documentApi, 'uploadDocument').mockResolvedValueOnce(uploadedDoc);

    const { container } = render(
      <DocumentsView
        courseId={1}
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        isLecturerOrAdmin={true}
        onDocumentsMutated={onDocumentsMutated}
      />
    );

    await waitFor(() => expect(getDocsSpy).toHaveBeenCalledTimes(1));

    const fileInput = container.querySelector('input[type="file"]') as HTMLInputElement;
    const pdfFile = new File(['%PDF-1.4 content'], 'Lecture_3.pdf', { type: 'application/pdf' });
    await user.upload(fileInput, pdfFile);

    expect(await screen.findByText('Đã lập chỉ mục (12 trang • 24 chunks)')).toBeInTheDocument();
    expect(screen.queryByText('Đang tải lên...')).not.toBeInTheDocument();
    expect(onDocumentsMutated).toHaveBeenCalled();
  });
});
