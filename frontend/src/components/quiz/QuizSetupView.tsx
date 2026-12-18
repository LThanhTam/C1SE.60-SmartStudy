import React from 'react';
import {
  HelpCircle,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  FileText,
  History,
  ListChecks,
  Loader2,
  Trash2,
  Edit3,
  Eye,
  Users,
  Save,
  X,
} from 'lucide-react';
import {
  formatDuration,
  type DifficultyOption,
  type IndexedDocOption,
} from './types';

interface QuizSetupViewProps {
  courseCode: string;
  isLecturerOrAdmin: boolean;
  errorMsg: string | null;
  successMsg: string | null;
  onDismissSuccess: () => void;
  quizTitle: string;
  setQuizTitle: React.Dispatch<React.SetStateAction<string>>;
  quizDescription: string;
  setQuizDescription: React.Dispatch<React.SetStateAction<string>>;
  numQuestions: number;
  setNumQuestions: React.Dispatch<React.SetStateAction<number>>;
  difficulty: DifficultyOption;
  setDifficulty: React.Dispatch<React.SetStateAction<DifficultyOption>>;
  indexedDocs: IndexedDocOption[];
  selectedDocIds: Set<number>;
  onToggleAllDocs: () => void;
  onToggleDocSelection: (docId: number) => void;
  isGenerating: boolean;
  genProgressPct: number;
  genStageText: string;
  onGeneratePracticeQuiz: () => void;
  savedQuizzes: any[];
  attemptHistory: any[];
  editingQuizId: number | null;
  setEditingQuizId: React.Dispatch<React.SetStateAction<number | null>>;
  editQuizTitle: string;
  setEditQuizTitle: React.Dispatch<React.SetStateAction<string>>;
  editQuizDesc: string;
  setEditQuizDesc: React.Dispatch<React.SetStateAction<string>>;
  isSavingQuizEdit: boolean;
  onStartEditQuiz: (qz: any) => void;
  onSaveQuizEdit: (quizId: number) => void;
  selectedAttemptsQuizId: number | 'all';
  setSelectedAttemptsQuizId: React.Dispatch<React.SetStateAction<number | 'all'>>;
  onLoadExistingQuiz: (quizId: number) => void;
  onDeleteSavedQuiz: (quizId: number, title: string) => void;
  onViewPastAttempt: (attemptId: string) => void;
}

export const QuizSetupView: React.FC<QuizSetupViewProps> = ({
  courseCode,
  isLecturerOrAdmin,
  errorMsg,
  successMsg,
  onDismissSuccess,
  quizTitle,
  setQuizTitle,
  quizDescription,
  setQuizDescription,
  numQuestions,
  setNumQuestions,
  difficulty,
  setDifficulty,
  indexedDocs,
  selectedDocIds,
  onToggleAllDocs,
  onToggleDocSelection,
  isGenerating,
  genProgressPct,
  genStageText,
  onGeneratePracticeQuiz,
  savedQuizzes,
  attemptHistory,
  editingQuizId,
  setEditingQuizId,
  editQuizTitle,
  setEditQuizTitle,
  editQuizDesc,
  setEditQuizDesc,
  isSavingQuizEdit,
  onStartEditQuiz,
  onSaveQuizEdit,
  selectedAttemptsQuizId,
  setSelectedAttemptsQuizId,
  onLoadExistingQuiz,
  onDeleteSavedQuiz,
  onViewPastAttempt,
}) => {
  const assignedQuizzes = savedQuizzes.filter((q) => Boolean(q.is_assigned));
  const personalQuizzes = savedQuizzes.filter((q) => !q.is_assigned);
  const filteredLecturerAttempts =
    selectedAttemptsQuizId === 'all'
      ? attemptHistory
      : attemptHistory.filter((att) => att.quiz_id === selectedAttemptsQuizId);

  return (
    <div className="ws-page-scroll">
      <div className="chat-container-max" style={{ maxWidth: '920px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Top Banner */}
        <div
          className="ws-surface-header"
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '14px'
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
              <div style={{
                width: '30px',
                height: '30px',
                borderRadius: '8px',
                backgroundColor: 'var(--primary-subtle)',
                color: 'var(--primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <HelpCircle size={17} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                {isLecturerOrAdmin
                  ? `Quản Lý Bài Kiểm Tra Của Giảng Viên (${courseCode})`
                  : 'Kiểm Tra Trắc Nghiệm AI & Tư Vấn Ôn Tập Cá Nhân Hóa'}
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              {isLecturerOrAdmin
                ? 'Chỉ hiển thị và quản lý các bài kiểm tra do bạn tạo & phát hành cho toàn bộ sinh viên trong lớp (không bao gồm bài tự luyện cá nhân của sinh viên).'
                : (
                  <>
                    Môn học: <strong>{courseCode}</strong> • Biên soạn đề chuẩn 20–30 câu theo đợt, tự động chấm điểm thang 10 và chỉ rõ trang bài giảng cần ôn lại
                  </>
                )}
            </p>
          </div>
        </div>

        {errorMsg && (
          <div style={{
            padding: '12px 16px',
            borderRadius: '8px',
            backgroundColor: 'var(--danger-bg)',
            border: '1px solid var(--danger-border)',
            color: 'var(--danger-text)',
            fontSize: '13px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <AlertTriangle size={16} />
            <span>{errorMsg}</span>
          </div>
        )}

        {successMsg && (
          <div style={{
            padding: '12px 16px',
            borderRadius: '8px',
            backgroundColor: 'var(--success-bg)',
            border: '1px solid var(--success-border)',
            color: 'var(--success-text)',
            fontSize: '13px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '8px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <CheckCircle2 size={16} style={{ flexShrink: 0 }} />
              <span>{successMsg}</span>
            </div>
            <button
              type="button"
              onClick={onDismissSuccess}
              className="btn-academic btn-subtle"
              style={{ width: '24px', height: '24px', padding: 0 }}
              aria-label="Đóng thông báo"
            >
              <X size={13} />
            </button>
          </div>
        )}

        {/* Configuration Card */}
        <div
          className="ws-panel-card"
          style={{
            padding: '24px',
            display: 'flex',
            flexDirection: 'column',
            gap: '22px'
          }}
        >
          {isLecturerOrAdmin && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 240px), 1fr))', gap: '12px' }}>
              <div>
                <label className="form-label" htmlFor="lecturer-quiz-title">
                  Tên bài kiểm tra cho lớp
                </label>
                <input
                  id="lecturer-quiz-title"
                  type="text"
                  className="form-input"
                  placeholder="Ví dụ: Kiểm tra giữa kỳ - Chương 1 & 2 (để trống để tự đặt tên)"
                  value={quizTitle}
                  onChange={(e) => setQuizTitle(e.target.value)}
                  maxLength={255}
                />
              </div>
              <div>
                <label className="form-label" htmlFor="lecturer-quiz-desc">
                  Hướng dẫn / Mô tả cho sinh viên
                </label>
                <input
                  id="lecturer-quiz-desc"
                  type="text"
                  className="form-input"
                  placeholder="Ghi chú phạm vi kiến thức hoặc thời hạn hoàn thành..."
                  value={quizDescription}
                  onChange={(e) => setQuizDescription(e.target.value)}
                />
              </div>
            </div>
          )}

          {/* 1. Number of questions (20 - 30) */}
          <div>
            <label style={{ display: 'block', fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)', marginBottom: '10px' }}>
              1. Chọn quy mô đề kiểm tra (20 – 30 câu hỏi):
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, minmax(0, 1fr))', gap: '10px', marginBottom: '10px' }}>
              {[20, 25, 30].map((count) => {
                const active = numQuestions === count;
                return (
                  <button
                    key={count}
                    type="button"
                    onClick={() => setNumQuestions(count)}
                    className={`ws-choice-card ${active ? 'is-active' : ''}`}
                    style={{ textAlign: 'center' }}
                  >
                    <div className="font-mono" style={{ fontSize: '18px', fontWeight: 700 }}>{count} câu</div>
                    <div style={{ fontSize: '11.5px', color: 'var(--text-muted)', marginTop: '2px' }}>
                      {count === 20 ? 'Tiêu chuẩn (2 đợt AI)' : count === 25 ? 'Mở rộng (3 đợt AI)' : 'Toàn diện (3 đợt AI)'}
                    </div>
                  </button>
                );
              })}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', fontSize: '12.5px', color: 'var(--text-muted)' }}>
              <span>Tuỳ chỉnh chính xác:</span>
              <input
                type="range"
                min={20}
                max={30}
                step={1}
                value={numQuestions}
                onChange={(e) => setNumQuestions(Number(e.target.value))}
                style={{ flex: 1, cursor: 'pointer' }}
              />
              <span className="font-mono" style={{ fontWeight: 700, color: 'var(--primary)' }}>{numQuestions} câu</span>
            </div>
          </div>

          {/* 2. Difficulty Level */}
          <div>
            <label style={{ display: 'block', fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)', marginBottom: '10px' }}>
              2. Mức độ phân hóa câu hỏi:
            </label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 170px), 1fr))', gap: '10px' }}>
              {([
                { key: 'mixed', label: 'Hỗn hợp (Mixed)', desc: 'Cân bằng Nhận biết - Thông hiểu - Vận dụng' },
                { key: 'easy', label: 'Cơ bản (Easy)', desc: 'Nắm vững khái niệm & định nghĩa cốt lõi' },
                { key: 'medium', label: 'Trung bình (Medium)', desc: 'Hiểu bản chất, vai trò & quy trình' },
                { key: 'hard', label: 'Nâng cao (Hard)', desc: 'Phân tích tình huống & câu hỏi ngoại lệ' },
              ] as const).map((item) => {
                const active = difficulty === item.key;
                return (
                  <button
                    key={item.key}
                    type="button"
                    onClick={() => setDifficulty(item.key)}
                    className={`ws-choice-card ${active ? 'is-active' : ''}`}
                    style={{ textAlign: 'left' }}
                  >
                    <div style={{ fontSize: '13px', fontWeight: 600 }}>{item.label}</div>
                    <div style={{ fontSize: '11.5px', color: 'var(--text-muted)', marginTop: '3px', lineHeight: 1.4 }}>
                      {item.desc}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* 3. Source Documents Selection */}
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px', marginBottom: '10px' }}>
              <label style={{ fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)' }}>
                3. Tài liệu PDF dùng làm nguồn biên soạn đề ({selectedDocIds.size}/{indexedDocs.length} đã chọn):
              </label>
              {indexedDocs.length > 0 && (
                <button
                  type="button"
                  onClick={onToggleAllDocs}
                  style={{ background: 'none', border: 'none', color: 'var(--primary)', fontSize: '12px', fontWeight: 600, cursor: 'pointer' }}
                >
                  {selectedDocIds.size === indexedDocs.length ? 'Bỏ chọn tất cả' : 'Chọn tất cả'}
                </button>
              )}
            </div>

            {indexedDocs.length === 0 ? (
              <div style={{
                padding: '18px',
                borderRadius: '8px',
                backgroundColor: 'var(--guardrail-bg)',
                border: '1px solid var(--guardrail-border)',
                color: 'var(--guardrail-text)',
                fontSize: '13px'
              }}>
                Môn học hiện chưa có tài liệu PDF nào ở trạng thái <strong>Đã lập chỉ mục (INDEXED)</strong>. Vui lòng chuyển sang mục Giáo trình PDF (hoặc Bảng Nguồn) để tải bài giảng lên trước.
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {indexedDocs.map((doc) => {
                  const checked = selectedDocIds.has(doc.id);
                  return (
                    <label
                      key={doc.id}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        flexWrap: 'wrap',
                        gap: '8px',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: `1px solid ${checked ? 'var(--primary)' : 'var(--border-color)'}`,
                        backgroundColor: checked ? 'var(--bg-main)' : 'transparent',
                        cursor: 'pointer'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0, flex: '1 1 200px' }}>
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => onToggleDocSelection(doc.id)}
                          className="notebook-checkbox"
                          style={{ flexShrink: 0 }}
                        />
                        <FileText size={15} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                        <span style={{ fontSize: '13px', fontWeight: 500, color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                          {doc.file_name}
                        </span>
                      </div>
                      <span className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-muted)', flexShrink: 0 }}>
                        {doc.total_pages} trang • {doc.total_chunks} chunks
                      </span>
                    </label>
                  );
                })}
              </div>
            )}
          </div>

          {/* Batch Generation Progress Bar */}
          {isGenerating && (
            <div style={{
              padding: '14px 16px',
              borderRadius: '10px',
              backgroundColor: 'var(--primary-subtle)',
              border: '1px solid var(--citation-border)'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <Loader2 size={15} className="animate-spin" />
                  {genStageText}
                </span>
                <span className="font-mono" style={{ fontSize: '12px', fontWeight: 700, color: 'var(--primary)' }}>
                  {genProgressPct}%
                </span>
              </div>
              <div style={{ height: '6px', borderRadius: '9999px', backgroundColor: 'var(--border-color)', overflow: 'hidden' }}>
                <div style={{ height: '100%', width: `${genProgressPct}%`, backgroundColor: 'var(--primary)', transition: 'width 0.3s ease' }} />
              </div>
            </div>
          )}

          {/* Start Button */}
          <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
            <button
              type="button"
              disabled={isGenerating || selectedDocIds.size === 0}
              onClick={onGeneratePracticeQuiz}
              className="btn-academic btn-primary quiz-start-btn"
              style={{ padding: '11px 24px', fontSize: '14px', opacity: selectedDocIds.size === 0 ? 0.5 : 1 }}
            >
              <Sparkles size={16} />
              <span>
                {isGenerating
                  ? `Đang biên soạn ${numQuestions} câu hỏi...`
                  : isLecturerOrAdmin
                  ? `Tạo & Phát Hành Bài Kiểm Tra (${numQuestions} câu)`
                  : `Bắt Đầu Biên Soạn & Làm Đề ${numQuestions} Câu`}
              </span>
            </button>
          </div>
        </div>

        {isLecturerOrAdmin ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {/* Danh sách bài kiểm tra do Giảng viên tạo */}
            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              padding: '18px'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px', marginBottom: '12px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <ListChecks size={16} style={{ color: 'var(--primary)' }} />
                  <h3 style={{ fontSize: '14.5px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                    Danh sách bài kiểm tra do Giảng viên tạo ({savedQuizzes.length})
                  </h3>
                </div>
                <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                  Phát hành cho tất cả sinh viên trong lớp {courseCode}
                </span>
              </div>

              {savedQuizzes.length === 0 ? (
                <div style={{
                  padding: '24px 16px',
                  textAlign: 'center',
                  borderRadius: '8px',
                  backgroundColor: 'var(--bg-main)',
                  border: '1px dashed var(--border-color)',
                  color: 'var(--text-muted)',
                  fontSize: '13px'
                }}>
                  Bạn chưa tạo bài kiểm tra nào cho môn {courseCode}. Hãy chọn tài liệu PDF phía trên và bấm &ldquo;Tạo &amp; Phát Hành Bài Kiểm Tra&rdquo; để giao cho sinh viên.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  {savedQuizzes.map((qz: any) => {
                    const isEditing = editingQuizId === qz.id;
                    return (
                      <div
                        key={qz.id}
                        style={{
                          padding: '12px 14px',
                          borderRadius: '10px',
                          backgroundColor: 'var(--bg-main)',
                          border: '1px solid var(--border-color)',
                          display: 'flex',
                          flexDirection: 'column',
                          gap: '10px'
                        }}
                      >
                        {isEditing ? (
                          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 220px), 1fr))', gap: '10px' }}>
                              <div>
                                <label className="form-label">Tên bài kiểm tra *</label>
                                <input
                                  type="text"
                                  className="form-input"
                                  value={editQuizTitle}
                                  onChange={(e) => setEditQuizTitle(e.target.value)}
                                />
                              </div>
                              <div>
                                <label className="form-label">Mô tả / Hướng dẫn</label>
                                <input
                                  type="text"
                                  className="form-input"
                                  value={editQuizDesc}
                                  onChange={(e) => setEditQuizDesc(e.target.value)}
                                />
                              </div>
                            </div>
                            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px' }}>
                              <button
                                type="button"
                                onClick={() => setEditingQuizId(null)}
                                className="btn-academic btn-outline"
                                style={{ padding: '5px 10px', fontSize: '12px' }}
                              >
                                Hủy
                              </button>
                              <button
                                type="button"
                                disabled={isSavingQuizEdit}
                                onClick={() => onSaveQuizEdit(qz.id)}
                                className="btn-academic btn-primary"
                                style={{ padding: '5px 12px', fontSize: '12px' }}
                              >
                                <Save size={12} />
                                <span>{isSavingQuizEdit ? 'Đang lưu...' : 'Lưu'}</span>
                              </button>
                            </div>
                          </div>
                        ) : (
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
                            <div style={{ minWidth: 0, flex: 1 }}>
                              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                                <span style={{ fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)' }}>
                                  {qz.title}
                                </span>
                                <span style={{
                                  fontSize: '11px',
                                  fontWeight: 600,
                                  padding: '2px 8px',
                                  borderRadius: '999px',
                                  backgroundColor: 'var(--success-bg)',
                                  border: '1px solid var(--success-border)',
                                  color: 'var(--success-text)'
                                }}>
                                  Phát hành cho tất cả sinh viên
                                </span>
                              </div>
                              {qz.description && (
                                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '3px' }}>
                                  {qz.description}
                                </div>
                              )}
                              <div className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                                {qz.total_questions} câu • Mức độ: {qz.difficulty || 'mixed'} • {qz.attempts_count ?? 0} lượt sinh viên làm
                              </div>
                            </div>

                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexShrink: 0, flexWrap: 'wrap' }}>
                              <button
                                type="button"
                                onClick={() => onStartEditQuiz(qz)}
                                className="btn-academic btn-outline"
                                style={{ padding: '5px 10px', fontSize: '12px' }}
                              >
                                <Edit3 size={12} />
                                <span>Sửa</span>
                              </button>
                              <button
                                type="button"
                                onClick={() => setSelectedAttemptsQuizId(qz.id)}
                                className="btn-academic btn-outline"
                                style={{ padding: '5px 10px', fontSize: '12px' }}
                              >
                                <Users size={12} />
                                <span>Xem bài làm</span>
                              </button>
                              <button
                                type="button"
                                onClick={() => onLoadExistingQuiz(qz.id)}
                                className="btn-academic btn-outline"
                                style={{ padding: '5px 10px', fontSize: '12px' }}
                              >
                                <Eye size={12} />
                                <span>Làm thử</span>
                              </button>
                              <button
                                type="button"
                                onClick={() => onDeleteSavedQuiz(qz.id, qz.title)}
                                className="btn-academic btn-outline"
                                style={{ padding: '5px 8px', fontSize: '12px', color: 'var(--danger-text)' }}
                                title="Xóa bài kiểm tra"
                              >
                                <Trash2 size={13} />
                              </button>
                            </div>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Kết quả làm bài của Sinh viên */}
            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              padding: '18px'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px', marginBottom: '12px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <History size={16} style={{ color: 'var(--primary)' }} />
                  <h3 style={{ fontSize: '14.5px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                    Kết quả làm bài của Sinh viên ({filteredLecturerAttempts.length})
                  </h3>
                </div>

                {savedQuizzes.length > 0 && (
                  <select
                    aria-label="Lọc kết quả theo bài kiểm tra"
                    className="form-input"
                    value={selectedAttemptsQuizId === 'all' ? 'all' : String(selectedAttemptsQuizId)}
                    onChange={(e) => {
                      const val = e.target.value;
                      setSelectedAttemptsQuizId(val === 'all' ? 'all' : Number(val));
                    }}
                    style={{ width: 'auto', minWidth: 'min(100%, 220px)', maxWidth: '100%', fontSize: '12.5px', padding: '5px 10px' }}
                  >
                    <option value="all">Tất cả bài kiểm tra của giảng viên</option>
                    {savedQuizzes.map((qz: any) => (
                      <option key={qz.id} value={String(qz.id)}>
                        {qz.title}
                      </option>
                    ))}
                  </select>
                )}
              </div>

              {filteredLecturerAttempts.length === 0 ? (
                <div style={{
                  padding: '22px 16px',
                  textAlign: 'center',
                  borderRadius: '8px',
                  backgroundColor: 'var(--bg-main)',
                  border: '1px dashed var(--border-color)',
                  color: 'var(--text-muted)',
                  fontSize: '13px'
                }}>
                  Chưa có sinh viên nào nộp bài cho bài kiểm tra đã chọn.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {filteredLecturerAttempts.map((att: any) => {
                    const score10 = att.score_scale_10 ?? ((att.score / Math.max(1, att.total_questions)) * 10);
                    return (
                      <div
                        key={att.id}
                        onClick={() => onViewPastAttempt(att.id)}
                        style={{
                          padding: '10px 12px',
                          borderRadius: '8px',
                          backgroundColor: 'var(--bg-main)',
                          border: '1px solid var(--border-color)',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          cursor: 'pointer',
                          gap: '12px'
                        }}
                      >
                        <div style={{ minWidth: 0 }}>
                          <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>
                            {att.student_name || 'Sinh viên'}
                            {(att.student_mssv || att.student_email) && (
                              <span className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-muted)', fontWeight: 500, marginLeft: '6px' }}>
                                ({att.student_mssv || att.student_email})
                              </span>
                            )}
                          </div>
                          <div style={{ fontSize: '12px', color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                            {att.quiz_title}
                          </div>
                          <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                            {new Date(att.completed_at).toLocaleString('vi-VN')} • Thời gian: {formatDuration(att.duration_seconds || 0)}
                          </div>
                        </div>
                        <div style={{ textAlign: 'right', flexShrink: 0 }}>
                          <div className="font-mono" style={{ fontSize: '13.5px', fontWeight: 700, color: 'var(--primary)' }}>
                            {score10.toFixed(1)}/10
                          </div>
                          <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                            {att.score}/{att.total_questions} câu đúng
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        ) : (
          (attemptHistory.length > 0 || savedQuizzes.length > 0) && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              {/* Bài kiểm tra của Giảng viên giao */}
              {assignedQuizzes.length > 0 && (
                <div style={{
                  backgroundColor: 'var(--bg-surface)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '12px',
                  padding: '18px'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                    <ListChecks size={16} style={{ color: 'var(--primary)' }} />
                    <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                      Bài kiểm tra của Giảng viên giao ({assignedQuizzes.length})
                    </h3>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {assignedQuizzes.map((qz: any) => (
                      <div
                        key={qz.id}
                        style={{
                          padding: '10px 12px',
                          borderRadius: '8px',
                          backgroundColor: 'var(--bg-main)',
                          border: '1px solid var(--border-color)',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          flexWrap: 'wrap',
                          gap: '10px'
                        }}
                      >
                        <div style={{ minWidth: 0, flex: '1 1 220px' }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                            <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>
                              {qz.title}
                            </span>
                            <span style={{
                              fontSize: '10.5px',
                              fontWeight: 600,
                              padding: '2px 7px',
                              borderRadius: '999px',
                              backgroundColor: 'var(--primary-subtle)',
                              border: '1px solid var(--citation-border)',
                              color: 'var(--primary)'
                            }}>
                              Đề của Giảng viên
                            </span>
                          </div>
                          {qz.description && (
                            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '2px' }}>
                              {qz.description}
                            </div>
                          )}
                          <div className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '2px' }}>
                            {qz.total_questions} câu • Mức độ: {qz.difficulty || 'mixed'}
                          </div>
                        </div>
                        <button
                          type="button"
                          onClick={() => onLoadExistingQuiz(qz.id)}
                          className="btn-academic btn-primary"
                          style={{ padding: '6px 12px', fontSize: '12px', flexShrink: 0 }}
                        >
                          Làm bài kiểm tra
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 300px), 1fr))', gap: '16px' }}>
                {/* Past Attempts */}
                {attemptHistory.length > 0 && (
                  <div style={{
                    backgroundColor: 'var(--bg-surface)',
                    border: '1px solid var(--border-color)',
                    borderRadius: '12px',
                    padding: '18px'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                      <History size={16} style={{ color: 'var(--primary)' }} />
                      <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                        Lịch sử các lần làm bài gần đây ({attemptHistory.length})
                      </h3>
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                      {attemptHistory.slice(0, 5).map((att: any) => (
                        <div
                          key={att.id}
                          onClick={() => onViewPastAttempt(att.id)}
                          style={{
                            padding: '10px 12px',
                            borderRadius: '8px',
                            backgroundColor: 'var(--bg-main)',
                            border: '1px solid var(--border-color)',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            cursor: 'pointer'
                          }}
                        >
                          <div style={{ minWidth: 0 }}>
                            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                              {att.quiz_title}
                            </div>
                            <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                              {new Date(att.completed_at).toLocaleString('vi-VN')} • {formatDuration(att.duration_seconds || 0)}
                            </div>
                          </div>
                          <div style={{ textAlign: 'right', flexShrink: 0, marginLeft: '10px' }}>
                            <div className="font-mono" style={{ fontSize: '13.5px', fontWeight: 700, color: 'var(--primary)' }}>
                              {(att.score_scale_10 ?? ((att.score / Math.max(1, att.total_questions)) * 10)).toFixed(1)}/10
                            </div>
                            <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                              {att.score}/{att.total_questions} câu
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Personal Self-Practice Quizzes */}
                {personalQuizzes.length > 0 && (
                  <div style={{
                    backgroundColor: 'var(--bg-surface)',
                    border: '1px solid var(--border-color)',
                    borderRadius: '12px',
                    padding: '18px'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                      <ListChecks size={16} style={{ color: 'var(--primary)' }} />
                      <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                        Đề tự ôn tập cá nhân của bạn ({personalQuizzes.length})
                      </h3>
                    </div>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                      {personalQuizzes.slice(0, 5).map((qz: any) => (
                        <div
                          key={qz.id}
                          style={{
                            padding: '10px 12px',
                            borderRadius: '8px',
                            backgroundColor: 'var(--bg-main)',
                            border: '1px solid var(--border-color)',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            gap: '10px'
                          }}
                        >
                          <div style={{ minWidth: 0 }}>
                            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                              {qz.title}
                            </div>
                            <div className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-dim)' }}>
                              {qz.total_questions} câu • Mức độ: {qz.difficulty || 'mixed'}
                            </div>
                          </div>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexShrink: 0 }}>
                            <button
                              type="button"
                              onClick={() => onLoadExistingQuiz(qz.id)}
                              className="btn-academic btn-outline"
                              style={{ padding: '5px 10px', fontSize: '12px' }}
                            >
                              Làm lại
                            </button>
                            <button
                              type="button"
                              onClick={() => onDeleteSavedQuiz(qz.id, qz.title)}
                              className="btn-academic btn-outline"
                              style={{ padding: '5px 8px', fontSize: '12px', color: 'var(--danger-text)' }}
                              title="Xóa đề tự luyện"
                            >
                              <Trash2 size={13} />
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )
        )}
      </div>
    </div>
  );
};
