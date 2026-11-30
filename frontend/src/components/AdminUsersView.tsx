import React, { useState } from 'react';
import { Shield, Search } from 'lucide-react';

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
  onToggleStatus: (userId: string) => void;
  onChangeRole: (userId: string, newRole: 'STUDENT' | 'LECTURER' | 'ADMIN') => void;
}

export const AdminUsersView: React.FC<AdminUsersViewProps> = ({
  users,
  currentUserEmail,
  onToggleStatus,
  onChangeRole
}) => {
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');

  const filtered = users.filter((u) => {
    const matchSearch =
      u.name.toLowerCase().includes(search.toLowerCase()) ||
      u.email.toLowerCase().includes(search.toLowerCase());
    const matchRole = roleFilter ? u.role === roleFilter : true;
    return matchSearch && matchRole;
  });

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
              Quản lý danh sách tài khoản toàn trường, gán vai trò Sinh viên / Giảng viên / Quản trị viên
            </p>
          </div>

          <div style={{
            fontSize: '12px',
            fontFamily: 'var(--font-mono)',
            padding: '4px 10px',
            borderRadius: '6px',
            backgroundColor: 'var(--danger-bg)',
            color: 'var(--danger-text)',
            border: '1px solid var(--danger-border)'
          }}>
            Đặc quyền Quản trị viên (Admin)
          </div>
        </div>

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
                    </td>
                  </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
