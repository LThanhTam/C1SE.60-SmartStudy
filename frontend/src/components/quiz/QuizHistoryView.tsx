import React from 'react';
import { History, Sparkles, AlertTriangle } from 'lucide-react';
import { formatDuration } from './types';

interface QuizHistoryViewProps {
  courseCode: string;
  attemptHistory: any[];
  errorMsg: string | null;
  onStartNewQuiz: () => void;
  onViewPastAttempt: (attemptId: string) => void;
}

export const QuizHistoryView: React.FC<QuizHistoryViewProps> = ({
  courseCode,
  attemptHistory,
  errorMsg,
  onStartNewQuiz,
  onViewPastAttempt,
}) => {
  return (
    <div className="ws-page-scroll">
      <div className="chat-container-max" style={{ maxWidth: '920px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <div
          className="ws-surface-header"
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '12px'
          }}
        >
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
              <History size={18} style={{ color: 'var(--primary)' }} />
              <h2 style={{ fontSize: '18px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                Lịch Sử Làm Bài Trắc Nghiệm ({courseCode})
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Xem lại điểm số, đáp án giải thích chi tiết và lời khuyên ôn tập theo từng lượt thi
            </p>
          </div>
          <button
            type="button"
            onClick={onStartNewQuiz}
            className="btn-academic btn-primary"
            style={{ fontSize: '13px', padding: '8px 14px' }}
          >
            <Sparkles size={14} />
            <span>Tạo Đề Ôn Tập Mới</span>
          </button>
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

        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          padding: '18px'
        }}>
          {attemptHistory.length === 0 ? (
            <div style={{ padding: '28px 16px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13.5px' }}>
              Bạn chưa hoàn thành lượt làm bài nào trong môn học {courseCode}. Hãy bấm "Tạo Đề Ôn Tập Mới" để bắt đầu!
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {attemptHistory.map((att: any) => {
                const score10 = att.score_scale_10 ?? ((att.score / Math.max(1, att.total_questions)) * 10);
                return (
                  <div
                    key={att.id}
                    onClick={() => onViewPastAttempt(att.id)}
                    style={{
                      padding: '12px 14px',
                      borderRadius: '10px',
                      backgroundColor: 'var(--bg-main)',
                      border: '1px solid var(--border-color)',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      cursor: 'pointer',
                      gap: '12px'
                    }}
                  >
                    <div style={{ minWidth: 0, flex: 1 }}>
                      <div style={{ fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {att.quiz_title}
                      </div>
                      <div style={{ fontSize: '12px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', marginTop: '2px' }}>
                        {new Date(att.completed_at).toLocaleString('vi-VN')} • Thời gian: {formatDuration(att.duration_seconds || 0)}
                        {att.grade_label ? ` • ${att.grade_label}` : ''}
                      </div>
                    </div>
                    <div style={{ textAlign: 'right', flexShrink: 0 }}>
                      <div className="font-mono" style={{ fontSize: '15px', fontWeight: 700, color: 'var(--primary)' }}>
                        {score10.toFixed(1)}/10
                      </div>
                      <div style={{ fontSize: '11.5px', color: 'var(--text-muted)' }}>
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
    </div>
  );
};
