import React, { useState, useEffect, useCallback } from 'react';
import { documentApi, quizApi } from '../services/api';
import type { SubmitAnswerPayload } from '../services/api';
import type { CitationData } from './CitationDrawer';
import { QuizHistoryView } from './quiz/QuizHistoryView';
import { QuizSetupView } from './quiz/QuizSetupView';
import { QuizTakingView } from './quiz/QuizTakingView';
import { QuizResultView } from './quiz/QuizResultView';
import type {
  DifficultyOption,
  OptionLetter,
  IndexedDocOption,
  ActiveQuestion,
  ActiveQuiz,
  GradedAttemptResult,
} from './quiz/types';

interface QuizViewProps {
  courseId?: number;
  courseCode: string;
  isLecturerOrAdmin: boolean;
  documentsRefreshKey?: number;
  initialViewMode?: 'setup' | 'history';
  onOpenCitation?: (c: CitationData) => void;
  onAskAssistant?: (promptText: string) => void;
}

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
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Lecturer quiz creation & management state
  const [quizTitle, setQuizTitle] = useState('');
  const [quizDescription, setQuizDescription] = useState('');
  const [editingQuizId, setEditingQuizId] = useState<number | null>(null);
  const [editQuizTitle, setEditQuizTitle] = useState('');
  const [editQuizDesc, setEditQuizDesc] = useState('');
  const [isSavingQuizEdit, setIsSavingQuizEdit] = useState(false);
  const [selectedAttemptsQuizId, setSelectedAttemptsQuizId] = useState<number | 'all'>('all');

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

  const loadSetupData = useCallback(
    async (isCancelled?: () => boolean) => {
      if (!courseId) return;
      try {
        const [docsRes, quizzesRes, attemptsRes] = await Promise.all([
          documentApi.getDocuments(courseId),
          quizApi.getQuizzes(courseId).catch(() => []),
          quizApi.getCourseAttempts(courseId).catch(() => []),
        ]);
        if (isCancelled?.()) return;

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
        if (!isCancelled?.()) setIndexedDocs([]);
      }
    },
    [courseId]
  );

  useEffect(() => {
    setSuccessMsg(null);
    setEditingQuizId(null);
    setSelectedAttemptsQuizId('all');
  }, [courseId]);

  useEffect(() => {
    let cancelled = false;
    loadSetupData(() => cancelled);
    return () => {
      cancelled = true;
    };
  }, [loadSetupData, documentsRefreshKey]);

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

  const toggleAllDocs = () => {
    setSelectedDocIds(
      selectedDocIds.size === indexedDocs.length
        ? new Set()
        : new Set(indexedDocs.map((d) => d.id))
    );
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
    setSuccessMsg(null);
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
        title: isLecturerOrAdmin ? quizTitle.trim() || undefined : undefined,
        description: isLecturerOrAdmin ? quizDescription.trim() || undefined : undefined,
      });
      setGenProgressPct(100);
      setGenStageText('Đã khởi tạo đề kiểm tra thành công!');
      await loadSetupData();

      if (isLecturerOrAdmin) {
        setQuizTitle('');
        setQuizDescription('');
        setSuccessMsg(
          `Đã tạo và phát hành bài kiểm tra "${createdQuiz.title}" (${createdQuiz.total_questions} câu) cho tất cả sinh viên trong lớp!`
        );
      } else {
        startQuizSession(createdQuiz);
      }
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

  const handleStartEditQuiz = (qz: any) => {
    setErrorMsg(null);
    setSuccessMsg(null);
    setEditingQuizId(qz.id);
    setEditQuizTitle(qz.title || '');
    setEditQuizDesc(qz.description || '');
  };

  const handleSaveQuizEdit = async (quizId: number) => {
    if (!editQuizTitle.trim()) {
      setErrorMsg('Tên bài kiểm tra không được để trống.');
      return;
    }
    setErrorMsg(null);
    setIsSavingQuizEdit(true);
    try {
      const updated = await quizApi.updateQuiz(quizId, {
        title: editQuizTitle.trim(),
        description: editQuizDesc.trim(),
      });
      setSavedQuizzes((prev) =>
        prev.map((q) =>
          q.id === quizId
            ? { ...q, ...updated, title: updated.title || editQuizTitle.trim(), description: updated.description ?? editQuizDesc.trim() }
            : q
        )
      );
      setEditingQuizId(null);
      setSuccessMsg(`Đã cập nhật thông tin bài kiểm tra "${updated.title || editQuizTitle.trim()}"!`);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể cập nhật bài kiểm tra.');
    } finally {
      setIsSavingQuizEdit(false);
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
    if (!activeQuiz || isSubmitting) return;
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
    if (!activeQuiz || isSubmitting) return;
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
    setErrorMsg(null);
    try {
      await quizApi.deleteQuiz(quizId);
      setSavedQuizzes((prev) => prev.filter((q) => q.id !== quizId));
      setAttemptHistory((prev) => prev.filter((a) => a.quiz_id !== quizId));
      if (editingQuizId === quizId) setEditingQuizId(null);
      if (selectedAttemptsQuizId === quizId) setSelectedAttemptsQuizId('all');
      setSuccessMsg(`Đã xóa bài kiểm tra "${title}".`);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể xóa bộ đề này.');
    }
  };

  if (phase === 'history') {
    return (
      <QuizHistoryView
        courseCode={courseCode}
        attemptHistory={attemptHistory}
        errorMsg={errorMsg}
        onStartNewQuiz={() => setPhase('setup')}
        onViewPastAttempt={handleViewPastAttempt}
      />
    );
  }

  if (phase === 'setup') {
    return (
      <QuizSetupView
        courseCode={courseCode}
        isLecturerOrAdmin={isLecturerOrAdmin}
        errorMsg={errorMsg}
        successMsg={successMsg}
        onDismissSuccess={() => setSuccessMsg(null)}
        quizTitle={quizTitle}
        setQuizTitle={setQuizTitle}
        quizDescription={quizDescription}
        setQuizDescription={setQuizDescription}
        numQuestions={numQuestions}
        setNumQuestions={setNumQuestions}
        difficulty={difficulty}
        setDifficulty={setDifficulty}
        indexedDocs={indexedDocs}
        selectedDocIds={selectedDocIds}
        onToggleAllDocs={toggleAllDocs}
        onToggleDocSelection={toggleDocSelection}
        isGenerating={isGenerating}
        genProgressPct={genProgressPct}
        genStageText={genStageText}
        onGeneratePracticeQuiz={handleGeneratePracticeQuiz}
        savedQuizzes={savedQuizzes}
        attemptHistory={attemptHistory}
        editingQuizId={editingQuizId}
        setEditingQuizId={setEditingQuizId}
        editQuizTitle={editQuizTitle}
        setEditQuizTitle={setEditQuizTitle}
        editQuizDesc={editQuizDesc}
        setEditQuizDesc={setEditQuizDesc}
        isSavingQuizEdit={isSavingQuizEdit}
        onStartEditQuiz={handleStartEditQuiz}
        onSaveQuizEdit={handleSaveQuizEdit}
        selectedAttemptsQuizId={selectedAttemptsQuizId}
        setSelectedAttemptsQuizId={setSelectedAttemptsQuizId}
        onLoadExistingQuiz={handleLoadExistingQuiz}
        onDeleteSavedQuiz={handleDeleteSavedQuiz}
        onViewPastAttempt={handleViewPastAttempt}
      />
    );
  }

  if (phase === 'taking' && activeQuiz) {
    return (
      <QuizTakingView
        activeQuiz={activeQuiz}
        selectedAnswers={selectedAnswers}
        flaggedIds={flaggedIds}
        currentIdx={currentIdx}
        setCurrentIdx={setCurrentIdx}
        displayMode={displayMode}
        setDisplayMode={setDisplayMode}
        elapsedSeconds={elapsedSeconds}
        showConfirmSubmitModal={showConfirmSubmitModal}
        setShowConfirmSubmitModal={setShowConfirmSubmitModal}
        isSubmitting={isSubmitting}
        errorMsg={errorMsg}
        onSelectOption={handleSelectOption}
        onToggleFlag={handleToggleFlag}
        onRequestSubmit={handleRequestSubmit}
        onConfirmSubmit={executeSubmitQuiz}
        onAbortQuiz={() => {
          if (confirm('Hủy lượt làm bài hiện tại và quay về màn hình thiết lập?')) {
            setPhase('setup');
          }
        }}
      />
    );
  }

  if (phase === 'result' && quizResult) {
    return (
      <QuizResultView
        courseCode={courseCode}
        isLecturerOrAdmin={isLecturerOrAdmin}
        activeQuiz={activeQuiz}
        quizResult={quizResult}
        reviewFilter={reviewFilter}
        setReviewFilter={setReviewFilter}
        onRetakeQuiz={startQuizSession}
        onBackToSetup={() => setPhase('setup')}
        onOpenSourceExcerpt={openSourceExcerpt}
        onAskAssistant={onAskAssistant}
      />
    );
  }

  return null;
};
