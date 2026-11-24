import React, { useState } from 'react';
import { X, LogIn, AlertCircle } from 'lucide-react';
import { authApi, courseApi } from '../services/api';

interface AuthModalProps {
  isOpen: boolean;
  onClose: () => void;
  onLogin: (email: string, role: 'STUDENT' | 'LECTURER' | 'ADMIN', name: string) => void;
  onOpenRegister: () => void;
}

export const AuthModal: React.FC<AuthModalProps> = ({
  isOpen,
  onClose,
  onLogin,
  onOpenRegister,
}) => {
  const [roleTab, setRoleTab] = useState<'student' | 'lecturer' | 'admin'>('student');
  const [email, setEmail] = useState('student1@duytan.edu.vn');
  const [password, setPassword] = useState('Password@123');
  const [showEnrollInput, setShowEnrollInput] = useState(false);
  const [enrollCode, setEnrollCode] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleSelectTab = (tab: 'student' | 'lecturer' | 'admin') => {
    setRoleTab(tab);
    setErrorMsg(null);
    if (tab === 'student') {
      setEmail('student1@duytan.edu.vn');
      setPassword('Password@123');
    } else if (tab === 'lecturer') {
      setEmail('lecturer1@duytan.edu.vn');
      setPassword('Password@123');
    } else {
      setEmail('admin@smartstudy.edu.vn');
      setPassword('Admin@123456');
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setIsSubmitting(true);

    try {
      const tokenRes = await authApi.login({ email: email.trim(), password });
      localStorage.setItem('smartstudy_access_token', tokenRes.access_token);
      localStorage.setItem('smartstudy_refresh_token', tokenRes.refresh_token);
      localStorage.setItem('smartstudy_user', JSON.stringify(tokenRes.user));

      if (enrollCode.trim()) {
        try {
          await courseApi.enroll(enrollCode.trim().toUpperCase());
        } catch {
          // Ignore if already enrolled
        }
      }

      const actualRole = (tokenRes.user?.role?.name || 'STUDENT') as 'STUDENT' | 'LECTURER' | 'ADMIN';
      const actualName = tokenRes.user?.full_name || email.trim();
      onLogin(tokenRes.user.email, actualRole, actualName);
      onClose();
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(
        typeof detail === 'string'
          ? detail
          : detail?.message || 'Đăng nhập thất bại. Vui lòng kiểm tra email, mật khẩu hoặc kết nối Backend.'
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      className="modal-backdrop"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      role="dialog"
      aria-modal="true"
    >
      <div className="modal-card">
        <button
          type="button"
          onClick={onClose}
          className="btn-academic btn-subtle"
          style={{ position: 'absolute', right: '16px', top: '16px', width: '32px', height: '32px', padding: 0 }}
          title="Đóng"
        >
          <X size={16} />
        </button>

        <div style={{ marginBottom: '20px' }}>
          <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}>
            Đăng Nhập SmartStudy AI
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
            Chọn vai trò thử nghiệm nhanh hoặc nhập tài khoản trường Đại học Duy Tân
          </p>
        </div>

        {errorMsg && (
          <div style={{
            padding: '10px 14px',
            borderRadius: '8px',
            backgroundColor: 'var(--danger-bg)',
            border: '1px solid var(--danger-border)',
            color: 'var(--danger-text)',
            fontSize: '13px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            marginBottom: '14px'
          }}>
            <AlertCircle size={16} style={{ flexShrink: 0 }} />
            <span>{errorMsg}</span>
          </div>
        )}

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: '8px',
          marginBottom: '20px'
        }}>
          <button
            type="button"
            onClick={() => handleSelectTab('student')}
            style={{
              padding: '10px 8px',
              borderRadius: '8px',
              border: `1.5px solid ${roleTab === 'student' ? 'var(--primary)' : 'var(--border-color)'}`,
              backgroundColor: roleTab === 'student' ? 'var(--primary-subtle)' : 'var(--bg-main)',
              color: roleTab === 'student' ? 'var(--primary)' : 'var(--text-main)',
              cursor: 'pointer',
              textAlign: 'center'
            }}
          >
            <strong style={{ fontSize: '12.5px', display: 'block' }}>Sinh viên</strong>
            <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Lê Thanh Tâm</span>
          </button>

          <button
            type="button"
            onClick={() => handleSelectTab('lecturer')}
            style={{
              padding: '10px 8px',
              borderRadius: '8px',
              border: `1.5px solid ${roleTab === 'lecturer' ? 'var(--primary)' : 'var(--border-color)'}`,
              backgroundColor: roleTab === 'lecturer' ? 'var(--primary-subtle)' : 'var(--bg-main)',
              color: roleTab === 'lecturer' ? 'var(--primary)' : 'var(--text-main)',
              cursor: 'pointer',
              textAlign: 'center'
            }}
          >
            <strong style={{ fontSize: '12.5px', display: 'block' }}>Giảng viên</strong>
            <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>TS. Hong Soon Goo</span>
          </button>

          <button
            type="button"
            onClick={() => handleSelectTab('admin')}
            style={{
              padding: '10px 8px',
              borderRadius: '8px',
              border: `1.5px solid ${roleTab === 'admin' ? 'var(--primary)' : 'var(--border-color)'}`,
              backgroundColor: roleTab === 'admin' ? 'var(--primary-subtle)' : 'var(--bg-main)',
              color: roleTab === 'admin' ? 'var(--primary)' : 'var(--text-main)',
              cursor: 'pointer',
              textAlign: 'center'
            }}
          >
            <strong style={{ fontSize: '12.5px', display: 'block' }}>Quản trị</strong>
            <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>Quản trị hệ thống</span>
          </button>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div>
            <label className="form-label">Email Trường (@duytan.edu.vn)</label>
            <input
              type="email"
              className="form-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="ten@duytan.edu.vn"
              required
            />
          </div>

          <div>
            <label className="form-label">Mật Khẩu</label>
            <input
              type="password"
              className="form-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              required
            />
          </div>

          <div>
            <button
              type="button"
              onClick={() => setShowEnrollInput(!showEnrollInput)}
              style={{
                background: 'none',
                border: 'none',
                color: 'var(--primary)',
                fontSize: '12.5px',
                cursor: 'pointer',
                padding: 0,
                textAlign: 'left'
              }}
            >
              {showEnrollInput ? '– Ẩn ô nhập mã ghi danh môn học' : '+ Bạn có Mã ghi danh môn học? (Ví dụ: SS450A)'}
            </button>
            {showEnrollInput && (
              <div style={{ marginTop: '8px' }}>
                <input
                  type="text"
                  className="form-input font-mono"
                  placeholder="NHẬP MÃ: SS450A"
                  value={enrollCode}
                  onChange={(e) => setEnrollCode(e.target.value.toUpperCase())}
                  maxLength={10}
                />
              </div>
            )}
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '10px', marginTop: '6px' }}
          >
            <LogIn size={15} />
            <span>{isSubmitting ? 'Đang xác thực thông tin...' : 'Đăng Nhập Vào Không Gian Học'}</span>
          </button>

          <div style={{ textAlign: 'center', marginTop: '8px' }}>
            <button
              type="button"
              onClick={() => {
                onClose();
                onOpenRegister();
              }}
              style={{
                background: 'none',
                border: 'none',
                color: 'var(--text-muted)',
                fontSize: '12.5px',
                cursor: 'pointer'
              }}
            >
              Chưa có tài khoản? <strong style={{ color: 'var(--primary)' }}>Đăng ký sinh viên tại đây</strong>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
