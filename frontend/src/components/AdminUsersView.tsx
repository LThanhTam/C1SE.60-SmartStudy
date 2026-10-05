import React, { useState, useEffect } from 'react';
import type { User, RoleName } from '../types/auth';
import { adminApi } from '../services/api';
import { Search, ShieldAlert, CheckCircle2, XCircle, RefreshCw } from 'lucide-react';

export const AdminUsersView: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [roleFilter, setRoleFilter] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [actionMsg, setActionMsg] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const fetchUsers = async () => {
    setIsLoading(true);
    try {
      const data = await adminApi.getUsers(roleFilter || undefined, searchQuery || undefined);
      setUsers(data);
    } catch {
      setActionMsg({ type: 'error', text: 'Không thể tải danh sách người dùng' });
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, [roleFilter]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchUsers();
  };

  const handleRoleChange = async (userId: string, newRole: RoleName) => {
    try {
      await adminApi.updateUserRole(userId, newRole);
      setActionMsg({ type: 'success', text: `Đã cập nhật vai trò người dùng sang ${newRole}` });
      fetchUsers();
    } catch {
      setActionMsg({ type: 'error', text: 'Cập nhật vai trò thất bại' });
    }
  };

  const handleStatusToggle = async (userId: string, currentStatus: boolean) => {
    try {
      await adminApi.updateUserStatus(userId, !currentStatus);
      const statusText = !currentStatus ? 'Kích hoạt' : 'Khóa';
      setActionMsg({ type: 'success', text: `Đã ${statusText} tài khoản người dùng thành công` });
      fetchUsers();
    } catch {
      setActionMsg({ type: 'error', text: 'Thay đổi trạng thái tài khoản thất bại' });
    }
  };

  return (
    <div className="admin-view-container">
      <div className="view-header">
        <div>
          <h2>Quản trị Người dùng & Phân quyền RBAC</h2>
          <p>Xem danh sách tài khoản, chuyển đổi vai trò và kích hoạt/khóa tài khoản</p>
        </div>
        <button className="btn btn-secondary" onClick={fetchUsers} disabled={isLoading}>
          <RefreshCw size={16} className={isLoading ? 'spin' : ''} />
          <span>Làm mới</span>
        </button>
      </div>

      {actionMsg && (
        <div className={`alert alert-${actionMsg.type}`}>
          {actionMsg.type === 'success' ? <CheckCircle2 size={18} /> : <ShieldAlert size={18} />}
          <span>{actionMsg.text}</span>
        </div>
      )}

      <div className="filter-bar">
        <form onSubmit={handleSearchSubmit} className="search-box">
          <Search size={18} className="search-icon" />
          <input
            type="text"
            placeholder="Tìm theo email hoặc họ tên..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <button type="submit" className="btn btn-primary btn-sm">Tìm kiếm</button>
        </form>

        <div className="role-filter">
          <label>Lọc vai trò:</label>
          <select value={roleFilter} onChange={(e) => setRoleFilter(e.target.value)}>
            <option value="">Tất cả vai trò</option>
            <option value="ADMIN">ADMIN</option>
            <option value="LECTURER">LECTURER</option>
            <option value="STUDENT">STUDENT</option>
          </select>
        </div>
      </div>

      <div className="table-responsive">
        <table className="data-table">
          <thead>
            <tr>
              <th>Họ và tên</th>
              <th>Email</th>
              <th>Vai trò</th>
              <th>Trạng thái</th>
              <th>Ngày tạo</th>
              <th>Thao tác</th>
            </tr>
          </thead>
          <tbody>
            {isLoading ? (
              <tr>
                <td colSpan={6} className="text-center py-4">Đang tải danh sách người dùng...</td>
              </tr>
            ) : users.length === 0 ? (
              <tr>
                <td colSpan={6} className="text-center py-4">Không tìm thấy người dùng nào phù hợp</td>
              </tr>
            ) : (
              users.map((u) => (
                <tr key={u.id}>
                  <td>
                    <strong>{u.full_name}</strong>
                  </td>
                  <td>{u.email}</td>
                  <td>
                    <select
                      className="role-dropdown"
                      value={u.role?.name || 'STUDENT'}
                      onChange={(e) => handleRoleChange(u.id, e.target.value as RoleName)}
                    >
                      <option value="STUDENT">STUDENT</option>
                      <option value="LECTURER">LECTURER</option>
                      <option value="ADMIN">ADMIN</option>
                    </select>
                  </td>
                  <td>
                    <span className={`status-pill ${u.is_active ? 'active' : 'inactive'}`}>
                      {u.is_active ? 'Đang hoạt động' : 'Đã khóa'}
                    </span>
                  </td>
                  <td>{new Date(u.created_at).toLocaleDateString('vi-VN')}</td>
                  <td>
                    <button
                      className={`btn btn-sm ${u.is_active ? 'btn-danger' : 'btn-success'}`}
                      onClick={() => handleStatusToggle(u.id, u.is_active)}
                    >
                      {u.is_active ? (
                        <>
                          <XCircle size={14} /> Khóa
                        </>
                      ) : (
                        <>
                          <CheckCircle2 size={14} /> Mở khóa
                        </>
                      )}
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
