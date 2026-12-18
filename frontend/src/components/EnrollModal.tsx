import React, { useState, useEffect } from 'react';
import { X, PlusCircle, AlertCircle } from 'lucide-react';
import { courseApi } from '../services/api';

interface EnrollModalProps {
  isOpen: boolean;
  onClose: () => void;
  onEnrollSuccess: (code: string, course?: any) => void;
  isAuthenticated?: boolean;
  onRequireAuth?: (
    code: string,
    courseInfo?: { course_code: string; title: string; semester?: string }
  ) => void;
}

export const EnrollModal: React.FC<EnrollModalProps> = ({
  isOpen,
  onClose,
  onEnrollSuccess,
  isAuthenticated,
  onRequireAuth,
}) => {
  const [code, setCode] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const hasAuth = isAuthenticated ?? Boolean(localStorage.getItem('smartstudy_access_token'));

  useEffect(() => {
    if (isOpen) {
      setErrorMsg(null);
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanedCode = code.trim().toUpperCase();
    if (!cleanedCode) return;
    setErrorMsg(null);
    setIsSubmitting(true);

    try {
      if (!hasAuth) {
        const verified = await courseApi.verifyEnrollCode(cleanedCode);
        const resolvedCode = (verified?.enrollment_code || cleanedCode).trim().toUpperCase();
        setCode('');
        onClose();
        if (onRequireAuth) {
          onRequireAuth(resolvedCode, verified);
        } else {
          onEnrollSuccess(resolvedCode, verified);
        }
        return;
      }

      const enrolledCourse = await courseApi.enroll(cleanedCode);
      onEnrollSuccess(cleanedCode, enrolledCourse);
      setCode('');
      onClose();
    } catch (err: any) {
      const statusCode = err?.response?.status;
      const detail = err?.response?.data?.detail;
      if (statusCode === 401 || detail === 'Not authenticated') {
        setErrorMsg(
          'Phiên đăng nhập đã hết hạn hoặc bạn chưa đăng nhập. Vui lòng đăng nhập lại để ghi danh môn học.'
        );
      } else {
        setErrorMsg(
          typeof detail === 'string'
            ? detail
            : 'Không thể ghi danh môn học. Vui lòng kiểm tra mã tham gia hoặc đăng nhập trước.'
        );
      }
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
      <div className="modal-card" style={{ maxWidth: '460px' }}>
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
          <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}>
            Tham Gia Môn Học
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
            Nhập <strong>Mã ghi danh 6 ký tự</strong> do Giảng viên cung cấp (Ví dụ: <code className="font-mono">SS450A</code>).
          </p>
        </div>

        <div style={{
          padding: '10px 12px',
          borderRadius: '8px',
          backgroundColor: 'var(--primary-subtle)',
          border: '1px solid var(--citation-border)',
          color: 'var(--text-main)',
          fontSize: '12.5px',
          lineHeight: 1.5,
          marginBottom: '14px'
        }}>
          <strong>Lưu ý phân biệt:</strong> Mã ghi danh gồm <strong>6 ký tự viết hoa</strong> (VD: <code className="font-mono">SS450A</code>), khác với Mã môn học (VD: <code className="font-mono">CMU-SE 450</code>, <code className="font-mono">CMU-SE 433</code>).
          {!hasAuth && (
            <div style={{ marginTop: '6px', color: 'var(--text-muted)' }}>
              Sau khi kiểm tra mã hợp lệ, hệ thống sẽ chuyển sang bước đăng nhập hoặc đăng ký tài khoản sinh viên để hoàn tất ghi danh.
            </div>
          )}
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
            <label className="form-label" htmlFor="enroll-code-input">Mã Ghi Danh 6 Ký Tự *</label>
            <input
              id="enroll-code-input"
              type="text"
              className="form-input font-mono"
              placeholder="Ví dụ: SS450A"
              value={code}
              onChange={(e) => setCode(e.target.value.replace(/^\s+/, '').replace(/\s{2,}/g, ' ').toUpperCase())}
              onBlur={() => setCode((prev) => prev.trim().toUpperCase())}
              required
              maxLength={30}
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
