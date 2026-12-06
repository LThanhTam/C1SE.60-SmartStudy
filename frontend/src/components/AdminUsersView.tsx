import React, { useState } from 'react';
import {
  Shield,
  Search,
  UserPlus,
  KeyRound,
  X,
  Eye,
  EyeOff,
  AlertCircle,
  CheckCircle2,
  Copy,
  Check
} from 'lucide-react';
import type { AdminCreateUserPayload, AdminCreateUserResult } from '../services/api';

export interface AdminUserItem {
  id: string;
  name: string;
  email: string;
  role: 'STUDENT' | 'LECTURER' | 'ADMIN';
  active: boolean;
  createdAt: string;
}

interface AdminUsersViewProps {
  users: AdminUserItem[];
  currentUserEmail?: string;
  hasMore?: boolean;
  isLoadingMore?: boolean;
  onLoadMore?: () => void;
  onToggleStatus: (userId: string) => void;
  onChangeRole: (userId: string, newRole: 'STUDENT' | 'LECTURER' | 'ADMIN') => void;
  onCreateUser?: (payload: AdminCreateUserPayload) => Promise<AdminCreateUserResult>;
  onResetPassword?: (userId: string, newPassword: string) => Promise<void>;
}

export const AdminUsersView: React.FC<AdminUsersViewProps> = ({
  users,
  currentUserEmail,
  hasMore = false,
  isLoadingMore = false,
  onLoadMore,
  onToggleStatus,
  onChangeRole,
  onCreateUser,
  onResetPassword,
}) => {
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');

  // Create user modal state
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showCreatePwd, setShowCreatePwd] = useState(false);
  const [role, setRole] = useState<'LECTURER' | 'STUDENT' | 'ADMIN'>('LECTURER');
  const [isActive, setIsActive] = useState(true);
  const [createError, setCreateError] = useState<string | null>(null);
  const [isCreating, setIsCreating] = useState(false);

  // Banner when auto-generated initial password was created
  const [createdNotice, setCreatedNotice] = useState<{
    email: string;
    role: string;
    generatedPassword?: string | null;
  } | null>(null);
  const [copiedPwd, setCopiedPwd] = useState(false);

  // Reset password modal state
  const [resetTarget, setResetTarget] = useState<AdminUserItem | null>(null);
  const [resetPwd, setResetPwd] = useState('');
  const [showResetPwd, setShowResetPwd] = useState(false);
  const [resetError, setResetError] = useState<string | null>(null);
  const [isResetting, setIsResetting] = useState(false);

  const filtered = users.filter((u) => {
    const matchSearch =
      u.name.toLowerCase().includes(search.toLowerCase()) ||
      u.email.toLowerCase().includes(search.toLowerCase());
    const matchRole = roleFilter ? u.role === roleFilter : true;
    return matchSearch && matchRole;
  });

  const handleCreateSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!onCreateUser) return;
    setCreateError(null);

    if (fullName.trim().length < 2) {
      setCreateError('Họ và tên phải có tối thiểu 2 ký tự.');
      return;
    }
    if (password.trim() && password.trim().length < 8) {
      setCreateError('Mật khẩu ban đầu phải có tối thiểu 8 ký tự (hoặc để trống để hệ thống tự sinh).');
      return;
    }

    setIsCreating(true);
    try {
      const created = await onCreateUser({
        full_name: fullName.trim(),
        email: email.trim().toLowerCase(),
        password: password.trim() || undefined,
        role,
        is_active: isActive,
      });
      setCreatedNotice({
        email: created.email,
        role: created.role?.name || role,
        generatedPassword: created.generated_password,
      });
      setFullName('');
      setEmail('');
      setPassword('');
      setRole('LECTURER');
      setIsActive(true);
      setShowCreateModal(false);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setCreateError(
        typeof detail === 'string'
          ? detail
          : detail?.message || 'Không thể tạo tài khoản người dùng mới.'
      );
    } finally {
      setIsCreating(false);
    }
  };

  const handleResetSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!resetTarget || !onResetPassword) return;
    setResetError(null);
    if (resetPwd.length < 8) {
      setResetError('Mật khẩu mới phải có tối thiểu 8 ký tự.');
      return;
    }
    setIsResetting(true);
    try {
      await onResetPassword(resetTarget.id, resetPwd);
      setResetTarget(null);
      setResetPwd('');
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setResetError(
        typeof detail === 'string' ? detail : 'Không thể đặt lại mật khẩu cho tài khoản này.'
      );
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Header */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          padding: '20px 24px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '12px'
        }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
              <div style={{
                width: '28px',
                height: '28px',
                borderRadius: '6px',
                backgroundColor: 'var(--danger-bg)',
                color: 'var(--danger-text)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Shield size={16} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Quản Trị Người Dùng & Phân Quyền RBAC
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Quản lý danh sách tài khoản toàn trường, tạo tài khoản Giảng viên và gán vai trò RBAC
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
            {onCreateUser && (
              <button
                type="button"
                onClick={() => {
                  setCreateError(null);
                  setRole('LECTURER');
                  setShowCreateModal(true);
                }}
                className="btn-academic btn-primary"
                style={{ fontSize: '13px', padding: '8px 14px' }}
              >
                <UserPlus size={15} />
                <span>+ Tạo tài khoản Giảng viên</span>
              </button>
            )}

            <div style={{
              fontSize: '12px',
              fontFamily: 'var(--font-mono)',
              padding: '5px 10px',
              borderRadius: '6px',
              backgroundColor: 'var(--danger-bg)',
              color: 'var(--danger-text)',
              border: '1px solid var(--danger-border)'
            }}>
              Đặc quyền Admin
            </div>
          </div>
        </div>

        {/* Created user summary / auto-generated password banner */}
        {createdNotice && (
          <div style={{
            padding: '12px 16px',
            borderRadius: '10px',
            backgroundColor: 'var(--success-bg)',
            border: '1px solid var(--success-border)',
            color: 'var(--success-text)',
            fontSize: '13px',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '10px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
              <CheckCircle2 size={16} />
              <span>
                Đã tạo tài khoản <strong>{createdNotice.email}</strong> (Vai trò: <strong>{createdNotice.role}</strong>).
                {createdNotice.generatedPassword && (
                  <>
                    {' '}Mật khẩu khởi tạo tự động:{' '}
                    <code style={{
                      fontFamily: 'var(--font-mono)',
                      padding: '2px 6px',
                      borderRadius: '4px',
                      backgroundColor: 'var(--bg-main)',
                      border: '1px solid var(--success-border)'
                    }}>
                      {createdNotice.generatedPassword}
                    </code>
                  </>
                )}
              </span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              {createdNotice.generatedPassword && (
                <button
                  type="button"
                  onClick={() => {
                    navigator.clipboard.writeText(createdNotice.generatedPassword || '');
                    setCopiedPwd(true);
                    setTimeout(() => setCopiedPwd(false), 2000);
                  }}
                  className="btn-academic btn-outline"
                  style={{ padding: '3px 8px', fontSize: '11.5px', height: '26px' }}
                >
                  {copiedPwd ? <Check size={12} /> : <Copy size={12} />}
                  <span>{copiedPwd ? 'Đã chép' : 'Chép MK'}</span>
                </button>
              )}
              <button
                type="button"
                onClick={() => setCreatedNotice(null)}
                className="btn-academic btn-subtle"
                style={{ width: '26px', height: '26px', padding: 0 }}
                aria-label="Đóng thông báo"
              >
                <X size={13} />
              </button>
            </div>
          </div>
        )}

        {/* Filters */}
        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: '240px', position: 'relative' }}>
            <Search size={15} style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-dim)' }} />
            <input
              type="text"
              className="form-input"
              style={{ paddingLeft: '36px' }}
              placeholder="Tìm tài khoản theo email hoặc họ tên..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <select
            className="form-input"
            style={{ width: 'auto', minWidth: '160px', cursor: 'pointer' }}
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
          >
            <option value="">Tất cả vai trò</option>
            <option value="STUDENT">Sinh viên (STUDENT)</option>
            <option value="LECTURER">Giảng viên (LECTURER)</option>
            <option value="ADMIN">Quản trị viên (ADMIN)</option>
          </select>
        </div>

        {/* Users Table */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          overflow: 'hidden'
        }}>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
              <thead>
                <tr style={{
                  borderBottom: '1px solid var(--border-color)',
                  backgroundColor: 'var(--bg-main)',
                  textAlign: 'left'
                }}>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>HỌ VÀ TÊN</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>EMAIL TRƯỜNG</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>VAI TRÒ (RBAC)</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>TRẠNG THÁI</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600, textAlign: 'right' }}>THAO TÁC</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((u) => {
                  const isSelf = Boolean(currentUserEmail && u.email.toLowerCase() === currentUserEmail.toLowerCase());
                  return (
                    <tr key={u.id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                      <td style={{ padding: '12px 18px', fontWeight: 500, color: 'var(--text-main)' }}>
                        {u.name}{' '}
                        {isSelf && (
                          <span style={{
                            fontSize: '11px',
                            fontFamily: 'var(--font-mono)',
                            color: 'var(--primary)',
                            backgroundColor: 'var(--primary-subtle)',
                            padding: '2px 6px',
                            borderRadius: '4px',
                            marginLeft: '6px'
                          }}>
                            Bạn
                          </span>
                        )}
                      </td>
                      <td style={{ padding: '12px 18px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', fontSize: '12.5px' }}>
                        {u.email}
                      </td>
                      <td style={{ padding: '12px 18px' }}>
                        <select
                          value={u.role}
                          disabled={isSelf}
                          onChange={(e) => onChangeRole(u.id, e.target.value as any)}
                          style={{
                            padding: '4px 8px',
                            borderRadius: '6px',
                            border: '1px solid var(--border-color)',
                            backgroundColor: 'var(--bg-main)',
                            color: 'var(--text-main)',
                            fontSize: '12px',
                            fontFamily: 'var(--font-sans)',
                            cursor: isSelf ? 'not-allowed' : 'pointer',
                            opacity: isSelf ? 0.65 : 1
                          }}
                        >
                          <option value="STUDENT">Sinh viên</option>
                          <option value="LECTURER">Giảng viên</option>
                          <option value="ADMIN">Quản trị viên</option>
                        </select>
                      </td>
                      <td style={{ padding: '12px 18px' }}>
                        <span style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '4px',
                          color: u.active ? 'var(--success-text)' : 'var(--danger-text)',
                          fontSize: '12px',
                          fontWeight: 500
                        }}>
                          ● {u.active ? 'Đang kích hoạt' : 'Đã khóa'}
                        </span>
                      </td>
                      <td style={{ padding: '12px 18px', textAlign: 'right' }}>
                        <div style={{ display: 'inline-flex', gap: '6px', alignItems: 'center' }}>
                          {onResetPassword && !isSelf && (
                            <button
                              type="button"
                              onClick={() => {
                                setResetTarget(u);
                                setResetPwd('');
                                setResetError(null);
                              }}
                              className="btn-academic btn-outline"
                              style={{ padding: '4px 9px', fontSize: '12px' }}
                              title="Đặt lại mật khẩu tài khoản"
                            >
                              <KeyRound size={12} />
                              <span>Đặt lại MK</span>
                            </button>
                          )}
                          <button
                            type="button"
                            disabled={isSelf}
                            onClick={() => onToggleStatus(u.id)}
                            className="btn-academic btn-outline"
                            style={{
                              padding: '4px 10px',
                              fontSize: '12px',
                              color: isSelf ? 'var(--text-dim)' : u.active ? 'var(--danger-text)' : 'var(--success-text)'
                            }}
                          >
                            {isSelf ? 'Đang dùng' : u.active ? 'Khóa' : 'Kích hoạt'}
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {hasMore && onLoadMore && (
            <div style={{ padding: '12px 18px', borderTop: '1px solid var(--border-color)', textAlign: 'center', backgroundColor: 'var(--bg-main)' }}>
              <button
                type="button"
                disabled={isLoadingMore}
                onClick={onLoadMore}
                className="btn-academic btn-outline"
                style={{ padding: '6px 16px', fontSize: '12.5px' }}
              >
                {isLoadingMore ? 'Đang tải thêm...' : 'Tải thêm người dùng'}
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Create Lecturer / User Modal */}
      {showCreateModal && (
        <div
          className="modal-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) setShowCreateModal(false);
          }}
          role="dialog"
          aria-modal="true"
          aria-labelledby="admin-create-user-title"
        >
          <div className="modal-card" style={{ maxWidth: '470px' }}>
            <button
              type="button"
              onClick={() => setShowCreateModal(false)}
              className="btn-academic btn-subtle"
              style={{ position: 'absolute', right: '16px', top: '16px', width: '32px', height: '32px', padding: 0 }}
              title="Đóng"
              aria-label="Đóng"
            >
              <X size={16} />
            </button>

            <div style={{ marginBottom: '18px' }}>
              <h2
                id="admin-create-user-title"
                style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}
              >
                Tạo Tài Khoản Người Dùng Mới
              </h2>
              <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
                Cấp tài khoản Giảng viên, Sinh viên hoặc Quản trị viên trực tiếp trên hệ thống
              </p>
            </div>

            {createError && (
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
                <span>{createError}</span>
              </div>
            )}

            <form onSubmit={handleCreateSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div>
                <label className="form-label" htmlFor="cu-fullname">Họ và Tên *</label>
                <input
                  id="cu-fullname"
                  type="text"
                  className="form-input"
                  placeholder="Ví dụ: TS. Nguyễn Văn Minh"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  required
                  autoFocus
                />
              </div>

              <div>
                <label className="form-label" htmlFor="cu-email">Email Trường *</label>
                <input
                  id="cu-email"
                  type="email"
                  className="form-input"
                  placeholder="giangvien@duytan.edu.vn"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>

              <div>
                <label className="form-label" htmlFor="cu-role">Vai Trò Hệ Thống *</label>
                <select
                  id="cu-role"
                  className="form-input"
                  value={role}
                  onChange={(e) => setRole(e.target.value as 'LECTURER' | 'STUDENT' | 'ADMIN')}
                  style={{ cursor: 'pointer' }}
                >
                  <option value="LECTURER">Giảng viên (Lecturer)</option>
                  <option value="STUDENT">Sinh viên (Student)</option>
                  <option value="ADMIN">Quản trị viên (Admin)</option>
                </select>
              </div>

              <div>
                <label className="form-label" htmlFor="cu-password">Mật Khẩu Ban Đầu (Tuỳ chọn)</label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="cu-password"
                    type={showCreatePwd ? 'text' : 'password'}
                    className="form-input"
                    style={{ paddingRight: '40px' }}
                    placeholder="Để trống để hệ thống tự sinh mật khẩu mạnh"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                  <button
                    type="button"
                    onClick={() => setShowCreatePwd((v) => !v)}
                    aria-label={showCreatePwd ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                    style={{
                      position: 'absolute',
                      right: '10px',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'none',
                      border: 'none',
                      color: 'var(--text-dim)',
                      cursor: 'pointer',
                      padding: '2px'
                    }}
                  >
                    {showCreatePwd ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>

              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '13px', color: 'var(--text-main)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={isActive}
                  onChange={(e) => setIsActive(e.target.checked)}
                  className="notebook-checkbox"
                />
                <span>Kích hoạt tài khoản ngay sau khi tạo</span>
              </label>

              <button
                type="submit"
                disabled={isCreating}
                className="btn-academic btn-primary"
                style={{ width: '100%', padding: '10px', marginTop: '4px' }}
              >
                <UserPlus size={15} />
                <span>{isCreating ? 'Đang tạo tài khoản...' : 'Tạo Tài Khoản'}</span>
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Reset User Password Modal */}
      {resetTarget && (
        <div
          className="modal-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) setResetTarget(null);
          }}
          role="dialog"
          aria-modal="true"
          aria-labelledby="admin-reset-pwd-title"
        >
          <div className="modal-card" style={{ maxWidth: '420px' }}>
            <button
              type="button"
              onClick={() => setResetTarget(null)}
              className="btn-academic btn-subtle"
              style={{ position: 'absolute', right: '16px', top: '16px', width: '32px', height: '32px', padding: 0 }}
              title="Đóng"
              aria-label="Đóng"
            >
              <X size={16} />
            </button>

            <div style={{ marginBottom: '16px' }}>
              <h2
                id="admin-reset-pwd-title"
                style={{ fontSize: '17px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}
              >
                Đặt Lại Mật Khẩu
              </h2>
              <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
                Tài khoản: <strong>{resetTarget.name}</strong> ({resetTarget.email})
              </p>
            </div>

            {resetError && (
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
                <span>{resetError}</span>
              </div>
            )}

            <form onSubmit={handleResetSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div>
                <label className="form-label" htmlFor="rp-new">Mật Khẩu Mới *</label>
                <div style={{ position: 'relative' }}>
                  <input
                    id="rp-new"
                    type={showResetPwd ? 'text' : 'password'}
                    className="form-input"
                    style={{ paddingRight: '40px' }}
                    placeholder="Tối thiểu 8 ký tự"
                    value={resetPwd}
                    onChange={(e) => setResetPwd(e.target.value)}
                    required
                    autoFocus
                  />
                  <button
                    type="button"
                    onClick={() => setShowResetPwd((v) => !v)}
                    aria-label={showResetPwd ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
                    style={{
                      position: 'absolute',
                      right: '10px',
                      top: '50%',
                      transform: 'translateY(-50%)',
                      background: 'none',
                      border: 'none',
                      color: 'var(--text-dim)',
                      cursor: 'pointer',
                      padding: '2px'
                    }}
                  >
                    {showResetPwd ? <EyeOff size={15} /> : <Eye size={15} />}
                  </button>
                </div>
              </div>

              <button
                type="submit"
                disabled={isResetting}
                className="btn-academic btn-primary"
                style={{ width: '100%', padding: '10px' }}
              >
                <KeyRound size={15} />
                <span>{isResetting ? 'Đang đặt lại...' : 'Xác Nhận Đặt Lại Mật Khẩu'}</span>
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
