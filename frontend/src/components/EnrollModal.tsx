import React, { useState } from 'react';
import { X, PlusCircle, AlertCircle } from 'lucide-react';
import { courseApi } from '../services/api';

interface EnrollModalProps {
  isOpen: boolean;
  onClose: () => void;
  onEnrollSuccess: (code: string, course?: any) => void;
}

export const EnrollModal: React.FC<EnrollModalProps> = ({
  isOpen,
  onClose,
  onEnrollSuccess
}) => {
  const [code, setCode] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!code.trim()) return;
    setErrorMsg(null);
    setIsSubmitting(true);

    try {
      const enrolledCourse = await courseApi.enroll(code.trim().toUpperCase());
      onEnrollSuccess(code.trim().toUpperCase(), enrolledCourse);
      setCode('');
      onClose();
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(
        typeof detail === 'string'
          ? detail
          : 'Không thể ghi danh môn học. Vui lòng kiểm tra mã tham gia hoặc đăng nhập trước.'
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
            disabled={!code.trim() || isSubmitting}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '10px' }}
          >
            <PlusCircle size={15} />
            <span>{isSubmitting ? 'Đang kiểm tra mã...' : 'Xác Nhận Tham Gia Môn Học'}</span>
          </button>
        </form>
      </div>
    </div>
  );
};
