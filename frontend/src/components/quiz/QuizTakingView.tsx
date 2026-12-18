import React from 'react';
import {
  CheckCircle2,
  ArrowRight,
  ArrowLeft,
  Flag,
  Clock,
  AlertTriangle,
  LayoutGrid,
} from 'lucide-react';
import {
  OPTION_LETTERS,
  formatDuration,
  type ActiveQuestion,
  type ActiveQuiz,
  type OptionLetter,
} from './types';

interface QuizTakingViewProps {
  activeQuiz: ActiveQuiz;
  selectedAnswers: Record<number, OptionLetter>;
  flaggedIds: Set<number>;
  currentIdx: number;
  setCurrentIdx: React.Dispatch<React.SetStateAction<number>>;
  displayMode: 'single' | 'all';
  setDisplayMode: React.Dispatch<React.SetStateAction<'single' | 'all'>>;
  elapsedSeconds: number;
  showConfirmSubmitModal: boolean;
  setShowConfirmSubmitModal: React.Dispatch<React.SetStateAction<boolean>>;
  isSubmitting: boolean;
  errorMsg: string | null;
  onSelectOption: (questionId: number, letter: OptionLetter) => void;
  onToggleFlag: (questionId: number) => void;
  onRequestSubmit: () => void;
  onConfirmSubmit: () => void;
  onAbortQuiz: () => void;
}

export const QuizTakingView: React.FC<QuizTakingViewProps> = ({
  activeQuiz,
  selectedAnswers,
  flaggedIds,
  currentIdx,
  setCurrentIdx,
  displayMode,
  setDisplayMode,
  elapsedSeconds,
  showConfirmSubmitModal,
  setShowConfirmSubmitModal,
  isSubmitting,
  errorMsg,
  onSelectOption,
  onToggleFlag,
  onRequestSubmit,
  onConfirmSubmit,
  onAbortQuiz,
}) => {
  const totalQ = activeQuiz.questions.length;
  const answeredCount = activeQuiz.questions.filter((q) => Boolean(selectedAnswers[q.id])).length;
  const unansweredCount = totalQ - answeredCount;
  const progressPct = Math.round((answeredCount / Math.max(1, totalQ)) * 100);
  const currentQuestion = activeQuiz.questions[currentIdx] || activeQuiz.questions[0];

  const renderQuestionCard = (q: ActiveQuestion, idx: number) => {
    const chosen = selectedAnswers[q.id];
    const isFlagged = flaggedIds.has(q.id);

    return (
      <div
        key={q.id}
        id={`quiz-q-${idx}`}
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: `1.5px solid ${isFlagged ? 'var(--guardrail-border)' : 'var(--border-color)'}`,
          borderRadius: '12px',
          padding: '22px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px'
        }}
      >
        {/* Question Top Bar */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
            <span className="font-mono" style={{
              fontSize: '12px',
              fontWeight: 700,
              color: 'var(--primary)',
              backgroundColor: 'var(--primary-subtle)',
              padding: '3px 9px',
              borderRadius: '6px'
            }}>
              CÂU {idx + 1} / {totalQ}
            </span>
            <span style={{
              fontSize: '12px',
              color: 'var(--text-muted)',
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)',
              padding: '2px 8px',
              borderRadius: '6px'
            }}>
              Chủ đề: {q.topic}
            </span>
          </div>

          <button
            type="button"
            onClick={() => onToggleFlag(q.id)}
            className="btn-academic btn-outline"
            style={{
              padding: '4px 10px',
              fontSize: '12px',
              borderColor: isFlagged ? 'var(--guardrail-border)' : 'var(--border-color)',
              backgroundColor: isFlagged ? 'var(--guardrail-bg)' : 'transparent',
              color: isFlagged ? 'var(--guardrail-text)' : 'var(--text-muted)'
            }}
          >
            <Flag size={13} />
            <span>{isFlagged ? 'Đã gắn cờ xem lại' : 'Xem lại sau'}</span>
          </button>
        </div>

        {/* Question Stem */}
        <h3 style={{ fontSize: '15.5px', fontWeight: 600, color: 'var(--text-main)', margin: 0, lineHeight: 1.55 }}>
          {q.question_text}
        </h3>

        {/* 4 Options A, B, C, D */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {q.options.map((optText, oIdx) => {
            const letter = OPTION_LETTERS[oIdx];
            const isSelected = chosen === letter;
            return (
              <button
                key={letter}
                type="button"
                onClick={() => onSelectOption(q.id, letter)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  padding: '12px 14px',
                  borderRadius: '10px',
                  border: `1.5px solid ${isSelected ? 'var(--primary)' : 'var(--border-color)'}`,
                  backgroundColor: isSelected ? 'var(--primary-subtle)' : 'var(--bg-main)',
                  color: 'var(--text-main)',
                  textAlign: 'left',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease'
                }}
              >
                <span className="font-mono" style={{
                  width: '26px',
                  height: '26px',
                  borderRadius: '50%',
                  border: `1.5px solid ${isSelected ? 'var(--primary)' : 'var(--border-strong)'}`,
                  backgroundColor: isSelected ? 'var(--primary)' : 'transparent',
                  color: isSelected ? 'var(--primary-text)' : 'var(--text-muted)',
                  fontSize: '12px',
                  fontWeight: 700,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0
                }}>
                  {letter}
                </span>
                <span style={{ fontSize: '14px', lineHeight: 1.5, flex: 1 }}>{optText}</span>
              </button>
            );
          })}
        </div>
      </div>
    );
  };

  return (
    <div className="ws-page-scroll">
      <div style={{ maxWidth: '1120px', margin: '0 auto', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {/* Sticky Top Exam Bar */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          padding: '14px 20px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '12px'
        }}>
          <div>
            <h2 style={{ fontSize: '15.5px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
              {activeQuiz.title}
            </h2>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginTop: '4px', fontSize: '12.5px', color: 'var(--text-muted)' }}>
              <span>Đã trả lời: <strong>{answeredCount}/{totalQ} câu</strong> ({progressPct}%)</span>
              {flaggedIds.size > 0 && (
                <span style={{ color: 'var(--guardrail-text)', fontWeight: 600 }}>
                  • Đang gắn cờ: {flaggedIds.size} câu
                </span>
              )}
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
            {/* Timer */}
            <div className="font-mono" style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              padding: '6px 12px',
              borderRadius: '8px',
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)',
              fontSize: '13.5px',
              fontWeight: 700,
              color: 'var(--primary)'
            }}>
              <Clock size={15} />
              <span>{formatDuration(elapsedSeconds)}</span>
            </div>

            {/* View Mode Switch */}
            <button
              type="button"
              onClick={() => setDisplayMode(displayMode === 'single' ? 'all' : 'single')}
              className="btn-academic btn-outline"
              style={{ padding: '6px 12px', fontSize: '12.5px' }}
            >
              <LayoutGrid size={14} />
              <span>{displayMode === 'single' ? 'Xem toàn bộ câu' : 'Chế độ từng câu'}</span>
            </button>

            {/* Submit Button */}
            <button
              type="button"
              disabled={isSubmitting}
              onClick={onRequestSubmit}
              className="btn-academic btn-primary"
              style={{ padding: '7px 16px', fontSize: '13px' }}
            >
              <span>{isSubmitting ? 'Đang chấm điểm...' : 'Nộp bài'}</span>
              <ArrowRight size={15} />
            </button>
          </div>
        </div>

        {/* Progress Bar */}
        <div style={{ height: '6px', backgroundColor: 'var(--border-color)', borderRadius: '9999px', overflow: 'hidden' }}>
          <div style={{ height: '100%', width: `${progressPct}%`, backgroundColor: 'var(--primary)', transition: 'width 0.25s ease' }} />
        </div>

        {errorMsg && (
          <div style={{
            padding: '10px 14px',
            borderRadius: '8px',
            backgroundColor: 'var(--danger-bg)',
            border: '1px solid var(--danger-border)',
            color: 'var(--danger-text)',
            fontSize: '13px'
          }}>
            {errorMsg}
          </div>
        )}

        {/* Main 2-Column Exam Workspace: Questions + Navigator Grid 1-30 */}
        <div className="quiz-taking-layout">
          {/* Left: Question Area */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {displayMode === 'single' ? (
              <>
                {renderQuestionCard(currentQuestion, currentIdx)}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
                  <button
                    type="button"
                    disabled={currentIdx === 0}
                    onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                    className="btn-academic btn-outline"
                    style={{ opacity: currentIdx === 0 ? 0.5 : 1 }}
                  >
                    <ArrowLeft size={15} />
                    <span>Câu trước</span>
                  </button>

                  {currentIdx < totalQ - 1 ? (
                    <button
                      type="button"
                      onClick={() => setCurrentIdx((i) => Math.min(totalQ - 1, i + 1))}
                      className="btn-academic btn-primary"
                    >
                      <span>Câu tiếp theo</span>
                      <ArrowRight size={15} />
                    </button>
                  ) : (
                    <button
                      type="button"
                      disabled={isSubmitting}
                      onClick={onRequestSubmit}
                      className="btn-academic btn-primary"
                    >
                      <span>Hoàn thành & Nộp bài</span>
                      <CheckCircle2 size={15} />
                    </button>
                  )}
                </div>
              </>
            ) : (
              activeQuiz.questions.map((q, idx) => renderQuestionCard(q, idx))
            )}
          </div>

          {/* Right: Question Navigator Grid (1-30) */}
          <div
            className="quiz-nav-panel"
            style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              padding: '16px',
              position: 'sticky',
              top: '0'
            }}
          >
            <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--text-main)', marginBottom: '10px' }}>
              Bảng điều hướng câu hỏi (1–{totalQ})
            </div>

            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(5, 1fr)',
              gap: '6px',
              marginBottom: '14px'
            }}>
              {activeQuiz.questions.map((q, idx) => {
                const isAnswered = Boolean(selectedAnswers[q.id]);
                const isCurrent = displayMode === 'single' && currentIdx === idx;
                const isFlagged = flaggedIds.has(q.id);

                let bg = 'var(--bg-main)';
                let border = 'var(--border-color)';
                let color = 'var(--text-muted)';

                if (isFlagged) {
                  bg = 'var(--guardrail-bg)';
                  border = 'var(--guardrail-border)';
                  color = 'var(--guardrail-text)';
                } else if (isAnswered) {
                  bg = 'var(--primary-subtle)';
                  border = 'var(--citation-border)';
                  color = 'var(--primary)';
                }
                if (isCurrent) {
                  border = 'var(--primary)';
                }

                return (
                  <button
                    key={q.id}
                    type="button"
                    onClick={() => {
                      setCurrentIdx(idx);
                      if (displayMode === 'all') {
                        document.getElementById(`quiz-q-${idx}`)?.scrollIntoView({ behavior: 'smooth' });
                      }
                    }}
                    className="font-mono"
                    style={{
                      height: '36px',
                      borderRadius: '6px',
                      border: `${isCurrent ? '2px' : '1px'} solid ${border}`,
                      backgroundColor: bg,
                      color,
                      fontSize: '12px',
                      fontWeight: isCurrent || isAnswered ? 700 : 500,
                      cursor: 'pointer',
                      position: 'relative'
                    }}
                    title={`Câu ${idx + 1}: ${isAnswered ? `Đã chọn ${selectedAnswers[q.id]}` : 'Chưa trả lời'}${isFlagged ? ' (Đang gắn cờ)' : ''}`}
                  >
                    {idx + 1}
                    {isFlagged && (
                      <span style={{
                        position: 'absolute',
                        top: '2px',
                        right: '3px',
                        width: '5px',
                        height: '5px',
                        borderRadius: '50%',
                        backgroundColor: 'var(--guardrail-text)'
                      }} />
                    )}
                  </button>
                );
              })}
            </div>

            {/* Legend */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '11.5px', color: 'var(--text-muted)', borderTop: '1px solid var(--border-color)', paddingTop: '10px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '3px', backgroundColor: 'var(--primary-subtle)', border: '1px solid var(--citation-border)' }} />
                <span>Đã trả lời ({answeredCount})</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '3px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)' }} />
                <span>Chưa làm ({unansweredCount})</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span style={{ width: '12px', height: '12px', borderRadius: '3px', backgroundColor: 'var(--guardrail-bg)', border: '1px solid var(--guardrail-border)' }} />
                <span>Xem lại sau ({flaggedIds.size})</span>
              </div>
            </div>

            <button
              type="button"
              onClick={onAbortQuiz}
              className="btn-academic btn-subtle"
              style={{ width: '100%', marginTop: '12px', fontSize: '12px' }}
            >
              Thoát đề thi
            </button>
          </div>
        </div>
      </div>

      {/* Unanswered Questions Confirmation Modal */}
      {showConfirmSubmitModal && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="modal-card" style={{ maxWidth: '460px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px', color: 'var(--guardrail-text)' }}>
              <AlertTriangle size={22} />
              <h3 style={{ fontSize: '17px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                Xác nhận nộp bài khi còn câu bỏ trống?
              </h3>
            </div>
            <p style={{ fontSize: '13.5px', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '12px' }}>
              Bạn hiện còn <strong style={{ color: 'var(--danger-text)' }}>{unansweredCount} / {totalQ} câu hỏi chưa chọn đáp án</strong>. Các câu bỏ trống sẽ được tính là 0 điểm và đưa vào danh sách chủ đề cần ôn tập lại.
            </p>
            {flaggedIds.size > 0 && (
              <p style={{ fontSize: '12.5px', color: 'var(--guardrail-text)', marginBottom: '12px' }}>
                Lưu ý: Bạn đang gắn cờ {flaggedIds.size} câu cần xem lại.
              </p>
            )}
            <div style={{ display: 'flex', justifyContent: 'flex-end', flexWrap: 'wrap', gap: '10px', marginTop: '18px' }}>
              <button
                type="button"
                onClick={() => setShowConfirmSubmitModal(false)}
                className="btn-academic btn-outline"
              >
                Quay lại làm tiếp
              </button>
              <button
                type="button"
                disabled={isSubmitting}
                onClick={onConfirmSubmit}
                className="btn-academic btn-primary"
              >
                Vẫn nộp bài & Chấm điểm
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
