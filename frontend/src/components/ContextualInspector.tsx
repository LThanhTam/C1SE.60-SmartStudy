import React, { useState } from 'react';
import {
  X,
  FileText,
  Copy,
  Check,
  Award,
  Sparkles,
  RefreshCw,
  CheckCircle2,
  XCircle,
  Eye
} from 'lucide-react';
import type { CitationData } from './CitationDrawer';
import type { SourceDocumentItem } from './SourcesPanel';
import { quizApi } from '../services/api';

export interface QuizQuestionItem {
  id: number;
  question_text: string;
  options: string[];
  correct_option_index: number;
  explanation: string;
  source_document: string;
  source_page: number;
}

interface ContextualInspectorProps {
  isOpen: boolean;
  onClose: () => void;
  activeTab: 'sources' | 'studio';
  onChangeTab: (tab: 'sources' | 'studio') => void;
  activeCitation: CitationData | null;
  selectedDocForDetails: SourceDocumentItem | null;
  allCitations?: CitationData[];
  onSelectCitation?: (c: CitationData) => void;
  onOpenFullCitation?: (c: CitationData) => void;
  selectedDocIds: Set<string>;
  documents: SourceDocumentItem[];
  courseCode: string;
  courseId?: number;
}

export const ContextualInspector: React.FC<ContextualInspectorProps> = ({
  isOpen,
  onClose,
  activeTab,
  onChangeTab,
  activeCitation,
  selectedDocForDetails,
  allCitations = [],
  onSelectCitation,
  onOpenFullCitation,
  selectedDocIds,
  documents,
  courseCode,
  courseId = 1
}) => {
  const [copiedSnippet, setCopiedSnippet] = useState(false);

  // Practice Quiz State (Server-side graded 20-question studio)
  const [isGeneratingQuiz, setIsGeneratingQuiz] = useState(false);
  const [activeStudioQuizId, setActiveStudioQuizId] = useState<number | null>(null);
  const [quizQuestions, setQuizQuestions] = useState<QuizQuestionItem[] | null>(null);
  const [userAnswers, setUserAnswers] = useState<Record<number, number>>({});
  const [studioResult, setStudioResult] = useState<any | null>(null);
  const [studioError, setStudioError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedSnippet(true);
    setTimeout(() => setCopiedSnippet(false), 2000);
  };

  const selectedDocsList = documents.filter((d) => selectedDocIds.has(d.id) && d.status === 'indexed');

  // Generate 20-Question Practice Quiz scoped strictly to selected documents
  const handleGenerateQuiz = async () => {
    if (selectedDocsList.length === 0) {
      setStudioError('Vui lòng chọn ít nhất 1 tài liệu đã lập chỉ mục ở Cột Trái trước khi tạo bài ôn tập.');
      return;
    }

    setStudioError(null);
    setIsGeneratingQuiz(true);
    setUserAnswers({});
    setStudioResult(null);

    try {
      const numericDocIds = selectedDocsList.map((d) => Number(d.id)).filter((n) => !isNaN(n));
      const res = await quizApi.generatePracticeQuiz({
        course_id: courseId || 1,
        selected_document_ids: numericDocIds,
        num_questions: 20,
        difficulty: 'mixed',
      });

      if (res && res.questions && res.questions.length > 0) {
        setActiveStudioQuizId(res.id);
        setQuizQuestions(
          res.questions.map((q: any) => ({
            id: q.id,
            question_text: q.question_text,
            options: q.options,
            correct_option_index: -1,
            explanation: '',
            source_document: q.source_doc_name || q.source_document || 'Tài liệu môn học',
            source_page: q.source_page_number || q.source_page || 1
          }))
        );
      }
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setStudioError(typeof detail === 'string' ? detail : 'Lỗi sinh đề thi ôn tập.');
    } finally {
      setIsGeneratingQuiz(false);
    }
  };

  const handleSelectAnswer = (qIndex: number, optIndex: number) => {
    if (studioResult) return;
    setUserAnswers((prev) => ({ ...prev, [qIndex]: optIndex }));
  };

  const handleSubmitQuiz = async () => {
    if (!activeStudioQuizId || !quizQuestions) return;
    setStudioError(null);
    try {
      const letters = ['A', 'B', 'C', 'D'] as const;
      const payload = quizQuestions.map((q, idx) => ({
        question_id: q.id,
        selected_option: userAnswers[idx] !== undefined ? letters[userAnswers[idx]] : null,
      }));
      const res = await quizApi.submitQuiz(activeStudioQuizId, payload, 0);
      setStudioResult(res);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setStudioError(typeof detail === 'string' ? detail : 'Không thể chấm điểm bài làm.');
    }
  };

  const isSubmitted = Boolean(studioResult);
  const totalQuestions = studioResult?.total_questions || quizQuestions?.length || 0;
  const correctCount = studioResult?.correct_count || 0;
  const scorePercent = studioResult ? Math.round(studioResult.percentage) : 0;

  return (
    <aside className="contextual-inspector-pane" aria-label="Trình xem nguồn và công cụ ôn tập">
      {/* Inspector Header with 2 Tabs */}
      <div style={{
        padding: '0 12px',
        borderBottom: '1px solid var(--border-color)',
        backgroundColor: 'var(--bg-surface)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        height: '46px'
      }}>
        {/* Tab Switcher */}
        <div style={{ display: 'flex', gap: '4px' }}>
          <button
            type="button"
            onClick={() => onChangeTab('sources')}
            style={{
              padding: '6px 12px',
              fontSize: '12.5px',
              fontWeight: activeTab === 'sources' ? 600 : 500,
              color: activeTab === 'sources' ? 'var(--primary)' : 'var(--text-muted)',
              borderBottom: activeTab === 'sources' ? '2px solid var(--primary)' : '2px solid transparent',
              background: 'none',
              borderLeft: 'none',
              borderRight: 'none',
              borderTop: 'none',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              transition: 'all 0.15s ease'
            }}
          >
            <FileText size={14} />
            <span>Nguồn trích dẫn</span>
          </button>

          <button
            type="button"
            onClick={() => onChangeTab('studio')}
            style={{
              padding: '6px 12px',
              fontSize: '12.5px',
              fontWeight: activeTab === 'studio' ? 600 : 500,
              color: activeTab === 'studio' ? 'var(--primary)' : 'var(--text-muted)',
              borderBottom: activeTab === 'studio' ? '2px solid var(--primary)' : '2px solid transparent',
              background: 'none',
              borderLeft: 'none',
              borderRight: 'none',
              borderTop: 'none',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              transition: 'all 0.15s ease'
            }}
          >
            <Sparkles size={14} />
            <span>Ôn tập (Studio)</span>
          </button>
        </div>

        {/* Close Button */}
        <button
          type="button"
          onClick={onClose}
          className="btn-academic btn-subtle"
          style={{ width: '28px', height: '28px', padding: 0 }}
          title="Thu gọn bảng chi tiết"
          aria-label="Đóng bảng chi tiết"
        >
          <X size={15} />
        </button>
      </div>

      {/* Tab 1: Source Inspector */}
      {activeTab === 'sources' && (
        <div style={{ flex: 1, overflowY: 'auto', padding: '16px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {activeCitation ? (
            <>
              {/* Citation Detail Card */}
              <div style={{
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '14px',
                boxShadow: 'var(--shadow-sm)'
              }}>
                <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '10px', marginBottom: '8px' }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ fontSize: '11px', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-dim)', fontWeight: 600 }}>
                      Tài liệu bài giảng
                    </div>
                    <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', marginTop: '2px', wordBreak: 'break-word' }}>
                      {activeCitation.doc}
                    </div>
                  </div>
                  <span
                    className="font-mono text-[12px] font-semibold px-2 py-0.5 rounded"
                    style={{
                      backgroundColor: 'var(--primary-subtle)',
                      color: 'var(--primary)',
                      border: '1px solid var(--citation-border)'
                    }}
                  >
                    Trang {activeCitation.page}
                  </span>
                </div>

                <div style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  paddingTop: '8px',
                  borderTop: '1px solid var(--border-subtle)',
                  fontSize: '11.5px',
                  color: 'var(--text-muted)'
                }}>
                  <span className="font-mono">Chunk: {activeCitation.chunkId}</span>
                  <span>•</span>
                  <span style={{ color: 'var(--primary)', fontWeight: 600 }} className="font-mono">
                    Cosine: {Math.round(activeCitation.cosine * 100)}%
                  </span>
                </div>

                {activeCitation.documentId && onOpenFullCitation && (
                  <button
                    type="button"
                    onClick={() => onOpenFullCitation(activeCitation)}
                    className="btn-academic btn-primary"
                    style={{ width: '100%', marginTop: '10px', padding: '6px 10px', fontSize: '12px' }}
                  >
                    <Eye size={13} />
                    <span>Mở trình xem trang PDF gốc (Trang {activeCitation.page})</span>
                  </button>
                )}
              </div>

              {/* Verbatim Snippet Box */}
              <div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                  <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>
                    Đoạn văn bản gốc (PageTrackedExtractor):
                  </span>
                  <button
                    type="button"
                    onClick={() => handleCopy(activeCitation.snippet)}
                    className="btn-academic btn-outline"
                    style={{ padding: '2px 8px', fontSize: '11.5px', height: '22px' }}
                    title="Sao chép đoạn trích dẫn"
                  >
                    {copiedSnippet ? (
                      <>
                        <Check size={11} style={{ color: 'var(--success-text)' }} />
                        <span style={{ color: 'var(--success-text)' }}>Đã sao chép</span>
                      </>
                    ) : (
                      <>
                        <Copy size={11} />
                        <span>Sao chép</span>
                      </>
                    )}
                  </button>
                </div>

                <div style={{
                  padding: '14px',
                  borderRadius: '8px',
                  backgroundColor: 'var(--bg-main)',
                  borderLeft: '3px solid var(--primary)',
                  borderTop: '1px solid var(--border-color)',
                  borderRight: '1px solid var(--border-color)',
                  borderBottom: '1px solid var(--border-color)',
                  fontSize: '13px',
                  lineHeight: '1.6',
                  color: 'var(--text-main)',
                  fontStyle: 'normal'
                }}>
                  "{activeCitation.snippet}"
                </div>
              </div>

              {/* All citations in active response */}
              {allCitations.length > 1 && (
                <div style={{ paddingTop: '10px', borderTop: '1px solid var(--border-color)' }}>
                  <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', display: 'block', marginBottom: '8px' }}>
                    Tất cả nguồn tham chiếu trong câu trả lời ({allCitations.length}):
                  </span>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                    {allCitations.map((c, idx) => {
                      const isCurrent = c.doc === activeCitation.doc && c.page === activeCitation.page;
                      return (
                        <button
                          key={idx}
                          type="button"
                          onClick={() => onSelectCitation && onSelectCitation(c)}
                          style={{
                            textAlign: 'left',
                            padding: '8px 10px',
                            borderRadius: '6px',
                            backgroundColor: isCurrent ? 'var(--primary-subtle)' : 'var(--bg-main)',
                            border: isCurrent ? '1px solid var(--primary)' : '1px solid var(--border-color)',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            gap: '8px',
                            transition: 'all 0.15s ease'
                          }}
                        >
                          <span style={{ fontSize: '12px', color: 'var(--text-main)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            [{idx + 1}] {c.doc}
                          </span>
                          <span className="font-mono text-[11px] font-medium" style={{ color: 'var(--primary)', flexShrink: 0 }}>
                            Trang {c.page}
                          </span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}
            </>
          ) : selectedDocForDetails ? (
            /* Selected Document Info */
            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div style={{
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '16px',
                boxShadow: 'var(--shadow-sm)'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                  <FileText size={18} style={{ color: 'var(--primary)' }} />
                  <h3 style={{ fontSize: '13.5px', fontWeight: 600, margin: 0, color: 'var(--text-main)', wordBreak: 'break-word' }}>
                    {selectedDocForDetails.filename}
                  </h3>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '10px', marginTop: '12px' }}>
                  <div style={{ padding: '8px 10px', backgroundColor: 'var(--bg-surface)', borderRadius: '6px' }}>
                    <span style={{ fontSize: '11px', color: 'var(--text-dim)', display: 'block' }}>Số trang</span>
                    <span className="font-mono text-[13px] font-semibold" style={{ color: 'var(--text-main)' }}>
                      {selectedDocForDetails.pages} trang
                    </span>
                  </div>
                  <div style={{ padding: '8px 10px', backgroundColor: 'var(--bg-surface)', borderRadius: '6px' }}>
                    <span style={{ fontSize: '11px', color: 'var(--text-dim)', display: 'block' }}>Vector Chunks</span>
                    <span className="font-mono text-[13px] font-semibold" style={{ color: 'var(--text-main)' }}>
                      {selectedDocForDetails.chunks} chunks
                    </span>
                  </div>
                </div>
              </div>

              <div style={{
                padding: '14px',
                borderRadius: '8px',
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                fontSize: '12.5px',
                color: 'var(--text-muted)',
                lineHeight: 1.6
              }}>
                <strong style={{ color: 'var(--text-main)', display: 'block', marginBottom: '4px' }}>
                  Tóm tắt bóc tách tài liệu:
                </strong>
                Tài liệu đã được bóc tách bởi `PageTrackedExtractor` (PyMuPDF) và làm sạch ký tự NFKC. Các đoạn văn bản đã được đánh chỉ mục trong ChromaDB theo không gian cosine của môn học `{courseCode}`.
              </div>
            </div>
          ) : (
            /* Empty Inspector State */
            <div style={{
              padding: '40px 16px',
              textAlign: 'center',
              color: 'var(--text-muted)',
              fontSize: '13px'
            }}>
              <FileText size={32} style={{ margin: '0 auto 12px', opacity: 0.4 }} />
              <p style={{ margin: 0, fontWeight: 500, color: 'var(--text-main)' }}>Chưa chọn trích dẫn nào</p>
              <p style={{ margin: '6px 0 0', fontSize: '12px', color: 'var(--text-dim)', lineHeight: 1.5 }}>
                Bấm vào các thẻ trích dẫn <strong>[1]</strong>, <strong>[2]</strong> trong câu trả lời hoặc bấm vào tài liệu ở Cột Trái để xem đoạn văn bản gốc.
              </p>
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Study Studio (Practice Quiz Generator) */}
      {activeTab === 'studio' && (
        <div style={{ flex: 1, overflowY: 'auto', padding: '16px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* Header Card */}
          <div style={{
            backgroundColor: 'var(--bg-main)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '14px',
            boxShadow: 'var(--shadow-sm)'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' }}>
              <Award size={18} style={{ color: 'var(--primary)' }} />
              <h3 style={{ fontSize: '13.5px', fontWeight: 600, margin: 0, color: 'var(--text-main)' }}>
                Tạo bài ôn tập trắc nghiệm (Practice Quiz)
              </h3>
            </div>
            <p style={{ fontSize: '12px', color: 'var(--text-muted)', margin: 0, lineHeight: 1.5 }}>
              Tự động sinh 20 câu hỏi trắc nghiệm bám sát <strong>{selectedDocsList.length} tài liệu</strong> đang được chọn ở Bảng Nguồn bên trái và chấm điểm trên Backend.
            </p>
            {studioError && (
              <div style={{ marginTop: '8px', fontSize: '11.5px', color: 'var(--danger-text)', backgroundColor: 'var(--danger-bg)', padding: '8px 10px', borderRadius: '6px', border: '1px solid var(--danger-border)' }}>
                {studioError}
              </div>
            )}

            <button
              type="button"
              disabled={isGeneratingQuiz || selectedDocIds.size === 0}
              onClick={handleGenerateQuiz}
              className="btn-academic btn-primary"
              style={{
                width: '100%',
                marginTop: '12px',
                padding: '8px 12px',
                fontSize: '12.5px',
                justifyContent: 'center',
                opacity: selectedDocIds.size === 0 ? 0.6 : 1
              }}
            >
              {isGeneratingQuiz ? (
                <>
                  <RefreshCw size={14} className="animate-spin" />
                  <span>Đang tổng hợp câu hỏi từ bài giảng...</span>
                </>
              ) : (
                <>
                  <Sparkles size={14} />
                  <span>{quizQuestions ? 'Tạo đề ôn tập mới' : 'Tạo bài trắc nghiệm ngay'}</span>
                </>
              )}
            </button>
          </div>

          {/* Quiz Question List */}
          {quizQuestions && quizQuestions.length > 0 && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              {quizQuestions.map((q, qIdx) => {
                const selectedOpt = userAnswers[qIdx];
                const gradedItem = studioResult?.results?.[qIdx];
                const rightIdx = gradedItem ? gradedItem.correct_answer : -1;
                const isCorrect = isSubmitted && Boolean(gradedItem?.is_correct);

                return (
                  <div
                    key={q.id}
                    style={{
                      backgroundColor: 'var(--bg-main)',
                      border: isSubmitted
                        ? isCorrect
                          ? '1px solid var(--success-border)'
                          : '1px solid var(--danger-border)'
                        : '1px solid var(--border-color)',
                      borderRadius: '10px',
                      padding: '14px',
                      boxShadow: 'var(--shadow-sm)'
                    }}
                  >
                    {/* Question Header */}
                    <div style={{ display: 'flex', alignItems: 'flex-start', gap: '8px', marginBottom: '10px' }}>
                      <span
                        className="font-mono text-[11px] font-bold px-1.5 py-0.5 rounded"
                        style={{
                          backgroundColor: 'var(--bg-surface)',
                          color: 'var(--text-muted)',
                          border: '1px solid var(--border-color)'
                        }}
                      >
                        Q{qIdx + 1}
                      </span>
                      <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', lineHeight: 1.4 }}>
                        {q.question_text}
                      </div>
                    </div>

                    {/* Options */}
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                      {q.options.map((opt, optIdx) => {
                        const isChosen = selectedOpt === optIdx;
                        const isRightAnswer = isSubmitted && optIdx === rightIdx;

                        let optBg = 'var(--bg-surface)';
                        let optBorder = 'var(--border-color)';
                        let optColor = 'var(--text-main)';

                        if (isSubmitted) {
                          if (isRightAnswer) {
                            optBg = 'var(--success-bg)';
                            optBorder = 'var(--success-border)';
                            optColor = 'var(--success-text)';
                          } else if (isChosen && !isRightAnswer) {
                            optBg = 'var(--danger-bg)';
                            optBorder = 'var(--danger-border)';
                            optColor = 'var(--danger-text)';
                          }
                        } else if (isChosen) {
                          optBg = 'var(--primary-subtle)';
                          optBorder = 'var(--primary)';
                          optColor = 'var(--primary)';
                        }

                        return (
                          <button
                            key={optIdx}
                            type="button"
                            disabled={isSubmitted}
                            onClick={() => handleSelectAnswer(qIdx, optIdx)}
                            style={{
                              textAlign: 'left',
                              padding: '8px 10px',
                              borderRadius: '6px',
                              backgroundColor: optBg,
                              border: `1px solid ${optBorder}`,
                              color: optColor,
                              fontSize: '12px',
                              lineHeight: 1.4,
                              cursor: isSubmitted ? 'default' : 'pointer',
                              display: 'flex',
                              alignItems: 'center',
                              gap: '8px',
                              transition: 'all 0.15s ease'
                            }}
                          >
                            <span className="font-mono font-semibold text-[11px]" style={{ opacity: 0.8 }}>
                              {String.fromCharCode(65 + optIdx)}.
                            </span>
                            <span style={{ flex: 1 }}>{opt}</span>
                            {isSubmitted && isRightAnswer && (
                              <CheckCircle2 size={14} style={{ color: 'var(--success-text)', flexShrink: 0 }} />
                            )}
                            {isSubmitted && isChosen && !isRightAnswer && (
                              <XCircle size={14} style={{ color: 'var(--danger-text)', flexShrink: 0 }} />
                            )}
                          </button>
                        );
                      })}
                    </div>

                    {/* Explanation & Citation (Shows after submit) */}
                    {isSubmitted && gradedItem && (
                      <div style={{
                        marginTop: '10px',
                        padding: '10px',
                        borderRadius: '6px',
                        backgroundColor: 'var(--bg-surface)',
                        border: '1px solid var(--border-subtle)',
                        fontSize: '12px',
                        color: 'var(--text-muted)'
                      }}>
                        <div style={{ fontWeight: 600, color: 'var(--text-main)', marginBottom: '4px' }}>
                          Giải thích căn cứ:
                        </div>
                        <div style={{ lineHeight: 1.5, marginBottom: '6px' }}>{gradedItem.explanation}</div>
                        <div style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '6px',
                          fontSize: '11px',
                          fontFamily: 'var(--font-mono)',
                          color: 'var(--primary)',
                          fontWeight: 500
                        }}>
                          <FileText size={11} />
                          <span>{gradedItem.source_doc_name || q.source_document} • Trang {gradedItem.source_page_number || q.source_page}</span>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}

              {/* Submit / Reset Actions */}
              <div style={{ padding: '8px 0', display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {!isSubmitted ? (
                  <button
                    type="button"
                    onClick={handleSubmitQuiz}
                    disabled={Object.keys(userAnswers).length === 0}
                    className="btn-academic btn-primary"
                    style={{ width: '100%', padding: '10px', fontSize: '13px', justifyContent: 'center' }}
                  >
                    <span>Nộp bài & Chấm điểm ({Object.keys(userAnswers).length}/{quizQuestions.length})</span>
                  </button>
                ) : (
                  <div style={{
                    padding: '14px',
                    borderRadius: '8px',
                    backgroundColor: scorePercent >= 60 ? 'var(--success-bg)' : 'var(--danger-bg)',
                    border: `1px solid ${scorePercent >= 60 ? 'var(--success-border)' : 'var(--danger-border)'}`,
                    color: scorePercent >= 60 ? 'var(--success-text)' : 'var(--danger-text)',
                    textAlign: 'center'
                  }}>
                    <div style={{ fontSize: '16px', fontWeight: 700 }} className="font-mono">
                      Điểm: {studioResult?.score_scale_10?.toFixed(1)}/10 ({correctCount}/{totalQuestions} câu • {studioResult?.grade_label})
                    </div>
                    <div style={{ fontSize: '12px', marginTop: '4px' }}>
                      {studioResult?.study_advice?.overall_summary}
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setUserAnswers({});
                        setStudioResult(null);
                      }}
                      className="btn-academic btn-outline"
                      style={{ marginTop: '10px', padding: '6px 12px', fontSize: '12px' }}
                    >
                      <RefreshCw size={12} />
                      <span>Làm lại bài thi này</span>
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </aside>
  );
};
