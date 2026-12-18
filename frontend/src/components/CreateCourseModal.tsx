import React, { useState } from 'react';
import { X, BookPlus, AlertCircle } from 'lucide-react';
import { courseApi } from '../services/api';
import {
  DEFAULT_ACADEMIC_YEAR,
  DEFAULT_SEMESTER_TERM,
  SEMESTER_TERMS,
  formatSemesterString,
  getAcademicYears,
  type SemesterTerm,
} from '../utils/semester';

interface CreateCourseModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateSuccess: (course: {
    id: number;
    code: string;
    title: string;
    count: number;
    collection: string;
    enrollmentCode?: string;
    semester?: string;
  }) => void;
}

export const CreateCourseModal: React.FC<CreateCourseModalProps> = ({
  isOpen,
  onClose,
  onCreateSuccess
}) => {
  const [code, setCode] = useState('');
  const [title, setTitle] = useState('');
  const [semesterYear, setSemesterYear] = useState<number>(DEFAULT_ACADEMIC_YEAR);
  const [semesterTerm, setSemesterTerm] = useState<SemesterTerm>(DEFAULT_SEMESTER_TERM);
  const [description, setDescription] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!code.trim() || !title.trim()) return;
    setErrorMsg(null);
    setIsSubmitting(true);

    const formattedSemester = formatSemesterString(semesterTerm, semesterYear);

    try {
      const created = await courseApi.createCourse({
        course_code: code.trim().toUpperCase(),
        title: title.trim(),
        description: description.trim() || undefined,
        semester: formattedSemester,
      });

      const newCourse = {
        id: created.id,
        code: created.course_code,
        title: created.title,
        count: 0,
        collection: `course_${created.id}`,
        enrollmentCode: created.enrollment_code,
        semester: created.semester || formattedSemester,
      };

      onCreateSuccess(newCourse);
      setCode('');
      setTitle('');
      setSemesterYear(DEFAULT_ACADEMIC_YEAR);
      setSemesterTerm(DEFAULT_SEMESTER_TERM);
      setDescription('');
      onClose();
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể tạo môn học mới.');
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

          <div>
            <label className="form-label">Năm học &amp; Học kỳ</label>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.2fr', gap: '10px' }}>
              <select
                aria-label="Chọn năm học"
                className="form-input"
                value={semesterYear}
                onChange={(e) => setSemesterYear(Number(e.target.value))}
              >
                {getAcademicYears(semesterYear).map((y) => (
                  <option key={y} value={y}>
                    Năm {y}
                  </option>
                ))}
              </select>
              <select
                aria-label="Chọn học kỳ"
                className="form-input"
                value={semesterTerm}
                onChange={(e) => setSemesterTerm(e.target.value as SemesterTerm)}
              >
                {SEMESTER_TERMS.map((term) => (
                  <option key={term} value={term}>
                    {term}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="form-label">Mô Tả Môn Học</label>
            <input
              type="text"
              className="form-input"
              placeholder="Mô tả ngắn nội dung học phần..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>

          <button
            type="submit"
            disabled={!code.trim() || !title.trim() || isSubmitting}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '10px' }}
          >
            <BookPlus size={15} />
            <span>{isSubmitting ? 'Đang khởi tạo...' : 'Tạo Môn Học & Kích Hoạt Phân Vùng Vector'}</span>
          </button>
        </form>
      </div>
    </div>
  );
};
