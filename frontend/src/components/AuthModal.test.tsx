import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AuthModal } from './AuthModal';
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
});
