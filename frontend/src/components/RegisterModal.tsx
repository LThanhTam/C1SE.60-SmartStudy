import React, { useState, useEffect } from 'react';
import { X, UserPlus, AlertCircle } from 'lucide-react';
import type { StudentItem } from './StudentsView';
import { authApi } from '../services/api';
import { PasswordInput } from './PasswordInput';

interface RegisterModalProps {
  isOpen: boolean;
  onClose: () => void;
  onRegisterSuccess: (newStudent: StudentItem) => void;
  onOpenLogin: () => void;
  initialEnrollCode?: string;
}

export const RegisterModal: React.FC<RegisterModalProps> = ({
  isOpen,
  onClose,
  onRegisterSuccess,
  onOpenLogin,
  initialEnrollCode,
}) => {
  const [fullName, setFullName] = useState('');
  const [mssv, setMssv] = useState('');
  const [email, setEmail] = useState('');
  const [studentClass, setStudentClass] = useState('K28-CMU Kỹ thuật phần mềm');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [enrollCode, setEnrollCode] = useState(initialEnrollCode ? initialEnrollCode.trim().toUpperCase() : 'SS450A');
  const [error, setError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (isOpen && initialEnrollCode && initialEnrollCode.trim()) {
      setEnrollCode(initialEnrollCode.trim().toUpperCase());
    }
  }, [isOpen, initialEnrollCode]);

  if (!isOpen) return null;

  const checkMssvValidity = (val: string) => {
    const clean = val.trim();
    if (!clean) return { valid: false, message: '' };
    if (!/^\d+$/.test(clean)) {
      return { valid: false, message: 'Mã số sinh viên chỉ được chứa các chữ số (0-9).' };
    }
    if (clean.length < 10 || clean.length > 11) {
      return { valid: false, message: `Mã số sinh viên trường Đại học Duy Tân phải gồm 10 hoặc 11 chữ số (Hiện tại: ${clean.length} số).` };
    }
    const validCohorts = ['27', '28', '29', '30', '31', '32'];
    const prefix = clean.substring(0, 2);
    if (!validCohorts.includes(prefix)) {
      return { valid: false, message: `Mã số sinh viên không thuộc khóa K27-K32 của Đại học Duy Tân (Đầu số hợp lệ: ${validCohorts.join(', ')}).` };
    }
    return { valid: true, message: `✓ Mã số sinh viên hợp lệ (Sinh viên Đại học Duy Tân - Khóa K${prefix})` };
  };

  const mssvStatus = checkMssvValidity(mssv);

  const handleMssvChange = (val: string) => {
    setMssv(val);
    const clean = val.trim();
    if (clean.length >= 10 && /^\d+$/.test(clean)) {
      if (!email || email.endsWith('@duytan.edu.vn')) {
        setEmail(`${clean}@duytan.edu.vn`);
      }
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (!mssvStatus.valid) {
      setError('Vui lòng nhập đúng Mã số sinh viên hợp lệ của Đại học Duy Tân trước khi đăng ký.');
      return;
    }

    if (password.length < 8) {
      setError('Mật khẩu phải có tối thiểu 8 ký tự.');
      return;
    }

    if (password !== confirmPassword) {
      setError('Mật khẩu xác nhận không trùng khớp.');
      return;
    }

    setIsSubmitting(true);
    try {
      const createdUser = await authApi.registerStudent({
        email: email.trim(),
        full_name: fullName.trim(),
        mssv: mssv.trim(),
        student_class: studentClass.trim(),
        password,
        enrollment_code: enrollCode.trim() || undefined,
      });

      const loginRes = await authApi.login({ email: email.trim(), password });
      localStorage.setItem('smartstudy_access_token', loginRes.access_token);
      localStorage.setItem('smartstudy_refresh_token', loginRes.refresh_token);
      localStorage.setItem('smartstudy_user', JSON.stringify(loginRes.user));
      window.dispatchEvent(new Event('auth-updated'));

      const newStudent: StudentItem = {
        id: String(createdUser.id),
        mssv: mssv.trim(),
        name: createdUser.full_name,
        email: createdUser.email,
        role: studentClass.trim() || 'Sinh viên CMU',
        date: new Date().toLocaleDateString('vi-VN'),
        status: 'Đang học'
      };
      onRegisterSuccess(newStudent);
      onClose();
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setError(
        typeof detail === 'string'
          ? detail
          : detail?.message || 'Không thể đăng ký tài khoản. Vui lòng kiểm tra lại thông tin hoặc kết nối máy chủ.'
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

        <div style={{ marginBottom: '18px' }}>
          <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}>
            Đăng Ký Tài Khoản Sinh Viên
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
            Hệ thống xác thực sinh viên Đại học Duy Tân (Khóa K27 - K32)
          </p>
        </div>

        {error && (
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
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div>
            <label className="form-label">Mã Số Sinh Viên (MSSV) *</label>
            <input
              type="text"
              className="form-input font-mono"
              placeholder="Ví dụ: 28211101234"
              value={mssv}
              onChange={(e) => handleMssvChange(e.target.value)}
              required
              maxLength={11}
            />
            {mssv && (
              <span style={{
                display: 'block',
                fontSize: '11.5px',
                marginTop: '4px',
                color: mssvStatus.valid ? 'var(--success-text)' : 'var(--danger-text)'
              }}>
                {mssvStatus.message}
              </span>
            )}
          </div>

          <div>
            <label className="form-label">Họ và Tên Sinh Viên *</label>
            <input
              type="text"
              className="form-input"
              placeholder="Ví dụ: Lê Thanh Tâm"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              required
            />
          </div>

          <div>
            <label className="form-label">Email Trường (@duytan.edu.vn) *</label>
            <input
              type="email"
              className="form-input"
              placeholder="mssv@duytan.edu.vn"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div>
            <label className="form-label">Lớp Sinh Hoạt / Chuyên Ngành</label>
            <input
              type="text"
              className="form-input"
              placeholder="Ví dụ: K28-CMU Kỹ thuật phần mềm"
              value={studentClass}
              onChange={(e) => setStudentClass(e.target.value)}
            />
          </div>

          <div className="modal-two-col">
            <div>
              <label className="form-label" htmlFor="reg-password">Mật Khẩu *</label>
              <PasswordInput
                id="reg-password"
                placeholder="Tối thiểu 8 ký tự"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                showLabel="Hiện mật khẩu"
                hideLabel="Ẩn mật khẩu"
                autoComplete="new-password"
                required
              />
            </div>
            <div>
              <label className="form-label" htmlFor="reg-confirm-password">Xác Nhận Mật Khẩu *</label>
              <PasswordInput
                id="reg-confirm-password"
                placeholder="Nhập lại mật khẩu"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                showLabel="Hiện xác nhận mật khẩu"
                hideLabel="Ẩn xác nhận mật khẩu"
                autoComplete="new-password"
                required
              />
            </div>
          </div>

          <div>
            <label className="form-label">Mã Ghi Danh Môn Học</label>
            <input
              type="text"
              className="form-input font-mono"
              placeholder="SS450A"
              value={enrollCode}
              onChange={(e) => setEnrollCode(e.target.value.toUpperCase())}
            />
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '10px', marginTop: '6px' }}
          >
            <UserPlus size={15} />
            <span>{isSubmitting ? 'Đang tạo tài khoản...' : 'Xác Nhận Đăng Ký Sinh Viên'}</span>
          </button>

          <div style={{ textAlign: 'center', marginTop: '6px' }}>
            <button
              type="button"
              onClick={() => {
                onClose();
                onOpenLogin();
              }}
              style={{
                background: 'none',
                border: 'none',
                color: 'var(--text-muted)',
                fontSize: '12.5px',
                cursor: 'pointer'
              }}
            >
              Đã có tài khoản? <strong style={{ color: 'var(--primary)' }}>Đăng nhập tại đây</strong>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
