import React from 'react';
import {
  RotateCcw,
  Sparkles,
  CheckCircle2,
  XCircle,
  Award,
  BookOpen,
  MessageSquare,
  Target,
  Filter,
} from 'lucide-react';
import {
  OPTION_LETTERS,
  formatDuration,
  type ActiveQuiz,
  type GradedAttemptResult,
} from './types';

interface QuizResultViewProps {
  courseCode: string;
  isLecturerOrAdmin: boolean;
  activeQuiz: ActiveQuiz | null;
  quizResult: GradedAttemptResult;
  reviewFilter: 'all' | 'wrong' | 'correct';
  setReviewFilter: React.Dispatch<React.SetStateAction<'all' | 'wrong' | 'correct'>>;
  onRetakeQuiz: (quiz: ActiveQuiz) => void;
  onBackToSetup: () => void;
  onOpenSourceExcerpt: (item: {
    source_doc_name: string;
    source_document_id?: number;
    source_page_number: number;
    source_snippet?: string;
    explanation?: string;
    question_index?: number;
  }) => void;
  onAskAssistant?: (promptText: string) => void;
}

export const QuizResultView: React.FC<QuizResultViewProps> = ({
  courseCode,
  isLecturerOrAdmin,
  activeQuiz,
  quizResult,
  reviewFilter,
  setReviewFilter,
  onRetakeQuiz,
  onBackToSetup,
  onOpenSourceExcerpt,
  onAskAssistant,
}) => {
  const filteredResults = quizResult.results.filter((r) => {
    if (reviewFilter === 'wrong') return !r.is_correct;
    if (reviewFilter === 'correct') return r.is_correct;
    return true;
  });

  const isGood = quizResult.score_scale_10 >= 7.0;

  return (
    <div className="ws-page-scroll">
      <div className="chat-container-max" style={{ maxWidth: '940px', display: 'flex', flexDirection: 'column', gap: '22px' }}>
        {/* AREA 1: SCORE OVERVIEW */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: `1.5px solid ${isGood ? 'var(--success-border)' : 'var(--guardrail-border)'}`,
          borderRadius: '14px',
          padding: '24px',
          display: 'flex',
          flexDirection: 'column',
          gap: '18px'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
              <div style={{
                width: '52px',
                height: '52px',
                borderRadius: '12px',
                backgroundColor: isGood ? 'var(--success-bg)' : 'var(--guardrail-bg)',
                color: isGood ? 'var(--success-text)' : 'var(--guardrail-text)',
                border: `1px solid ${isGood ? 'var(--success-border)' : 'var(--guardrail-border)'}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Award size={28} />
              </div>
              <div>
                <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  {quizResult.quiz_title || `Kết quả bài kiểm tra môn ${courseCode}`}
                </div>
                <div style={{ display: 'flex', alignItems: 'baseline', flexWrap: 'wrap', gap: '10px', marginTop: '2px' }}>
                  <span className="font-mono" style={{ fontSize: '28px', fontWeight: 800, color: 'var(--primary)' }}>
                    {quizResult.score_scale_10.toFixed(1)} / 10
                  </span>
                  <span style={{
                    fontSize: '12.5px',
                    fontWeight: 700,
                    padding: '3px 10px',
                    borderRadius: '9999px',
                    backgroundColor: isGood ? 'var(--success-bg)' : 'var(--guardrail-bg)',
                    color: isGood ? 'var(--success-text)' : 'var(--guardrail-text)',
                    border: `1px solid ${isGood ? 'var(--success-border)' : 'var(--guardrail-border)'}`
                  }}>
                    Xếp loại: {quizResult.grade_label} ({quizResult.percentage}%)
                  </span>
                </div>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              {activeQuiz && (
                <button
                  type="button"
                  onClick={() => onRetakeQuiz(activeQuiz)}
                  className="btn-academic btn-outline"
                >
                  <RotateCcw size={14} />
                  <span>Làm lại đề này</span>
                </button>
              )}
              <button
                type="button"
                onClick={onBackToSetup}
                className="btn-academic btn-primary"
              >
                <Sparkles size={14} />
                <span>{isLecturerOrAdmin ? 'Quay lại Quản lý bài kiểm tra' : 'Tạo đề 20–30 câu mới'}</span>
              </button>
            </div>
          </div>

          {/* 4 Quantitative Stat Pills */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 140px), 1fr))', gap: '12px' }}>
            <div style={{ padding: '12px 14px', borderRadius: '10px', backgroundColor: 'var(--success-bg)', border: '1px solid var(--success-border)' }}>
              <div style={{ fontSize: '11.5px', color: 'var(--success-text)', fontWeight: 600 }}>Số câu trả lời đúng</div>
              <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: 'var(--success-text)' }}>
                {quizResult.correct_count} / {quizResult.total_questions}
              </div>
            </div>
            <div style={{ padding: '12px 14px', borderRadius: '10px', backgroundColor: 'var(--danger-bg)', border: '1px solid var(--danger-border)' }}>
              <div style={{ fontSize: '11.5px', color: 'var(--danger-text)', fontWeight: 600 }}>Số câu làm sai</div>
              <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: 'var(--danger-text)' }}>
                {quizResult.wrong_count} câu
              </div>
            </div>
            <div style={{ padding: '12px 14px', borderRadius: '10px', backgroundColor: 'var(--guardrail-bg)', border: '1px solid var(--guardrail-border)' }}>
              <div style={{ fontSize: '11.5px', color: 'var(--guardrail-text)', fontWeight: 600 }}>Số câu bỏ trống</div>
              <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: 'var(--guardrail-text)' }}>
                {quizResult.unanswered_count} câu
              </div>
            </div>
            <div style={{ padding: '12px 14px', borderRadius: '10px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)' }}>
              <div style={{ fontSize: '11.5px', color: 'var(--text-muted)', fontWeight: 600 }}>Thời gian hoàn thành</div>
              <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: 'var(--text-main)' }}>
                {formatDuration(quizResult.duration_seconds)}
              </div>
            </div>
          </div>
        </div>

        {/* AREA 2: PERSONALIZED STUDY RECOMMENDATIONS (StudyAdvisorService) */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '14px',
          padding: '24px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Target size={20} style={{ color: 'var(--primary)' }} />
            <h3 style={{ fontSize: '16.5px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
              Lời Khuyên Ôn Tập Cá Nhân Hóa Theo Từng Phần Môn Học
            </h3>
          </div>

          <div style={{
            padding: '14px 16px',
            borderRadius: '10px',
            backgroundColor: 'var(--primary-subtle)',
            border: '1px solid var(--citation-border)',
            fontSize: '13.5px',
            lineHeight: 1.6,
            color: 'var(--text-main)'
          }}>
            {quizResult.study_advice.overall_summary}
          </div>

          {/* Weak Topics Ranked Cards */}
          {quizResult.study_advice.weak_topics.length > 0 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--text-main)' }}>
                Các phần kiến thức cần ưu tiên đọc lại ({quizResult.study_advice.weak_topics.length} chủ đề):
              </div>

              {quizResult.study_advice.weak_topics.map((wt, idx) => {
                const isHigh = wt.priority === 'Cao';
                return (
                  <div
                    key={idx}
                    style={{
                      padding: '16px',
                      borderRadius: '10px',
                      backgroundColor: 'var(--bg-main)',
                      border: `1px solid ${isHigh ? 'var(--danger-border)' : 'var(--guardrail-border)'}`,
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '10px'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '8px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                        <span style={{
                          fontSize: '11px',
                          fontWeight: 700,
                          padding: '2px 8px',
                          borderRadius: '9999px',
                          backgroundColor: isHigh ? 'var(--danger-bg)' : 'var(--guardrail-bg)',
                          color: isHigh ? 'var(--danger-text)' : 'var(--guardrail-text)',
                          border: `1px solid ${isHigh ? 'var(--danger-border)' : 'var(--guardrail-border)'}`
                        }}>
                          Ưu tiên {wt.priority}
                        </span>
                        <strong style={{ fontSize: '14.5px', color: 'var(--text-main)' }}>
                          {wt.topic}
                        </strong>
                      </div>

                      <span className="font-mono" style={{
                        fontSize: '12px',
                        fontWeight: 700,
                        color: 'var(--danger-text)',
                        backgroundColor: 'var(--danger-bg)',
                        padding: '2px 8px',
                        borderRadius: '6px'
                      }}>
                        {wt.error_ratio_text}
                      </span>
                    </div>

                    {/* Specific Document & Page Badges */}
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                      {wt.documents_and_pages.map((refStr, rIdx) => (
                        <span
                          key={rIdx}
                          className="citation-badge"
                          style={{ margin: 0, cursor: 'default' }}
                        >
                          <BookOpen size={12} />
                          <span>{refStr}</span>
                        </span>
                      ))}
                    </div>

                    <div style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: 1.55 }}>
                      <strong style={{ color: 'var(--text-main)' }}>Hướng dẫn ôn tập: </strong>
                      {wt.action_tip}
                    </div>

                    {onAskAssistant && (
                      <div>
                        <button
                          type="button"
                          onClick={() => onAskAssistant(wt.suggested_prompt)}
                          className="btn-academic btn-outline"
                          style={{ padding: '6px 12px', fontSize: '12.5px', color: 'var(--primary)', borderColor: 'var(--citation-border)' }}
                        >
                          <MessageSquare size={14} />
                          <span>Hỏi trợ lý AI về phần này</span>
                        </button>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}

          {/* Next Action Steps */}
          {quizResult.study_advice.next_steps.length > 0 && (
            <div style={{
              padding: '14px 16px',
              borderRadius: '10px',
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)'
            }}>
              <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--text-main)', marginBottom: '8px' }}>
                Lộ trình hành động tiếp theo:
              </div>
              <ul style={{ paddingLeft: '18px', margin: 0, display: 'flex', flexDirection: 'column', gap: '6px', fontSize: '13px', color: 'var(--text-muted)' }}>
                {quizResult.study_advice.next_steps.map((step, sIdx) => (
                  <li key={sIdx}>{step}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* AREA 3: DETAILED QUESTION-BY-QUESTION REVIEW */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '10px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Filter size={16} style={{ color: 'var(--primary)' }} />
              <h3 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                Chi Tiết Từng Câu Hỏi & Đối Chiếu Nguồn Bài Giảng
              </h3>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
              {([
                { key: 'all', label: `Tất cả (${quizResult.total_questions})` },
                { key: 'wrong', label: `Câu sai / Bỏ trống (${quizResult.wrong_count + quizResult.unanswered_count})` },
                { key: 'correct', label: `Câu đúng (${quizResult.correct_count})` },
              ] as const).map((tab) => (
                <button
                  key={tab.key}
                  type="button"
                  onClick={() => setReviewFilter(tab.key)}
                  className={`btn-academic ${reviewFilter === tab.key ? 'btn-primary' : 'btn-outline'}`}
                  style={{ padding: '5px 12px', fontSize: '12px' }}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>

          {filteredResults.map((r) => (
            <div
              key={r.question_id}
              style={{
                backgroundColor: 'var(--bg-surface)',
                border: `1px solid ${r.is_correct ? 'var(--success-border)' : 'var(--danger-border)'}`,
                borderRadius: '12px',
                padding: '20px',
                display: 'flex',
                flexDirection: 'column',
                gap: '12px'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                  <span className="font-mono" style={{
                    fontSize: '12px',
                    fontWeight: 700,
                    padding: '2px 8px',
                    borderRadius: '5px',
                    backgroundColor: r.is_correct ? 'var(--success-bg)' : 'var(--danger-bg)',
                    color: r.is_correct ? 'var(--success-text)' : 'var(--danger-text)'
                  }}>
                    Câu {r.question_index} • {r.is_correct ? 'ĐÚNG' : r.is_unanswered ? 'BỎ TRỐNG' : 'SAI'}
                  </span>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                    Chủ đề: <strong>{r.topic}</strong>
                  </span>
                </div>

                <button
                  type="button"
                  onClick={() => onOpenSourceExcerpt(r)}
                  className="citation-badge"
                  style={{ margin: 0 }}
                  title="Bấm để mở trích đoạn gốc từ bài giảng PDF"
                >
                  <BookOpen size={12} />
                  <span>{r.source_doc_name} • Trang {r.source_page_number}</span>
                </button>
              </div>

              <h4 style={{ fontSize: '14.5px', fontWeight: 600, color: 'var(--text-main)', margin: 0, lineHeight: 1.5 }}>
                {r.question_text}
              </h4>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {r.options.map((opt, oIdx) => {
                  const letter = OPTION_LETTERS[oIdx];
                  const isCorrectOpt = letter === r.correct_option;
                  const isUserOpt = letter === r.selected_option;

                  let bg = 'var(--bg-main)';
                  let border = 'var(--border-color)';
                  let textCol = 'var(--text-main)';

                  if (isCorrectOpt) {
                    bg = 'var(--success-bg)';
                    border = 'var(--success-border)';
                    textCol = 'var(--success-text)';
                  } else if (isUserOpt && !isCorrectOpt) {
                    bg = 'var(--danger-bg)';
                    border = 'var(--danger-border)';
                    textCol = 'var(--danger-text)';
                  }

                  return (
                    <div
                      key={letter}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '10px',
                        padding: '9px 12px',
                        borderRadius: '8px',
                        backgroundColor: bg,
                        border: `1px solid ${border}`,
                        color: textCol,
                        fontSize: '13.5px'
                      }}
                    >
                      <strong className="font-mono">{letter}.</strong>
                      <span style={{ flex: 1 }}>{opt}</span>
                      {isCorrectOpt && <CheckCircle2 size={16} style={{ color: 'var(--success-text)', flexShrink: 0 }} />}
                      {isUserOpt && !isCorrectOpt && <XCircle size={16} style={{ color: 'var(--danger-text)', flexShrink: 0 }} />}
                    </div>
                  );
                })}
              </div>

              <div style={{
                padding: '12px 14px',
                borderRadius: '8px',
                backgroundColor: 'var(--code-bg)',
                border: '1px solid var(--code-border)',
                fontSize: '13px',
                color: 'var(--text-muted)',
                lineHeight: 1.55
              }}>
                <div style={{ marginBottom: '4px', color: 'var(--text-main)', fontWeight: 600 }}>
                  Bạn chọn: {r.selected_option ? `Đáp án ${r.selected_option}` : 'Chưa chọn (Bỏ trống)'} • Đáp án đúng: {r.correct_option}
                </div>
                <div>{r.explanation}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
