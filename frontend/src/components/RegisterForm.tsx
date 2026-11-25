import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import type { RoleName } from '../types/auth';
import { User, Mail, Lock, UserPlus, AlertCircle } from 'lucide-react';

interface RegisterFormProps {
  onSwitchToLogin: () => void;
}

export const RegisterForm: React.FC<RegisterFormProps> = ({ onSwitchToLogin }) => {
  const { register } = useAuth();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [roleName, setRoleName] = useState<RoleName>('STUDENT');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);

    if (password.length < 8) {
      setErrorMsg('Mật khẩu phải có độ dài tối thiểu 8 ký tự');
      return;
    }

    setIsSubmitting(true);
    try {
      await register({
        full_name: fullName,
        email,
        password,
        role_name: roleName,
      });
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Đăng ký thất bại. Vui lòng thử lại.';
      setErrorMsg(msg);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="auth-card">
      <div className="auth-header">
        <h2>Tạo tài khoản mới</h2>
        <p>Tham gia SmartStudy để trải nghiệm trợ lý học tập AI</p>
      </div>

      {errorMsg && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{errorMsg}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="auth-form">
        <div className="form-group">
          <label>Họ và tên</label>
          <div className="input-wrapper">
            <User size={18} className="input-icon" />
            <input
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Nguyễn Văn A"
              required
            />
          </div>
        </div>

        <div className="form-group">
          <label>Email trường / cá nhân</label>
          <div className="input-wrapper">
            <Mail size={18} className="input-icon" />
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="student@duytan.edu.vn"
              required
            />
          </div>
        </div>

        <div className="form-group">
          <label>Mật khẩu (tối thiểu 8 ký tự)</label>
          <div className="input-wrapper">
            <Lock size={18} className="input-icon" />
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              minLength={8}
            />
          </div>
        </div>

        <div className="form-group">
          <label>Vai trò đăng ký</label>
          <div className="role-selector">
            <label className={`role-option ${roleName === 'STUDENT' ? 'selected' : ''}`}>
              <input
                type="radio"
                name="role"
                value="STUDENT"
                checked={roleName === 'STUDENT'}
                onChange={() => setRoleName('STUDENT')}
              />
              <span className="role-title">Sinh viên (Student)</span>
              <span className="role-desc">Hỏi đáp AI, xem tài liệu, làm bài quiz</span>
            </label>

            <label className={`role-option ${roleName === 'LECTURER' ? 'selected' : ''}`}>
              <input
                type="radio"
                name="role"
                value="LECTURER"
                checked={roleName === 'LECTURER'}
                onChange={() => setRoleName('LECTURER')}
              />
              <span className="role-title">Giảng viên (Lecturer)</span>
              <span className="role-desc">Tạo môn học, upload PDF, sinh đề quiz</span>
            </label>
          </div>
        </div>

        <button type="submit" className="btn btn-primary btn-full" disabled={isSubmitting}>
          <UserPlus size={18} />
          <span>{isSubmitting ? 'Đang khởi tạo tài khoản...' : 'Đăng ký ngay'}</span>
        </button>
      </form>

      <div className="auth-footer">
        <span>Đã có tài khoản? </span>
        <button type="button" className="link-btn" onClick={onSwitchToLogin}>
          Đăng nhập tại đây
        </button>
      </div>
    </div>
  );
};
