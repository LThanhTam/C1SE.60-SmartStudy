import React, { useState, useEffect, useCallback } from 'react';
import {
  HelpCircle,
  RotateCcw,
  Sparkles,
  CheckCircle2,
  XCircle,
  Award,
  BookOpen,
  ArrowRight,
  ArrowLeft,
  Flag,
  Clock,
  AlertTriangle,
  MessageSquare,
  FileText,
  Target,
  Filter,
  History,
  ListChecks,
  LayoutGrid,
  Loader2,
  Trash2
} from 'lucide-react';
import { documentApi, quizApi } from '../services/api';
import type { SubmitAnswerPayload } from '../services/api';
import type { CitationData } from './CitationDrawer';

type DifficultyOption = 'easy' | 'medium' | 'hard' | 'mixed';
type OptionLetter = 'A' | 'B' | 'C' | 'D';

const OPTION_LETTERS: OptionLetter[] = ['A', 'B', 'C', 'D'];

interface IndexedDocOption {
  id: number;
  file_name: string;
  total_pages: number;
  total_chunks: number;
}

interface ActiveQuestion {
  id: number;
  question_index: number;
  question_text: string;
  options: string[];
  topic: string;
  source_doc_name: string;
  source_document_id?: number;
  source_page_number: number;
  source_snippet?: string;
}

interface ActiveQuiz {
  id: number;
  title: string;
  difficulty: string;
  total_questions: number;
  questions: ActiveQuestion[];
}

interface WeakTopicAdvice {
  topic: string;
  priority: 'Cao' | 'Trung bình';
  wrong_count: number;
  total_count: number;
  error_ratio_text: string;
  documents_and_pages: string[];
  action_tip: string;
  suggested_prompt: string;
}

interface StudyAdviceData {
  is_perfect_score: boolean;
  overall_summary: string;
  mastered_topics: string[];
  weak_topics: WeakTopicAdvice[];
  next_steps: string[];
}

interface GradedQuestionResult {
  question_id: number;
  question_index: number;
  question_text: string;
  options: string[];
  user_answer: number;
  selected_option: OptionLetter | null;
  correct_answer: number;
  correct_option: OptionLetter;
  is_correct: boolean;
  is_unanswered: boolean;
  explanation: string;
  topic: string;
  source_doc_name: string;
  source_document_id?: number;
  source_page_number: number;
  source_snippet?: string;
}

interface GradedAttemptResult {
  attempt_id: string;
  quiz_id: number;
  quiz_title?: string;
  score: number;
  correct_count: number;
  wrong_count: number;
  unanswered_count: number;
  total_questions: number;
  percentage: number;
  score_scale_10: number;
  grade_label: string;
  duration_seconds: number;
  study_advice: StudyAdviceData;
  results: GradedQuestionResult[];
}

interface QuizViewProps {
  courseId?: number;
  courseCode: string;
  isLecturerOrAdmin: boolean;
  documentsRefreshKey?: number;
  initialViewMode?: 'setup' | 'history';
  onOpenCitation?: (c: CitationData) => void;
  onAskAssistant?: (promptText: string) => void;
}

const formatDuration = (sec: number) => {
  const mins = Math.floor(sec / 60);
  const rem = sec % 60;
  return `${String(mins).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
};

export const QuizView: React.FC<QuizViewProps> = ({
  courseId = 1,
  courseCode,
  isLecturerOrAdmin,
  documentsRefreshKey = 0,
  initialViewMode = 'setup',
  onOpenCitation,
  onAskAssistant,
}) => {
  // View phase: 'setup' | 'history' | 'taking' | 'result'
  const [phase, setPhase] = useState<'setup' | 'history' | 'taking' | 'result'>(initialViewMode);

  useEffect(() => {
    setPhase(initialViewMode);
  }, [initialViewMode]);

  // Setup state
  const [indexedDocs, setIndexedDocs] = useState<IndexedDocOption[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<Set<number>>(new Set());
  const [numQuestions, setNumQuestions] = useState<number>(20);
  const [difficulty, setDifficulty] = useState<DifficultyOption>('mixed');
  const [isGenerating, setIsGenerating] = useState(false);
  const [genProgressPct, setGenProgressPct] = useState(0);
  const [genStageText, setGenStageText] = useState('');
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Saved quizzes & past attempts history
  const [savedQuizzes, setSavedQuizzes] = useState<any[]>([]);
  const [attemptHistory, setAttemptHistory] = useState<any[]>([]);

  // Active exam-taking state
  const [activeQuiz, setActiveQuiz] = useState<ActiveQuiz | null>(null);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<number, OptionLetter>>({});
  const [flaggedIds, setFlaggedIds] = useState<Set<number>>(new Set());
  const [currentIdx, setCurrentIdx] = useState<number>(0);
  const [displayMode, setDisplayMode] = useState<'single' | 'all'>('single');
  const [elapsedSeconds, setElapsedSeconds] = useState<number>(0);
  const [showConfirmSubmitModal, setShowConfirmSubmitModal] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Result & review state
  const [quizResult, setQuizResult] = useState<GradedAttemptResult | null>(null);
  const [reviewFilter, setReviewFilter] = useState<'all' | 'wrong' | 'correct'>('all');

  const loadSetupData = useCallback(async () => {
    if (!courseId) return;
    try {
      const [docsRes, quizzesRes, attemptsRes] = await Promise.all([
        documentApi.getDocuments(courseId),
        quizApi.getQuizzes(courseId).catch(() => []),
        quizApi.getCourseAttempts(courseId).catch(() => []),
      ]);

      if (Array.isArray(docsRes)) {
        const onlyIndexed: IndexedDocOption[] = docsRes
          .filter((d: any) => d.status === 'INDEXED')
          .map((d: any) => ({
            id: d.id,
            file_name: d.file_name,
            total_pages: d.total_pages ?? d.page_count ?? 1,
            total_chunks: d.total_chunks ?? d.chunk_count ?? 0,
          }));
        setIndexedDocs(onlyIndexed);
        setSelectedDocIds(new Set(onlyIndexed.map((d) => d.id)));
      }
      if (Array.isArray(quizzesRes)) setSavedQuizzes(quizzesRes);
      if (Array.isArray(attemptsRes)) setAttemptHistory(attemptsRes);
    } catch {
      setIndexedDocs([]);
    }
  }, [courseId]);

  useEffect(() => {
    let cancelled = false;
    const initSetup = async () => {
      if (!courseId) return;
      try {
        const [docsRes, quizzesRes, attemptsRes] = await Promise.all([
          documentApi.getDocuments(courseId),
          quizApi.getQuizzes(courseId).catch(() => []),
          quizApi.getCourseAttempts(courseId).catch(() => []),
        ]);
        if (cancelled) return;
        if (Array.isArray(docsRes)) {
          const onlyIndexed: IndexedDocOption[] = docsRes
            .filter((d: any) => d.status === 'INDEXED')
            .map((d: any) => ({
              id: d.id,
              file_name: d.file_name,
              total_pages: d.total_pages ?? d.page_count ?? 1,
              total_chunks: d.total_chunks ?? d.chunk_count ?? 0,
            }));
          setIndexedDocs(onlyIndexed);
          setSelectedDocIds(new Set(onlyIndexed.map((d) => d.id)));
        }
        if (Array.isArray(quizzesRes)) setSavedQuizzes(quizzesRes);
        if (Array.isArray(attemptsRes)) setAttemptHistory(attemptsRes);
      } catch {
        if (!cancelled) setIndexedDocs([]);
      }
    };
    initSetup();
    return () => {
      cancelled = true;
    };
  }, [courseId, documentsRefreshKey]);

  // Live timer during exam taking
  useEffect(() => {
    if (phase !== 'taking') return;
    const interval = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(interval);
  }, [phase]);

  const toggleDocSelection = (docId: number) => {
    setSelectedDocIds((prev) => {
      const next = new Set(prev);
      if (next.has(docId)) next.delete(docId);
      else next.add(docId);
      return next;
    });
  };

  const startQuizSession = (quizPayload: any) => {
    const mappedQuestions: ActiveQuestion[] = (quizPayload.questions || []).map((q: any, idx: number) => ({
      id: q.id,
      question_index: q.question_index || idx + 1,
      question_text: q.question_text,
      options: q.options,
      topic: q.topic || 'Kiến thức bài giảng',
      source_doc_name: q.source_doc_name || q.source_document || 'Tài liệu môn học',
      source_document_id: q.source_document_id,
      source_page_number: q.source_page_number || q.source_page || 1,
      source_snippet: q.source_snippet,
    }));

    setActiveQuiz({
      id: quizPayload.id,
      title: quizPayload.title,
      difficulty: quizPayload.difficulty || difficulty,
      total_questions: mappedQuestions.length,
      questions: mappedQuestions,
    });
    setSelectedAnswers({});
    setFlaggedIds(new Set());
    setCurrentIdx(0);
    setElapsedSeconds(0);
    setQuizResult(null);
    setShowConfirmSubmitModal(false);
    setPhase('taking');
  };

  const handleGeneratePracticeQuiz = async () => {
    setErrorMsg(null);
    if (selectedDocIds.size === 0) {
      setErrorMsg('Vui lòng tích chọn ít nhất 1 tài liệu PDF đã lập chỉ mục để tạo đề kiểm tra.');
      return;
    }

    const totalBatches = Math.ceil(numQuestions / 10);
    setIsGenerating(true);
    setGenProgressPct(18);
    setGenStageText(`Đang lấy mẫu phân tầng (Stratified Sampling) trên ${selectedDocIds.size} tài liệu...`);

    const stageTimer1 = setTimeout(() => {
      setGenProgressPct(52);
      setGenStageText(`Đang biên soạn câu hỏi Đợt 1/${totalBatches} (kiểm tra cấu trúc Pydantic)...`);
    }, 450);
    const stageTimer2 = setTimeout(() => {
      setGenProgressPct(82);
      setGenStageText(`Đang hoàn thiện Đợt ${totalBatches}/${totalBatches} (${numQuestions} câu hỏi không trùng lặp)...`);
    }, 950);

    try {
      const createdQuiz = await quizApi.generatePracticeQuiz({
        course_id: courseId,
        selected_document_ids: Array.from(selectedDocIds),
        num_questions: numQuestions,
        difficulty,
      });
      setGenProgressPct(100);
      setGenStageText('Đã khởi tạo đề kiểm tra thành công!');
      await loadSetupData();
      startQuizSession(createdQuiz);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể sinh đề kiểm tra. Vui lòng thử lại.');
    } finally {
      clearTimeout(stageTimer1);
      clearTimeout(stageTimer2);
      setIsGenerating(false);
      setGenProgressPct(0);
      setGenStageText('');
    }
  };

  const handleLoadExistingQuiz = async (quizId: number) => {
    setErrorMsg(null);
    try {
      const data = await quizApi.getQuiz(quizId);
      startQuizSession(data);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể mở đề thi này.');
    }
  };

  const handleViewPastAttempt = async (attemptId: string) => {
    setErrorMsg(null);
    try {
      const res = await quizApi.getAttemptDetail(attemptId);
      setQuizResult(res);
      setReviewFilter('all');
      setPhase('result');
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể tải chi tiết lịch sử làm bài.');
    }
  };

  const handleSelectOption = (questionId: number, letter: OptionLetter) => {
    setSelectedAnswers((prev) => ({ ...prev, [questionId]: letter }));
  };

  const handleToggleFlag = (questionId: number) => {
    setFlaggedIds((prev) => {
      const next = new Set(prev);
      if (next.has(questionId)) next.delete(questionId);
      else next.add(questionId);
      return next;
    });
  };

  const executeSubmitQuiz = async () => {
    if (!activeQuiz) return;
    setShowConfirmSubmitModal(false);
    setIsSubmitting(true);
    setErrorMsg(null);

    try {
      const payload: SubmitAnswerPayload[] = activeQuiz.questions.map((q) => ({
        question_id: q.id,
        selected_option: selectedAnswers[q.id] || null,
      }));
      const graded: GradedAttemptResult = await quizApi.submitQuiz(activeQuiz.id, payload, elapsedSeconds);
      setQuizResult(graded);
      setReviewFilter('all');
      setPhase('result');
      loadSetupData();
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Lỗi khi nộp bài chấm điểm trên máy chủ.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRequestSubmit = () => {
    if (!activeQuiz) return;
    const answeredCount = activeQuiz.questions.filter((q) => Boolean(selectedAnswers[q.id])).length;
    if (answeredCount < activeQuiz.questions.length) {
      setShowConfirmSubmitModal(true);
      return;
    }
    executeSubmitQuiz();
  };

  const openSourceExcerpt = (item: {
    source_doc_name: string;
    source_document_id?: number;
    source_page_number: number;
    source_snippet?: string;
    explanation?: string;
    question_index?: number;
  }) => {
    if (!onOpenCitation) return;
    onOpenCitation({
      index: item.question_index || 1,
      documentId: item.source_document_id,
      doc: item.source_doc_name,
      page: item.source_page_number,
      chunkId: `quiz_p${item.source_page_number}`,
      cosine: 0.95,
      snippet: item.source_snippet || item.explanation || 'Đoạn trích bài giảng gốc dùng để biên soạn câu hỏi.',
    });
  };

  const handleDeleteSavedQuiz = async (quizId: number, title: string) => {
    if (!confirm(`Xác nhận xóa bộ đề "${title}"?`)) return;
    try {
      await quizApi.deleteQuiz(quizId);
      setSavedQuizzes((prev) => prev.filter((q) => q.id !== quizId));
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể xóa bộ đề này.');
    }
  };

  // ════════════════════════════════════════════════════════════════
  // PHASE 1B: FULL QUIZ ATTEMPT HISTORY VIEW
  // ════════════════════════════════════════════════════════════════
  if (phase === 'history') {
    return (
      <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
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
              onClick={() => setPhase('setup')}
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
                      onClick={() => handleViewPastAttempt(att.id)}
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
                      <div style={{ minWidth: 0 }}>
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
  }

  // ════════════════════════════════════════════════════════════════
  // PHASE 1: SETUP SCREEN (20 / 25 / 30 QUESTIONS + SOURCE SELECTION)
  // ════════════════════════════════════════════════════════════════
  if (phase === 'setup') {
    return (
      <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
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
                  Kiểm Tra Trắc Nghiệm AI & Tư Vấn Ôn Tập Cá Nhân Hóa
                </h2>
              </div>
              <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
                Môn học: <strong>{courseCode}</strong> • Biên soạn đề chuẩn 20–30 câu theo đợt, tự động chấm điểm thang 10 và chỉ rõ trang bài giảng cần ôn lại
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
            {/* 1. Number of questions (20 - 30) */}
            <div>
              <label style={{ display: 'block', fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)', marginBottom: '10px' }}>
                1. Chọn quy mô đề kiểm tra (20 – 30 câu hỏi):
              </label>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px', marginBottom: '10px' }}>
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
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: '10px' }}>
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
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                <label style={{ fontSize: '13.5px', fontWeight: 600, color: 'var(--text-main)' }}>
                  3. Tài liệu PDF dùng làm nguồn biên soạn đề ({selectedDocIds.size}/{indexedDocs.length} đã chọn):
                </label>
                {indexedDocs.length > 0 && (
                  <button
                    type="button"
                    onClick={() =>
                      setSelectedDocIds(
                        selectedDocIds.size === indexedDocs.length
                          ? new Set()
                          : new Set(indexedDocs.map((d) => d.id))
                      )
                    }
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
                          padding: '10px 14px',
                          borderRadius: '8px',
                          border: `1px solid ${checked ? 'var(--primary)' : 'var(--border-color)'}`,
                          backgroundColor: checked ? 'var(--bg-main)' : 'transparent',
                          cursor: 'pointer'
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                          <input
                            type="checkbox"
                            checked={checked}
                            onChange={() => toggleDocSelection(doc.id)}
                            className="notebook-checkbox"
                          />
                          <FileText size={15} style={{ color: 'var(--primary)' }} />
                          <span style={{ fontSize: '13px', fontWeight: 500, color: 'var(--text-main)' }}>
                            {doc.file_name}
                          </span>
                        </div>
                        <span className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-muted)' }}>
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
                onClick={handleGeneratePracticeQuiz}
                className="btn-academic btn-primary"
                style={{ padding: '11px 24px', fontSize: '14px', opacity: selectedDocIds.size === 0 ? 0.5 : 1 }}
              >
                <Sparkles size={16} />
                <span>
                  {isGenerating ? `Đang biên soạn ${numQuestions} câu hỏi...` : `Bắt Đầu Biên Soạn & Làm Đề ${numQuestions} Câu`}
                </span>
              </button>
            </div>
          </div>

          {/* Past Attempts & Available Quizzes */}
          {(attemptHistory.length > 0 || savedQuizzes.length > 0) && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))', gap: '16px' }}>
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
                        onClick={() => handleViewPastAttempt(att.id)}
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

              {/* Saved Quizzes */}
              {savedQuizzes.length > 0 && (
                <div style={{
                  backgroundColor: 'var(--bg-surface)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '12px',
                  padding: '18px'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
                    <ListChecks size={16} style={{ color: 'var(--primary)' }} />
                    <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                      Bộ đề đã tạo trong môn học ({savedQuizzes.length})
                    </h3>
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                    {savedQuizzes.slice(0, 5).map((qz: any) => (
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
                            onClick={() => handleLoadExistingQuiz(qz.id)}
                            className="btn-academic btn-outline"
                            style={{ padding: '5px 10px', fontSize: '12px' }}
                          >
                            Làm đề này
                          </button>
                          {isLecturerOrAdmin && (
                            <button
                              type="button"
                              onClick={() => handleDeleteSavedQuiz(qz.id, qz.title)}
                              className="btn-academic btn-outline"
                              style={{ padding: '5px 8px', fontSize: '12px', color: 'var(--danger-text)' }}
                              title="Xóa bộ đề"
                            >
                              <Trash2 size={13} />
                            </button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    );
  }

  // ════════════════════════════════════════════════════════════════
  // PHASE 2: FOCUSED QUIZ-TAKING SCREEN + QUESTION NAVIGATOR GRID
  // ════════════════════════════════════════════════════════════════
  if (phase === 'taking' && activeQuiz) {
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
              onClick={() => handleToggleFlag(q.id)}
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
                  onClick={() => handleSelectOption(q.id, letter)}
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
      <div style={{ flex: 1, overflowY: 'auto', padding: '20px 16px' }}>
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

            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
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
                onClick={handleRequestSubmit}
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
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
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
                        onClick={handleRequestSubmit}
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
            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              padding: '16px',
              position: 'sticky',
              top: '0'
            }}>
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
                onClick={() => {
                  if (confirm('Hủy lượt làm bài hiện tại và quay về màn hình thiết lập?')) {
                    setPhase('setup');
                  }
                }}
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
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '18px' }}>
                <button
                  type="button"
                  onClick={() => setShowConfirmSubmitModal(false)}
                  className="btn-academic btn-outline"
                >
                  Quay lại làm tiếp
                </button>
                <button
                  type="button"
                  onClick={executeSubmitQuiz}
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
  }

  // ════════════════════════════════════════════════════════════════
  // PHASE 3: RESULT SUMMARY + PERSONALIZED STUDY ADVICE + QUESTION REVIEW
  // ════════════════════════════════════════════════════════════════
  if (phase === 'result' && quizResult) {
    const filteredResults = quizResult.results.filter((r) => {
      if (reviewFilter === 'wrong') return !r.is_correct;
      if (reviewFilter === 'correct') return r.is_correct;
      return true;
    });

    const isGood = quizResult.score_scale_10 >= 7.0;

    return (
      <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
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
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '10px', marginTop: '2px' }}>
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
                    onClick={() => startQuizSession(activeQuiz)}
                    className="btn-academic btn-outline"
                  >
                    <RotateCcw size={14} />
                    <span>Làm lại đề này</span>
                  </button>
                )}
                <button
                  type="button"
                  onClick={() => setPhase('setup')}
                  className="btn-academic btn-primary"
                >
                  <Sparkles size={14} />
                  <span>Tạo đề 20–30 câu mới</span>
                </button>
              </div>
            </div>

            {/* 4 Quantitative Stat Pills */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '12px' }}>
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

              <div style={{ display: 'flex', gap: '6px' }}>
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
                    onClick={() => openSourceExcerpt(r)}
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
  }

  return null;
};
