import React, { useState } from 'react';
import { X, PlusCircle } from 'lucide-react';

interface EnrollModalProps {
  isOpen: boolean;
  onClose: () => void;
  onEnrollSuccess: (code: string) => void;
}

export const EnrollModal: React.FC<EnrollModalProps> = ({
  isOpen,
  onClose,
  onEnrollSuccess
}) => {
  const [code, setCode] = useState('');

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!code.trim()) return;
    onEnrollSuccess(code.trim().toUpperCase());
    onClose();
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
      <div className="modal-card" style={{ maxWidth: '440px' }}>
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
            Tham Gia Môn Học
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
            Nhập mã ghi danh 6 ký tự do Giảng viên cung cấp (Ví dụ: SS450A)
          </p>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div>
            <label className="form-label">Mã Ghi Danh (Enrollment Code) *</label>
            <input
              type="text"
              className="form-input font-mono"
              placeholder="SS450A"
              value={code}
              onChange={(e) => setCode(e.target.value.toUpperCase())}
              required
              maxLength={10}
              autoFocus
            />
          </div>

          <button
            type="submit"
            disabled={!code.trim()}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '10px' }}
          >
            <PlusCircle size={15} />
            <span>Xác Nhận Tham Gia Môn Học</span>
          </button>
        </form>
      </div>
    </div>
  );
};
