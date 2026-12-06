import React, { useState, useEffect } from 'react';
import {
  X,
  User as UserIcon,
  KeyRound,
  Eye,
  EyeOff,
  AlertCircle,
  CheckCircle2,
  Save,
  Calendar,
  Shield,
  Mail,
} from 'lucide-react';
import { authApi, userApi } from '../services/api';
import type { RoleName, User } from '../types/auth';

export type ProfileModalTab = 'profile' | 'password';

export interface ProfileModalUserInput {
  id?: string;
  full_name: string;
  email: string;
  role?: { name: RoleName } | null;
  created_at?: string;
  student_code?: string | null;
  phone?: string | null;
  department?: string | null;
}

interface ProfileModalProps {
  isOpen: boolean;
  initialTab?: ProfileModalTab;
  user: ProfileModalUserInput;
  onClose: () => void;
  onProfileUpdated: (updated: User) => void;
  onSuccess?: (message: string) => void;
}

const ROLE_DISPLAY_VI: Record<RoleName, string> = {
  STUDENT: 'Sinh viên',
  LECTURER: 'Giảng viên',
  ADMIN: 'Quản trị viên',
};

export const ProfileModal: React.FC<ProfileModalProps> = ({
  isOpen,
  initialTab = 'profile',
  user,
  onClose,
  onProfileUpdated,
  onSuccess,
}) => {
  const [activeTab, setActiveTab] = useState<ProfileModalTab>(initialTab);

  // Tab 1: Personal profile fields
  const [fullName, setFullName] = useState(user.full_name || '');
  const [studentCode, setStudentCode] = useState(user.student_code || '');
  const [phone, setPhone] = useState(user.phone || '');
  const [department, setDepartment] = useState(user.department || '');
  const [joinedAt, setJoinedAt] = useState<string | undefined>(user.created_at);
  const [profileRole, setProfileRole] = useState<RoleName>(user.role?.name || 'STUDENT');
  const [profileError, setProfileError] = useState<string | null>(null);
  const [profileSuccess, setProfileSuccess] = useState<string | null>(null);
  const [isSavingProfile, setIsSavingProfile] = useState(false);

  // Tab 2: Change password fields
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [showCurrent, setShowCurrent] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  const [pwdError, setPwdError] = useState<string | null>(null);
  const [pwdSuccess, setPwdSuccess] = useState<string | null>(null);
  const [isSavingPwd, setIsSavingPwd] = useState(false);

  useEffect(() => {
    if (!isOpen) return;
    setActiveTab(initialTab);
    setFullName(user.full_name || '');
    setStudentCode(user.student_code || '');
    setPhone(user.phone || '');
    setDepartment(user.department || '');
    setJoinedAt(user.created_at);
    setProfileRole(user.role?.name || 'STUDENT');
    setProfileError(null);
    setProfileSuccess(null);
    setPwdError(null);
    setPwdSuccess(null);
    setCurrentPassword('');
    setNewPassword('');
    setConfirmPassword('');
    setShowCurrent(false);
    setShowNew(false);
    setShowConfirm(false);

    let cancelled = false;
    userApi
      .getMe()
      .then((fresh) => {
        if (cancelled || !fresh) return;
        setFullName(fresh.full_name || '');
        setStudentCode(fresh.student_code || '');
        setPhone(fresh.phone || '');
        setDepartment(fresh.department || '');
        setJoinedAt(fresh.created_at);
        if (fresh.role?.name) setProfileRole(fresh.role.name);
      })
      .catch(() => {
        // Keep passed props cleanly when offline or mocked
      });

    return () => {
      cancelled = true;
    };
  }, [isOpen, initialTab, user.email, user.full_name, user.created_at, user.student_code, user.phone, user.department, user.role?.name]);

  if (!isOpen) return null;

  const trimmedName = fullName.trim().replace(/\s+/g, ' ');
  const avatarInitial = (trimmedName || user.full_name || user.email || 'U').charAt(0).toUpperCase();
  const formattedDate = joinedAt
    ? new Date(joinedAt).toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit', year: 'numeric' })
    : '—';

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfileError(null);
    setProfileSuccess(null);

    if (trimmedName.length < 2 || trimmedName.length > 100) {
      setProfileError('Họ và tên phải có từ 2 đến 100 ký tự.');
      return;
    }

    setIsSavingProfile(true);
    try {
      const updated = await userApi.updateMe({
        full_name: trimmedName,
        student_code: studentCode.trim() || null,
        phone: phone.trim() || null,
        department: department.trim() || null,
      });
      setFullName(updated.full_name);
      setStudentCode(updated.student_code || '');
      setPhone(updated.phone || '');
      setDepartment(updated.department || '');
      onProfileUpdated(updated);
      const msg = 'Đã cập nhật thông tin tài khoản thành công.';
      setProfileSuccess(msg);
      if (onSuccess) onSuccess(msg);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      if (Array.isArray(detail) && detail[0]?.msg) {
        setProfileError(detail[0].msg);
      } else {
        setProfileError(
          typeof detail === 'string'
            ? detail
            : detail?.message || 'Không thể cập nhật thông tin tài khoản. Vui lòng thử lại.'
        );
      }
    } finally {
      setIsSavingProfile(false);
    }
  };

  const handleSavePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwdError(null);
    setPwdSuccess(null);

    if (newPassword.length < 8) {
      setPwdError('Mật khẩu mới phải có tối thiểu 8 ký tự.');
      return;
    }
    if (newPassword !== confirmPassword) {
      setPwdError('Mật khẩu xác nhận không trùng khớp với mật khẩu mới.');
      return;
    }
    if (newPassword === currentPassword) {
      setPwdError('Mật khẩu mới phải khác mật khẩu hiện tại.');
      return;
    }

    setIsSavingPwd(true);
    try {
      const res = await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
        confirm_password: confirmPassword,
      });
      if (res.access_token && res.refresh_token) {
        localStorage.setItem('smartstudy_access_token', res.access_token);
        localStorage.setItem('smartstudy_refresh_token', res.refresh_token);
        window.dispatchEvent(new Event('auth-updated'));
      }
      const msg = res.message || 'Đổi mật khẩu thành công.';
      setPwdSuccess(msg);
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
      if (onSuccess) onSuccess(msg);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setPwdError(
        typeof detail === 'string'
          ? detail
          : detail?.message || 'Không thể đổi mật khẩu. Vui lòng kiểm tra lại.'
      );
    } finally {
      setIsSavingPwd(false);
    }
  };

  const renderRoleBadgeStyle = (role: RoleName): React.CSSProperties => {
    if (role === 'ADMIN') {
      return {
        backgroundColor: 'var(--danger-bg)',
        color: 'var(--danger-text)',
        border: '1px solid var(--danger-border)',
      };
    }
    if (role === 'LECTURER') {
      return {
        backgroundColor: 'var(--primary-subtle)',
        color: 'var(--primary)',
        border: '1px solid var(--citation-border)',
      };
    }
    return {
      backgroundColor: 'var(--success-bg)',
      color: 'var(--success-text)',
      border: '1px solid var(--success-border)',
    };
  };

  return (
    <div
      className="modal-backdrop"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      role="dialog"
      aria-modal="true"
      aria-labelledby="profile-modal-title"
    >
      <div className="modal-card" style={{ maxWidth: '500px' }}>
        <button
          type="button"
          onClick={onClose}
          className="btn-academic btn-subtle"
          style={{ position: 'absolute', right: '16px', top: '16px', width: '32px', height: '32px', padding: 0 }}
          title="Đóng"
          aria-label="Đóng"
        >
          <X size={16} />
        </button>

        <div style={{ marginBottom: '16px' }}>
          <h2
            id="profile-modal-title"
            style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}
          >
            Tài Khoản Cá Nhân
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
            Quản lý thông tin hồ sơ và bảo mật tài khoản SmartStudy AI
          </p>
        </div>

        {/* 2-Tab Navigation */}
        <div className="profile-tabs-bar" role="tablist" aria-label="Tài khoản cá nhân">
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === 'profile'}
            className={`profile-tab-btn ${activeTab === 'profile' ? 'is-active' : ''}`}
            onClick={() => setActiveTab('profile')}
          >
            <UserIcon size={14} />
            <span>Thông tin cá nhân</span>
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={activeTab === 'password'}
            className={`profile-tab-btn ${activeTab === 'password' ? 'is-active' : ''}`}
            onClick={() => setActiveTab('password')}
          >
            <KeyRound size={14} />
            <span>Đổi mật khẩu</span>
          </button>
        </div>

        {activeTab === 'profile' ? (
          <div role="tabpanel" aria-label="Thông tin cá nhân">
            {/* Avatar & Account Summary Header */}
            <div style={{
              display: 'flex',
              alignItems: 'center',
              gap: '14px',
              padding: '14px',
              borderRadius: '10px',
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              marginBottom: '16px',
            }}>
              <div style={{
                width: '48px',
                height: '48px',
                borderRadius: '12px',
                backgroundColor: 'var(--primary-subtle)',
                border: '1px solid var(--citation-border)',
                color: 'var(--primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '20px',
                fontWeight: 700,
                flexShrink: 0,
              }}>
                {avatarInitial}
              </div>

              <div style={{ minWidth: 0, flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                  <strong style={{ fontSize: '15px', color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {trimmedName || user.full_name}
                  </strong>
                  <span style={{
                    fontSize: '11px',
                    fontWeight: 600,
                    padding: '2px 8px',
                    borderRadius: '6px',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '4px',
                    ...renderRoleBadgeStyle(profileRole),
                  }}>
                    <Shield size={11} />
                    <span>{ROLE_DISPLAY_VI[profileRole]}</span>
                  </span>
                </div>
                <div style={{ fontSize: '12.5px', color: 'var(--text-muted)', marginTop: '2px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                  {user.email}
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px', display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                  <Calendar size={11} />
                  <span>Ngày tham gia: {formattedDate}</span>
                </div>
              </div>
            </div>

            {profileError && (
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
                marginBottom: '14px',
              }}>
                <AlertCircle size={16} style={{ flexShrink: 0 }} />
                <span>{profileError}</span>
              </div>
            )}

            {profileSuccess && (
              <div style={{
                padding: '10px 14px',
                borderRadius: '8px',
                backgroundColor: 'var(--success-bg)',
                border: '1px solid var(--success-border)',
                color: 'var(--success-text)',
                fontSize: '13px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                marginBottom: '14px',
              }}>
                <CheckCircle2 size={16} style={{ flexShrink: 0 }} />
                <span>{profileSuccess}</span>
              </div>
            )}

            <form onSubmit={handleSaveProfile} style={{ display: 'flex', flexDirection: 'column', gap: '13px' }}>
              <div>
                <label className="form-label" htmlFor="profile-fullname">Họ và tên *</label>
                <input
                  id="profile-fullname"
                  type="text"
                  className="form-input"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="Nhập họ và tên (2–100 ký tự)"
                  required
                  maxLength={100}
                />
              </div>

              <div>
                <label className="form-label" htmlFor="profile-email">Email đăng nhập (Chỉ đọc)</label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="profile-email"
                    type="email"
                    className="form-input"
                    value={user.email}
                    readOnly
                    disabled
                    style={{ paddingLeft: '34px', opacity: 0.72, cursor: 'not-allowed' }}
                  />
                  <Mail size={14} style={{ position: 'absolute', left: '11px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-dim)' }} />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))', gap: '12px' }}>
                <div>
                  <label className="form-label" htmlFor="profile-code">
                    {profileRole === 'STUDENT' ? 'Mã số sinh viên (MSSV)' : 'Mã cán bộ / Định danh'}
                  </label>
                  <input
                    id="profile-code"
                    type="text"
                    className="form-input font-mono"
                    value={studentCode}
                    onChange={(e) => setStudentCode(e.target.value)}
                    placeholder={profileRole === 'STUDENT' ? 'VD: 28211101234' : 'VD: GV-CMU-01'}
                    maxLength={30}
                  />
                </div>
                <div>
                  <label className="form-label" htmlFor="profile-phone">Số điện thoại</label>
                  <input
                    id="profile-phone"
                    type="tel"
                    className="form-input"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="VD: 0905123456"
                    maxLength={20}
                  />
                </div>
              </div>

              <div>
                <label className="form-label" htmlFor="profile-department">Khoa / Lớp / Bộ môn</label>
                <input
                  id="profile-department"
                  type="text"
                  className="form-input"
                  value={department}
                  onChange={(e) => setDepartment(e.target.value)}
                  placeholder="VD: Khoa Công nghệ Phần mềm - CMU"
                  maxLength={120}
                />
              </div>

              <button
                type="submit"
                disabled={isSavingProfile}
                className="btn-academic btn-primary"
                style={{ width: '100%', padding: '10px', marginTop: '4px' }}
              >
                <Save size={15} />
                <span>{isSavingProfile ? 'Đang lưu thay đổi...' : 'Lưu thay đổi'}</span>
              </button>
            </form>
          </div>
        ) : (
          <div role="tabpanel" aria-label="Đổi mật khẩu">
            {pwdError && (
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
                marginBottom: '14px',
              }}>
                <AlertCircle size={16} style={{ flexShrink: 0 }} />
                <span>{pwdError}</span>
              </div>
            )}

            {pwdSuccess && (
              <div style={{
                padding: '10px 14px',
                borderRadius: '8px',
                backgroundColor: 'var(--success-bg)',
                border: '1px solid var(--success-border)',
                color: 'var(--success-text)',
                fontSize: '13px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                marginBottom: '14px',
              }}>
                <CheckCircle2 size={16} style={{ flexShrink: 0 }} />
                <span>{pwdSuccess}</span>
              </div>
            )}

            <form onSubmit={handleSavePassword} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div>
                <label className="form-label" htmlFor="pm-current">Mật khẩu hiện tại *</label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="pm-current"
                    type={showCurrent ? 'text' : 'password'}
                    className="form-input"
                    style={{ paddingRight: '40px' }}
                    placeholder="Nhập mật khẩu hiện tại"
                    value={currentPassword}
                    onChange={(e) => setCurrentPassword(e.target.value)}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowCurrent((v) => !v)}
                    aria-label={showCurrent ? 'Ẩn mật khẩu hiện tại' : 'Hiện mật khẩu hiện tại'}
                    style={{
                      position: 'absolute',
                      right: '10px',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'none',
                      border: 'none',
                      color: 'var(--text-dim)',
                      cursor: 'pointer',
                      padding: '2px',
                    }}
                  >
                    {showCurrent ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>

              <div>
                <label className="form-label" htmlFor="pm-new">Mật khẩu mới *</label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="pm-new"
                    type={showNew ? 'text' : 'password'}
                    className="form-input"
                    style={{ paddingRight: '40px' }}
                    placeholder="Tối thiểu 8 ký tự"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowNew((v) => !v)}
                    aria-label={showNew ? 'Ẩn mật khẩu mới' : 'Hiện mật khẩu mới'}
                    style={{
                      position: 'absolute',
                      right: '10px',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'none',
                      border: 'none',
                      color: 'var(--text-dim)',
                      cursor: 'pointer',
                      padding: '2px',
                    }}
                  >
                    {showNew ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>

              <div>
                <label className="form-label" htmlFor="pm-confirm">Xác nhận mật khẩu mới *</label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="pm-confirm"
                    type={showConfirm ? 'text' : 'password'}
                    className="form-input"
                    style={{ paddingRight: '40px' }}
                    placeholder="Nhập lại mật khẩu mới"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirm((v) => !v)}
                    aria-label={showConfirm ? 'Ẩn xác nhận mật khẩu' : 'Hiện xác nhận mật khẩu'}
                    style={{
                      position: 'absolute',
                      right: '10px',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'none',
                      border: 'none',
                      color: 'var(--text-dim)',
                      cursor: 'pointer',
                      padding: '2px',
                    }}
                  >
                    {showConfirm ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>

              <button
                type="submit"
                disabled={isSavingPwd}
                className="btn-academic btn-primary"
                style={{ width: '100%', padding: '10px', marginTop: '4px' }}
              >
                <KeyRound size={15} />
                <span>{isSavingPwd ? 'Đang cập nhật mật khẩu...' : 'Cập nhật mật khẩu'}</span>
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};
