import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AuthModal } from './AuthModal';
import { RegisterModal } from './RegisterModal';
import { authApi, courseApi } from '../services/api';

describe('AuthModal streamlined login without role switcher', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('renders clean email/password login form with NO role-switcher widget', () => {
    render(
      <AuthModal
        isOpen={true}
        onClose={vi.fn()}
        onLogin={vi.fn()}
        onOpenRegister={vi.fn()}
      />
    );

    expect(screen.getByText('Đăng Nhập SmartStudy AI')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('ten@duytan.edu.vn')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('••••••••••••')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Đăng Nhập Vào Không Gian Học' })).toBeInTheDocument();

    // Verify no role-switcher controls (select, radio buttons, or quick demo role buttons) exist
    expect(screen.queryByRole('combobox')).not.toBeInTheDocument();
    expect(screen.queryAllByRole('radio')).toHaveLength(0);
    expect(screen.queryByText(/chọn vai trò|đổi vai trò|tài khoản mẫu/i)).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /giảng viên|quản trị viên/i })).not.toBeInTheDocument();
  });

  it('authenticates via authApi.login, persists tokens, and passes server role to onLogin', async () => {
    const user = userEvent.setup();
    const onLogin = vi.fn();
    const onClose = vi.fn();

    const loginSpy = vi.spyOn(authApi, 'login').mockResolvedValueOnce({
      access_token: 'access-tok',
      refresh_token: 'refresh-tok',
      token_type: 'bearer',
      user: {
        id: 'lec-1',
        email: 'lecturer1@duytan.edu.vn',
        full_name: 'TS. Hong Soon Goo',
        role_id: 2,
        is_active: true,
        created_at: '2026-09-01',
        role: { id: 2, name: 'LECTURER' },
      },
    });
    const enrollSpy = vi.spyOn(courseApi, 'enroll').mockResolvedValueOnce({});

    render(
      <AuthModal
        isOpen={true}
        onClose={onClose}
        onLogin={onLogin}
        onOpenRegister={vi.fn()}
      />
    );

    await user.type(screen.getByPlaceholderText('ten@duytan.edu.vn'), 'lecturer1@duytan.edu.vn');
    await user.type(screen.getByPlaceholderText('••••••••••••'), 'Password@123');
    await user.click(screen.getByRole('button', { name: 'Đăng Nhập Vào Không Gian Học' }));

    await waitFor(() => {
      expect(loginSpy).toHaveBeenCalledWith({
        email: 'lecturer1@duytan.edu.vn',
        password: 'Password@123',
      });
    });

    expect(enrollSpy).not.toHaveBeenCalled();
    expect(localStorage.getItem('smartstudy_access_token')).toBe('access-tok');
    expect(localStorage.getItem('smartstudy_refresh_token')).toBe('refresh-tok');
    expect(onLogin).toHaveBeenCalledWith('lecturer1@duytan.edu.vn', 'LECTURER', 'TS. Hong Soon Goo');
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('displays backend error message when authentication fails', async () => {
    const user = userEvent.setup();
    vi.spyOn(authApi, 'login').mockRejectedValueOnce({
      response: { data: { detail: 'Tài khoản đã bị vô hiệu hóa.' } },
    });

    render(
      <AuthModal
        isOpen={true}
        onClose={vi.fn()}
        onLogin={vi.fn()}
        onOpenRegister={vi.fn()}
      />
    );

    await user.type(screen.getByPlaceholderText('ten@duytan.edu.vn'), 'blocked@duytan.edu.vn');
    await user.type(screen.getByPlaceholderText('••••••••••••'), 'wrongpass');
    await user.click(screen.getByRole('button', { name: 'Đăng Nhập Vào Không Gian Học' }));

    expect(await screen.findByText('Tài khoản đã bị vô hiệu hóa.')).toBeInTheDocument();
  });

  it('toggles password visibility between hidden and plain text in AuthModal and RegisterModal', async () => {
    const user = userEvent.setup();

    const { unmount } = render(
      <AuthModal
        isOpen={true}
        onClose={vi.fn()}
        onLogin={vi.fn()}
        onOpenRegister={vi.fn()}
      />
    );

    const loginPwdInput = screen.getByLabelText('Mật Khẩu') as HTMLInputElement;
    expect(loginPwdInput.type).toBe('password');

    const toggleLoginBtn = screen.getByRole('button', { name: 'Hiện mật khẩu' });
    expect(toggleLoginBtn).toHaveAttribute('aria-pressed', 'false');
    await user.click(toggleLoginBtn);
    expect(loginPwdInput.type).toBe('text');

    const hideLoginBtn = screen.getByRole('button', { name: 'Ẩn mật khẩu' });
    expect(hideLoginBtn).toHaveAttribute('aria-pressed', 'true');
    await user.click(hideLoginBtn);
    expect(loginPwdInput.type).toBe('password');

    unmount();

    render(
      <RegisterModal
        isOpen={true}
        onClose={vi.fn()}
        onRegisterSuccess={vi.fn()}
        onOpenLogin={vi.fn()}
      />
    );

    const regPwd = screen.getByLabelText('Mật Khẩu *') as HTMLInputElement;
    const regConfirm = screen.getByLabelText('Xác Nhận Mật Khẩu *') as HTMLInputElement;
    expect(regPwd.type).toBe('password');
    expect(regConfirm.type).toBe('password');

    await user.click(screen.getByRole('button', { name: 'Hiện mật khẩu' }));
    expect(regPwd.type).toBe('text');
    expect(regConfirm.type).toBe('password');

    await user.click(screen.getByRole('button', { name: 'Hiện xác nhận mật khẩu' }));
    expect(regConfirm.type).toBe('text');

    await user.click(screen.getByRole('button', { name: 'Ẩn mật khẩu' }));
    await user.click(screen.getByRole('button', { name: 'Ẩn xác nhận mật khẩu' }));
    expect(regPwd.type).toBe('password');
    expect(regConfirm.type).toBe('password');
  });
});
