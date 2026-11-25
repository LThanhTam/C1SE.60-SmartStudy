import React, { useState } from 'react';
import { X, BookPlus } from 'lucide-react';

interface CreateCourseModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateSuccess: (course: { id: number; code: string; title: string; count: number; collection: string }) => void;
}

export const CreateCourseModal: React.FC<CreateCourseModalProps> = ({
  isOpen,
  onClose,
  onCreateSuccess
}) => {
  const [code, setCode] = useState('');
  const [title, setTitle] = useState('');

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!code.trim() || !title.trim()) return;

    const newCourse = {
      id: Date.now(),
      code: code.trim().toUpperCase(),
      title: title.trim(),
      count: 0,
      collection: `course_${code.trim().toLowerCase().replace(/[^a-z0-9]/g, '_')}`
    };

    onCreateSuccess(newCourse);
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
      <div className="modal-card" style={{ maxWidth: '460px' }}>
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
            Tạo Môn Học Mới
          </h2>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
            Tự động cấp mã ghi danh và khởi tạo phân vùng vector ChromaDB độc lập
          </p>
        </div>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div>
            <label className="form-label">Mã Môn Học *</label>
            <input
              type="text"
              className="form-input font-mono"
              placeholder="Ví dụ: CMU-SE 450"
              value={code}
              onChange={(e) => setCode(e.target.value.toUpperCase())}
              required
              autoFocus
            />
          </div>

          <div>
            <label className="form-label">Tên Môn Học *</label>
            <input
              type="text"
              className="form-input"
              placeholder="Ví dụ: Đồ án Kỹ thuật phần mềm 1 (Capstone 1)"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            disabled={!code.trim() || !title.trim()}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '10px' }}
          >
            <BookPlus size={15} />
            <span>Tạo Môn Học & Kích Hoạt Phân Vùng Vector</span>
          </button>
        </form>
      </div>
    </div>
  );
};
