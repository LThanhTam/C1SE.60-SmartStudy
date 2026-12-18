import React, { useState, useEffect } from 'react';
import {
  Search,
  Copy,
  Check,
  GraduationCap,
  RefreshCw,
  Edit3,
  Trash2,
  BookPlus,
  UserMinus,
  Save,
  X
} from 'lucide-react';
import {
  SEMESTER_TERMS,
  getAcademicYears,
  parseSemesterString,
  formatSemesterString,
  type SemesterTerm,
} from '../utils/semester';

export interface StudentItem {
  id: string;
  mssv: string;
  name: string;
  email: string;
  role: string;
  date: string;
  status: string;
}

export interface CourseSummaryItem {
  id: number;
  code: string;
  title: string;
  count?: number;
  enrollmentCode?: string;
  semester?: string;
}

interface StudentsViewProps {
  courseId?: number;
  courseCode: string;
  courseTitle?: string;
  courseDescription?: string;
  courseSemester?: string;
  enrollmentCode?: string;
  courses?: CourseSummaryItem[];
  onSelectCourse?: (course: CourseSummaryItem) => void;
  students: StudentItem[];
  onOpenCreateCourse?: () => void;
  onUpdateCourse?: (data: { title?: string; description?: string; semester?: string }) => Promise<void>;
  onRegenerateCode?: () => Promise<void>;
  onDeleteCourse?: () => Promise<void>;
  onRemoveStudent?: (studentId: string, studentName: string) => Promise<void>;
}

export const StudentsView: React.FC<StudentsViewProps> = ({
  courseId,
  courseCode,
  courseTitle = '',
  courseDescription = '',
  courseSemester = 'Học kỳ 1 - 2026',
  enrollmentCode = 'SS450A',
  courses = [],
  onSelectCourse,
  students,
  onOpenCreateCourse,
  onUpdateCourse,
  onRegenerateCode,
  onDeleteCourse,
  onRemoveStudent,
}) => {
  const [search, setSearch] = useState('');
  const [copiedCode, setCopiedCode] = useState(false);
  const [copiedCourseId, setCopiedCourseId] = useState<number | null>(null);
  const [isEditingCourse, setIsEditingCourse] = useState(false);
  const initialSemester = parseSemesterString(courseSemester);
  const [editTitle, setEditTitle] = useState(courseTitle);
  const [editDesc, setEditDesc] = useState(courseDescription);
  const [editYear, setEditYear] = useState<number>(initialSemester.year);
  const [editTerm, setEditTerm] = useState<SemesterTerm>(initialSemester.term);
  const [isSavingCourse, setIsSavingCourse] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);

  useEffect(() => {
    setEditTitle(courseTitle);
    setEditDesc(courseDescription);
    const parsed = parseSemesterString(courseSemester);
    setEditYear(parsed.year);
    setEditTerm(parsed.term);
    setIsEditingCourse(false);
  }, [courseCode, courseTitle, courseDescription, courseSemester]);

  const filtered = students.filter(
    (s) =>
      s.name.toLowerCase().includes(search.toLowerCase()) ||
      s.email.toLowerCase().includes(search.toLowerCase()) ||
      s.mssv.includes(search)
  );

  const handleCopyCode = () => {
    navigator.clipboard.writeText(enrollmentCode);
    setCopiedCode(true);
    setTimeout(() => setCopiedCode(false), 2000);
  };

  const handleCopyCourseRowCode = (id: number, code: string) => {
    navigator.clipboard.writeText(code);
    setCopiedCourseId(id);
    setTimeout(() => setCopiedCourseId((prev) => (prev === id ? null : prev)), 2000);
  };

  const handleSaveCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!onUpdateCourse || !editTitle.trim()) return;
    setIsSavingCourse(true);
    try {
      await onUpdateCourse({
        title: editTitle.trim(),
        description: editDesc.trim(),
        semester: formatSemesterString(editTerm, editYear),
      });
      setIsEditingCourse(false);
    } finally {
      setIsSavingCourse(false);
    }
  };

  const handleRegen = async () => {
    if (!onRegenerateCode) return;
    setIsRegenerating(true);
    try {
      await onRegenerateCode();
    } finally {
      setIsRegenerating(false);
    }
  };

  return (
    <div className="ws-page-scroll">
      <div className="chat-container-max" style={{ maxWidth: '1240px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
          gap: '14px'
        }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
              <div style={{
                width: '28px',
                height: '28px',
                borderRadius: '6px',
                backgroundColor: 'var(--primary-subtle)',
                color: 'var(--primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <GraduationCap size={16} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Quản Lý Môn Học & Sinh Viên ({courseCode})
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              {courseTitle ? `${courseTitle} • ` : ''}
              {courseSemester ? `${courseSemester} • ` : ''}
              Tổng số <strong>{students.length}</strong> sinh viên đã tham gia lớp học
            </p>
          </div>

          {/* Course Controls & Enrollment Code */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <div style={{
              display: 'flex',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '8px',
              padding: '6px 12px',
              borderRadius: '8px',
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)'
            }}>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Mã ghi danh:</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '14px', fontWeight: 700, color: 'var(--primary)' }}>
                {enrollmentCode}
              </span>
              <button
                type="button"
                onClick={handleCopyCode}
                className="btn-academic btn-outline"
                style={{ padding: '3px 9px', fontSize: '11.5px', height: '26px' }}
                title="Sao chép mã ghi danh"
              >
                {copiedCode ? <Check size={12} /> : <Copy size={12} />}
                <span>{copiedCode ? 'Đã chép' : 'Sao chép mã'}</span>
              </button>
              {onRegenerateCode && (
                <button
                  type="button"
                  onClick={handleRegen}
                  disabled={isRegenerating}
                  className="btn-academic btn-outline"
                  style={{ padding: '3px 8px', fontSize: '11px', height: '24px' }}
                  title="Tạo mã ghi danh mới"
                >
                  <RefreshCw size={11} className={isRegenerating ? 'animate-spin' : ''} />
                  <span>Đổi mã</span>
                </button>
              )}
            </div>

            {onOpenCreateCourse && (
              <button
                type="button"
                onClick={onOpenCreateCourse}
                className="btn-academic btn-primary"
                style={{ padding: '6px 12px', fontSize: '12.5px' }}
              >
                <BookPlus size={14} />
                <span>+ Tạo môn</span>
              </button>
            )}

            {onUpdateCourse && (
              <button
                type="button"
                onClick={() => setIsEditingCourse((v) => !v)}
                className="btn-academic btn-outline"
                style={{ padding: '6px 10px', fontSize: '12.5px' }}
                title="Chỉnh sửa thông tin môn học"
              >
                <Edit3 size={13} />
                <span>Sửa môn</span>
              </button>
            )}

            {onDeleteCourse && (
              <button
                type="button"
                onClick={() => {
                  if (confirm(`Xác nhận xóa vĩnh viễn môn học ${courseCode} cùng toàn bộ tài liệu và dữ liệu vector?`)) {
                    onDeleteCourse();
                  }
                }}
                className="btn-academic btn-outline"
                style={{ padding: '6px 10px', fontSize: '12.5px', color: 'var(--danger-text)' }}
                title="Xóa môn học"
              >
                <Trash2 size={13} />
              </button>
            )}
          </div>
        </div>

        {/* Inline Edit Course Panel */}
        {isEditingCourse && onUpdateCourse && (
          <form
            onSubmit={handleSaveCourse}
            style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              padding: '18px 20px',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px'
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <strong style={{ fontSize: '14px', color: 'var(--text-main)' }}>
                Chỉnh Sửa Thông Tin Môn Học ({courseCode})
              </strong>
              <button
                type="button"
                onClick={() => setIsEditingCourse(false)}
                className="btn-academic btn-subtle"
                style={{ width: '28px', height: '28px', padding: 0 }}
              >
                <X size={14} />
              </button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '12px' }}>
              <div>
                <label className="form-label">Tên môn học *</label>
                <input
                  type="text"
                  className="form-input"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  required
                />
              </div>
              <div>
                <label className="form-label">Năm học &amp; Học kỳ</label>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.2fr', gap: '8px' }}>
                  <select
                    aria-label="Chọn năm học"
                    className="form-input"
                    value={editYear}
                    onChange={(e) => setEditYear(Number(e.target.value))}
                  >
                    {getAcademicYears(editYear).map((y) => (
                      <option key={y} value={y}>
                        Năm {y}
                      </option>
                    ))}
                  </select>
                  <select
                    aria-label="Chọn học kỳ"
                    className="form-input"
                    value={editTerm}
                    onChange={(e) => setEditTerm(e.target.value as SemesterTerm)}
                  >
                    {SEMESTER_TERMS.map((term) => (
                      <option key={term} value={term}>
                        {term}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            </div>
            <div>
              <label className="form-label">Mô tả môn học</label>
              <input
                type="text"
                className="form-input"
                value={editDesc}
                onChange={(e) => setEditDesc(e.target.value)}
              />
            </div>
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
              <button
                type="button"
                onClick={() => setIsEditingCourse(false)}
                className="btn-academic btn-outline"
                style={{ fontSize: '12.5px' }}
              >
                Hủy
              </button>
              <button
                type="submit"
                disabled={isSavingCourse}
                className="btn-academic btn-primary"
                style={{ fontSize: '12.5px' }}
              >
                <Save size={13} />
                <span>{isSavingCourse ? 'Đang lưu...' : 'Lưu thay đổi'}</span>
              </button>
            </div>
          </form>
        )}

        {/* Courses & 6-Char Enrollment Codes Overview */}
        {courses.length > 0 && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            padding: '16px 20px',
            display: 'flex',
            flexDirection: 'column',
            gap: '12px',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
              <span style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)' }}>
                Danh sách Môn học &amp; Mã ghi danh 6 ký tự ({courses.length})
              </span>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Gửi mã 6 ký tự cho sinh viên để ghi danh vào đúng lớp học
              </span>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 240px), 1fr))', gap: '10px' }}>
              {courses.map((c) => {
                const isActive = c.id === courseId || c.code === courseCode;
                const codeStr = c.enrollmentCode || '—';
                const isCopied = copiedCourseId === c.id;
                return (
                  <div
                    key={c.id}
                    style={{
                      padding: '12px 14px',
                      borderRadius: '10px',
                      border: `1.5px solid ${isActive ? 'var(--primary)' : 'var(--border-color)'}`,
                      backgroundColor: isActive ? 'var(--primary-subtle)' : 'var(--bg-main)',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '8px',
                    }}
                  >
                    <div
                      onClick={() => onSelectCourse && onSelectCourse(c)}
                      style={{ cursor: onSelectCourse ? 'pointer' : 'default' }}
                    >
                      <div style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--primary)' }}>
                        {c.code}
                      </div>
                      <div style={{ fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)', marginTop: '2px' }}>
                        {c.title}
                      </div>
                      {c.semester && (
                        <div style={{ fontSize: '11.5px', color: 'var(--text-muted)', marginTop: '2px' }}>
                          {c.semester}
                        </div>
                      )}
                    </div>

                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: '8px',
                      paddingTop: '6px',
                      borderTop: '1px solid var(--border-subtle)',
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                        <span style={{ fontSize: '11.5px', color: 'var(--text-muted)' }}>Mã ghi danh:</span>
                        <span style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '13.5px',
                          fontWeight: 700,
                          color: 'var(--primary)',
                          letterSpacing: '0.04em',
                          padding: '2px 7px',
                          borderRadius: '5px',
                          backgroundColor: 'var(--bg-surface)',
                          border: '1px solid var(--citation-border)',
                        }}>
                          {codeStr}
                        </span>
                      </div>

                      {c.enrollmentCode && (
                        <button
                          type="button"
                          onClick={() => handleCopyCourseRowCode(c.id, codeStr)}
                          className="btn-academic btn-outline"
                          style={{ padding: '4px 9px', fontSize: '11.5px', height: '26px' }}
                        >
                          {isCopied ? <Check size={12} /> : <Copy size={12} />}
                          <span>{isCopied ? 'Đã sao chép' : 'Sao chép mã'}</span>
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Search Bar */}
        <div style={{ position: 'relative' }}>
          <Search size={15} style={{ position: 'absolute', left: '12px', top: '11px', color: 'var(--text-dim)' }} />
          <input
            type="text"
            className="form-input"
            style={{ paddingLeft: '36px' }}
            placeholder="Tìm sinh viên theo họ tên, email hoặc MSSV..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        {/* Students Table */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          overflow: 'hidden'
        }}>
          {filtered.length === 0 ? (
            <div style={{ padding: '32px 20px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13.5px' }}>
              Chưa có sinh viên nào ghi danh vào môn học này.
            </div>
          ) : (
            <div className="ws-table-scroll">
              <table style={{ width: '100%', minWidth: '880px', borderCollapse: 'collapse', fontSize: '13px' }}>
                <thead>
                  <tr style={{
                    borderBottom: '1px solid var(--border-color)',
                    backgroundColor: 'var(--bg-main)',
                    textAlign: 'left'
                  }}>
                    <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>MSSV</th>
                    <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>HỌ VÀ TÊN</th>
                    <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>EMAIL TRƯỜNG</th>
                    <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>VAI TRÒ</th>
                    <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>NGÀY GHI DANH</th>
                    <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>TRẠNG THÁI</th>
                    {onRemoveStudent && (
                      <th style={{ padding: '13px 16px', color: 'var(--text-muted)', fontWeight: 600, textAlign: 'right', whiteSpace: 'nowrap' }}>THAO TÁC</th>
                    )}
                  </tr>
                </thead>
                <tbody>
                  {filtered.map((s) => (
                    <tr key={s.id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                      <td style={{ padding: '13px 16px', fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--primary)', whiteSpace: 'nowrap' }}>
                        {s.mssv}
                      </td>
                      <td style={{ padding: '13px 16px', fontWeight: 500, color: 'var(--text-main)', whiteSpace: 'nowrap', minWidth: '180px' }}>
                        {s.name}
                      </td>
                      <td style={{ padding: '13px 16px', color: 'var(--text-muted)', whiteSpace: 'nowrap' }}>
                        {s.email}
                      </td>
                      <td style={{ padding: '13px 16px', color: 'var(--text-dim)', whiteSpace: 'nowrap' }}>
                        {s.role}
                      </td>
                      <td style={{ padding: '13px 16px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', fontSize: '12px', whiteSpace: 'nowrap' }}>
                        {s.date}
                      </td>
                      <td style={{ padding: '13px 16px', whiteSpace: 'nowrap' }}>
                        <span style={{ color: 'var(--success-text)', fontSize: '12px', fontWeight: 500 }}>
                          ● {s.status}
                        </span>
                      </td>
                      {onRemoveStudent && (
                        <td style={{ padding: '13px 16px', textAlign: 'right', whiteSpace: 'nowrap' }}>
                          <button
                            type="button"
                            onClick={() => {
                              if (confirm(`Xóa sinh viên "${s.name}" khỏi môn học ${courseCode}?`)) {
                                onRemoveStudent(s.id, s.name);
                              }
                            }}
                            className="btn-academic btn-outline"
                            style={{ padding: '5px 10px', fontSize: '12px', color: 'var(--danger-text)' }}
                            title="Xóa sinh viên khỏi lớp"
                          >
                            <UserMinus size={13} />
                          </button>
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
