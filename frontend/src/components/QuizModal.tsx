import React, { useState, useEffect } from 'react';
import type { Quiz, QuizResult } from '../types/auth';
import { quizApi } from '../services/api';
import { X, CheckCircle, XCircle, Award, BookOpen, Sparkles, RefreshCw } from 'lucide-react';

interface QuizModalProps {
  courseId: number;
  courseTitle: string;
  isLecturer: boolean;
  onClose: () => void;
}

export const QuizModal: React.FC<QuizModalProps> = ({ courseId, courseTitle, isLecturer, onClose }) => {
  const [quizzes, setQuizzes] = useState<Quiz[]>([]);
  const [activeQuiz, setActiveQuiz] = useState<Quiz | null>(null);
  const [userAnswers, setUserAnswers] = useState<number[]>([]);
  const [quizResult, setQuizResult] = useState<QuizResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  const fetchQuizzes = async () => {
    setIsLoading(true);
    try {
      const data = await quizApi.getQuizzes(courseId);
      setQuizzes(data);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchQuizzes();
  }, [courseId]);

  const handleGenerateQuiz = async () => {
    setIsGenerating(true);
    try {
      const newQuiz = await quizApi.generateQuiz(courseId, `Bài ôn tập trắc nghiệm ${courseTitle}`, 5);
      await fetchQuizzes();
      handleSelectQuiz(newQuiz);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Không thể sinh Quiz lúc này');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSelectQuiz = async (quiz: Quiz) => {
    setIsLoading(true);
    try {
      const full = await quizApi.getQuiz(quiz.id);
      setActiveQuiz(full);
      setUserAnswers(new Array(full.questions?.length || 0).fill(-1));
      setQuizResult(null);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectOption = (qIdx: number, optIdx: number) => {
    if (quizResult) return; // Prevent changing after submission
    setUserAnswers((prev) => {
      const next = [...prev];
      next[qIdx] = optIdx;
      return next;
    });
  };

  const handleSubmitQuiz = async () => {
    if (!activeQuiz) return;
    setIsLoading(true);
    try {
      const result = await quizApi.submitQuiz(activeQuiz.id, userAnswers);
      setQuizResult(result);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Lỗi khi nộp bài');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="modal-backdrop">
      <div className="quiz-modal-window">
        {/* Header */}
        <div className="quiz-modal-header">
          <div>
            <h3>Ôn tập Trắc nghiệm Thông minh (AI Practice Quiz)</h3>
            <p>{courseTitle}</p>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        {/* Content */}
        <div className="quiz-modal-body">
          {!activeQuiz ? (
            <div className="quiz-list-view">
              <div className="quiz-list-actions">
                <h4>Danh sách bài trắc nghiệm đã tạo:</h4>
                {isLecturer && (
                  <button className="btn btn-primary btn-sm" onClick={handleGenerateQuiz} disabled={isGenerating}>
                    <Sparkles size={14} />
                    <span>{isGenerating ? 'AI đang tạo đề...' : 'AI sinh đề trắc nghiệm mới'}</span>
                  </button>
                )}
              </div>

              {isLoading ? (
                <p>Đang tải danh sách bài tập...</p>
              ) : quizzes.length === 0 ? (
                <div className="empty-quiz-notice">
                  <BookOpen size={36} color="#94a3b8" />
                  <p>Môn học chưa có đề trắc nghiệm nào.</p>
                  <button className="btn btn-primary" onClick={handleGenerateQuiz} disabled={isGenerating}>
                    <Sparkles size={16} />
                    <span>Tạo đề trắc nghiệm tự động bằng AI</span>
                  </button>
                </div>
              ) : (
                <div className="quiz-cards-grid">
                  {quizzes.map((q) => (
                    <div key={q.id} className="quiz-item-card">
                      <div>
                        <h5>{q.title}</h5>
                        <p>{q.total_questions} câu hỏi trắc nghiệm</p>
                      </div>
                      <button className="btn btn-primary btn-sm" onClick={() => handleSelectQuiz(q)}>
                        Bắt đầu làm bài
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <div className="quiz-active-view">
              <div className="quiz-sub-header">
                <button className="btn btn-ghost btn-sm" onClick={() => setActiveQuiz(null)}>
                  ← Quay lại danh sách
                </button>
                <h4>{activeQuiz.title}</h4>
              </div>

              {/* Questions Stream */}
              <div className="questions-stream">
                {activeQuiz.questions?.map((q, qIdx) => (
                  <div key={q.id} className="question-box">
                    <div className="question-title">
                      <strong>Câu {qIdx + 1}:</strong> {q.question_text}
                    </div>

                    <div className="options-list">
                      {q.options.map((opt, optIdx) => {
                        const isSelected = userAnswers[qIdx] === optIdx;
                        let optClass = 'quiz-opt';
                        if (isSelected) optClass += ' selected';

                        if (quizResult) {
                          const resItem = quizResult.results[qIdx];
                          if (resItem) {
                            if (optIdx === resItem.correct_answer) optClass += ' correct';
                            else if (isSelected && !resItem.is_correct) optClass += ' wrong';
                          }
                        }

                        return (
                          <div
                            key={optIdx}
                            className={optClass}
                            onClick={() => handleSelectOption(qIdx, optIdx)}
                          >
                            <span className="opt-letter">
                              {String.fromCharCode(65 + optIdx)}
                            </span>
                            <span className="opt-text">{opt}</span>
                          </div>
                        );
                      })}
                    </div>

                    {/* Result and Explanation */}
                    {quizResult && quizResult.results[qIdx] && (
                      <div className={`explanation-box ${quizResult.results[qIdx].is_correct ? 'ok' : 'err'}`}>
                        <div className="exp-status">
                          {quizResult.results[qIdx].is_correct ? (
                            <>
                              <CheckCircle size={16} color="#059669" />
                              <strong style={{ color: '#059669' }}>Chính xác!</strong>
                            </>
                          ) : (
                            <>
                              <XCircle size={16} color="#dc2626" />
                              <strong style={{ color: '#dc2626' }}>Chưa đúng!</strong>
                            </>
                          )}
                        </div>
                        <p className="exp-text">{quizResult.results[qIdx].explanation}</p>
                        {quizResult.results[qIdx].source_page && (
                          <span className="exp-cite">
                            📖 Tham khảo: {quizResult.results[qIdx].source_document} - Trang {quizResult.results[qIdx].source_page}
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>

              {/* Footer Actions */}
              <div className="quiz-footer-actions">
                {!quizResult ? (
                  <button className="btn btn-primary" onClick={handleSubmitQuiz} disabled={isLoading}>
                    <span>Nộp bài & Chấm điểm</span>
                  </button>
                ) : (
                  <div className="result-banner">
                    <Award size={24} color="#f59e0b" />
                    <span>
                      Kết quả: <strong>{quizResult.score} / {quizResult.total_questions}</strong> câu đúng ({quizResult.percentage}%)
                    </span>
                    <button className="btn btn-secondary btn-sm" onClick={() => handleSelectQuiz(activeQuiz)}>
                      <RefreshCw size={14} /> Làm lại
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
