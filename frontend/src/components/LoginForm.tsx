import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Mail, Lock, LogIn, AlertCircle } from 'lucide-react';

interface LoginFormProps {
  onSwitchToRegister: () => void;
}

export const LoginForm: React.FC<LoginFormProps> = ({ onSwitchToRegister }) => {
  const { login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    if (!email || !password) {
      setErrorMsg('Vui lòng nhập đầy đủ email và mật khẩu');
      return;
    }

    setIsSubmitting(true);
    try {
      await login({ email, password });
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Đăng nhập thất bại. Vui lòng kiểm tra lại thông tin.';
      setErrorMsg(msg);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleFillDemo = (type: 'admin' | 'student' | 'lecturer') => {
    if (type === 'admin') {
      setEmail('admin@smartstudy.edu.vn');
      setPassword('Admin@123456');
    } else if (type === 'lecturer') {
      setEmail('lecturer1@duytan.edu.vn');
      setPassword('Password@123');
    } else {
      setEmail('student1@duytan.edu.vn');
      setPassword('Password@123');
    }
  };

  return (
    <div className="auth-card">
      <div className="auth-header">
        <h2>Đăng nhập SmartStudy</h2>
        <p>Hệ thống Trợ lý học tập thông minh dựa trên tài liệu môn học</p>
      </div>

      {errorMsg && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{errorMsg}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="auth-form">
        <div className="form-group">
          <label>Email đại học / cá nhân</label>
          <div className="input-wrapper">
            <Mail size={18} className="input-icon" />
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="example@duytan.edu.vn"
              required
            />
          </div>
        </div>

        <div className="form-group">
          <label>Mật khẩu</label>
          <div className="input-wrapper">
            <Lock size={18} className="input-icon" />
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
            />
          </div>
        </div>

        <button type="submit" className="btn btn-primary btn-full" disabled={isSubmitting}>
          <LogIn size={18} />
          <span>{isSubmitting ? 'Đang xác thực...' : 'Đăng nhập'}</span>
        </button>
      </form>

      <div className="demo-accounts">
        <span className="demo-label">Tài khoản trải nghiệm mẫu:</span>
        <div className="demo-buttons">
          <button type="button" className="btn btn-ghost" onClick={() => handleFillDemo('admin')}>
            Admin mẫu
          </button>
          <button type="button" className="btn btn-ghost" onClick={() => handleFillDemo('student')}>
            Sinh viên mẫu
          </button>
          <button type="button" className="btn btn-ghost" onClick={() => handleFillDemo('lecturer')}>
            Giảng viên mẫu
          </button>
        </div>
      </div>

      <div className="auth-footer">
        <span>Chưa có tài khoản? </span>
        <button type="button" className="link-btn" onClick={onSwitchToRegister}>
          Đăng ký tài khoản mới
        </button>
      </div>
    </div>
  );
};
