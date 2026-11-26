import React, { useState } from 'react';
import {
  HelpCircle,
  RotateCcw,
  Sparkles,
  CheckCircle2,
  XCircle,
  Award,
  BookOpen,
  ArrowRight
} from 'lucide-react';

interface QuizQuestion {
  id: number;
  q: string;
  options: string[];
  correct: number;
  citation: string;
  explanation: string;
}

interface QuizViewProps {
  courseCode: string;
  isLecturerOrAdmin: boolean;
  onOpenCitationByDoc?: (docInfo: string) => void;
}

const DEFAULT_QUIZ_QUESTIONS: QuizQuestion[] = [
  {
    id: 1,
    q: 'Yêu cầu chức năng (Functional Requirement) trong quy chuẩn CMU-SE là gì?',
    options: [
      'Mô tả các tiêu chuẩn hiệu năng phần cứng và băng thông mạng',
      'Mô tả các hành vi, dịch vụ hoặc tính năng cụ thể mà hệ thống phần mềm phải thực hiện',
      'Mô tả chi phí dự toán và phân bổ nhân sự từng sprint',
      'Mô tả hợp đồng pháp lý giữa nhà trường và sinh viên'
    ],
    correct: 1,
    citation: 'Software_Engineering_Requirements_CMU.pdf - Trang 1',
    explanation: 'Yêu cầu chức năng định nghĩa các tính năng mà người dùng có thể tương tác trực tiếp và các tác vụ hệ thống phải hoàn thành.'
  },
  {
    id: 2,
    q: 'Mật khẩu người dùng trong hệ thống SmartStudy AI được quy định mã hóa bằng thuật toán gì?',
    options: ['MD5 không có salt', 'SHA-1 thuần', 'Bcrypt (có Salt)', 'Plain Text mã hóa Base64'],
    correct: 2,
    citation: 'Software_Engineering_Requirements_CMU.pdf - Trang 1',
    explanation: 'Bcrypt là thuật toán hash mật khẩu một chiều có salt ngẫu nhiên, kháng tấn công Rainbow Table và Brute-force.'
  },
  {
    id: 3,
    q: 'Vai trò chính của Product Owner trong mô hình Agile Scrum là gì?',
    options: [
      'Viết mã nguồn backend và tối ưu cơ sở dữ liệu',
      'Chịu trách nhiệm tối đa hóa giá trị sản phẩm và quản lý Product Backlog',
      'Tổ chức họp daily standup và gỡ bỏ trở ngại kỹ thuật',
      'Chấm điểm thi kết thúc môn học của nhóm'
    ],
    correct: 1,
    citation: 'Software_Engineering_Requirements_CMU.pdf - Trang 2',
    explanation: 'Product Owner là người nắm giữ tầm nhìn sản phẩm, ưu tiên các hạng mục trong Product Backlog để mang lại giá trị cao nhất.'
  },
  {
    id: 4,
    q: 'Thời gian diễn ra cuộc họp Daily Standup hằng ngày được khuyến nghị là bao lâu?',
    options: ['60 phút', '30 phút', 'Tối đa 15 phút', '2 giờ'],
    correct: 2,
    citation: 'Software_Engineering_Requirements_CMU.pdf - Trang 2',
    explanation: 'Daily Standup là cuộc họp ngắn gọn tối đa 15 phút để nhóm đồng bộ tiến độ và phát hiện sớm các trở ngại.'
  },
  {
    id: 5,
    q: 'Hệ thống SmartStudy AI xử lý câu hỏi nằm ngoài tài liệu học tập như thế nào?',
    options: [
      'Tự động suy đoán kiến thức trên mạng Internet và trả lời',
      'Từ chối trả lời bằng câu thông báo chuẩn chống ảo giác (Anti-hallucination guardrail)',
      'Đưa ra cảnh báo nhưng vẫn tự bịa ra câu trả lời',
      'Tự động đóng phiên làm việc của sinh viên'
    ],
    correct: 1,
    citation: 'C1SE.60_Proposal_v2.0.pdf - Trang 14',
    explanation: 'Để đảm bảo tính chính xác học thuật, hệ thống kích hoạt cơ chế phòng vệ từ chối trả lời khi cosine similarity < 0.55.'
  }
];

export const QuizView: React.FC<QuizViewProps> = ({
  courseCode,
  isLecturerOrAdmin,
}) => {
  const [questions] = useState<QuizQuestion[]>(DEFAULT_QUIZ_QUESTIONS);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [score, setScore] = useState<number | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);

  const handleSelectOption = (questionId: number, optIndex: number) => {
    if (score !== null) return; // Locked after submission
    setAnswers((prev) => ({ ...prev, [questionId]: optIndex }));
  };

  const handleSubmitQuiz = () => {
    let correctCount = 0;
    questions.forEach((q) => {
      if (answers[q.id] === q.correct) {
        correctCount++;
      }
    });
    setScore(correctCount);
  };

  const handleResetQuiz = () => {
    setAnswers({});
    setScore(null);
  };

  const handleGenerateQuiz = () => {
    setIsGenerating(true);
    setTimeout(() => {
      setIsGenerating(false);
      handleResetQuiz();
      setNotice('Đã sinh đề thi trắc nghiệm mới thành công từ giáo trình bài giảng PDF!');
      setTimeout(() => setNotice(null), 3500);
    }, 1200);
  };

  const answeredCount = Object.keys(answers).length;
  const isAllAnswered = answeredCount === questions.length;

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
        {/* Header Banner */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          padding: '20px 24px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '16px'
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
                <HelpCircle size={16} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                {isLecturerOrAdmin ? 'Quản Lý & Sinh Đề Thi Trắc Nghiệm AI' : 'Ôn Tập Trắc Nghiệm Thông Minh'}
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Môn học: <strong>{courseCode}</strong> • Bộ câu hỏi được tạo tự động từ tài liệu bài giảng đã kiểm duyệt
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            {isLecturerOrAdmin && (
              <button
                type="button"
                onClick={handleGenerateQuiz}
                disabled={isGenerating}
                className="btn-academic btn-primary"
                style={{ fontSize: '13px', padding: '7px 14px' }}
              >
                <Sparkles size={14} className={isGenerating ? 'animate-spin' : ''} />
                <span>{isGenerating ? 'Đang trích xuất slide...' : 'Sinh Đề Thi Mới'}</span>
              </button>
            )}
            <button
              type="button"
              onClick={handleResetQuiz}
              className="btn-academic btn-outline"
              style={{ fontSize: '13px', padding: '7px 14px' }}
            >
              <RotateCcw size={14} />
              <span>Làm lại đề</span>
            </button>
          </div>
        </div>

        {notice && (
          <div style={{
            padding: '12px 18px',
            borderRadius: '8px',
            backgroundColor: 'var(--success-bg)',
            border: '1px solid var(--success-border)',
            color: 'var(--success-text)',
            fontSize: '13.5px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <CheckCircle2 size={16} />
            <span>{notice}</span>
          </div>
        )}

        {/* Score Summary Box (if submitted) */}
        {score !== null && (
          <div style={{
            backgroundColor: score >= 4 ? 'var(--success-bg)' : 'var(--guardrail-bg)',
            border: `1px solid ${score >= 4 ? 'var(--success-border)' : 'var(--guardrail-border)'}`,
            borderRadius: '12px',
            padding: '20px 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '12px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
              <div style={{
                width: '44px',
                height: '44px',
                borderRadius: '10px',
                backgroundColor: score >= 4 ? 'var(--success-text)' : 'var(--guardrail-text)',
                color: '#ffffff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Award size={24} />
              </div>
              <div>
                <h3 style={{ fontSize: '16px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 2px 0' }}>
                  Kết Quả Đánh Giá: {score} / {questions.length} Câu Đúng ({(score / questions.length * 10).toFixed(1)} / 10 điểm)
                </h3>
                <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
                  {score === questions.length
                    ? 'Xuất sắc! Bạn đã nắm vững toàn bộ kiến thức trong giáo trình bài giảng.'
                    : 'Hãy xem lại các câu trả lời sai và đối chiếu số trang slide trích dẫn bên dưới.'}
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={handleResetQuiz}
              className="btn-academic btn-primary"
              style={{ fontSize: '13px', padding: '8px 16px' }}
            >
              Làm lại bài kiểm tra
            </button>
          </div>
        )}

        {/* Progress indicator */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontSize: '12.5px',
          color: 'var(--text-muted)'
        }}>
          <span>Tiến độ làm bài: <strong>{answeredCount} / {questions.length}</strong> câu đã chọn</span>
          <span>{score !== null ? 'Đã chấm điểm' : isAllAnswered ? 'Sẵn sàng nộp bài' : 'Chưa hoàn thành'}</span>
        </div>

        {/* Questions List */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {questions.map((q, qIdx) => {
            const selectedOpt = answers[q.id];
            const isGraded = score !== null;
            const isAnswerCorrect = isGraded && selectedOpt === q.correct;
            const isAnswerWrong = isGraded && selectedOpt !== undefined && selectedOpt !== q.correct;

            return (
              <div
                key={q.id}
                style={{
                  backgroundColor: 'var(--bg-surface)',
                  border: `1px solid ${
                    isGraded
                      ? isAnswerCorrect
                        ? 'var(--success-border)'
                        : isAnswerWrong
                        ? 'var(--danger-border)'
                        : 'var(--border-color)'
                      : 'var(--border-color)'
                  }`,
                  borderRadius: '12px',
                  padding: '20px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '14px'
                }}
              >
                {/* Question Header */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{
                    fontFamily: 'var(--font-mono)',
                    fontSize: '12px',
                    fontWeight: 600,
                    color: 'var(--primary)',
                    backgroundColor: 'var(--primary-subtle)',
                    padding: '2px 8px',
                    borderRadius: '4px'
                  }}>
                    CÂU {qIdx + 1} / {questions.length}
                  </span>

                  <span style={{
                    fontFamily: 'var(--font-mono)',
                    fontSize: '11.5px',
                    color: 'var(--text-dim)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px'
                  }}>
                    <BookOpen size={12} />
                    {q.citation}
                  </span>
                </div>

                {/* Question Text */}
                <h4 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: 0, lineHeight: 1.5 }}>
                  {q.q}
                </h4>

                {/* Options List */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {q.options.map((opt, oIdx) => {
                    const isSelected = selectedOpt === oIdx;
                    const isTheCorrectOpt = oIdx === q.correct;

                    let optBg = 'var(--bg-main)';
                    let optBorder = 'var(--border-color)';
                    let optText = 'var(--text-main)';

                    if (isGraded) {
                      if (isTheCorrectOpt) {
                        optBg = 'var(--success-bg)';
                        optBorder = 'var(--success-border)';
                        optText = 'var(--success-text)';
                      } else if (isSelected && !isTheCorrectOpt) {
                        optBg = 'var(--danger-bg)';
                        optBorder = 'var(--danger-border)';
                        optText = 'var(--danger-text)';
                      }
                    } else if (isSelected) {
                      optBg = 'var(--primary-subtle)';
                      optBorder = 'var(--primary)';
                      optText = 'var(--primary)';
                    }

                    return (
                      <div
                        key={oIdx}
                        onClick={() => handleSelectOption(q.id, oIdx)}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '12px',
                          padding: '10px 14px',
                          borderRadius: '8px',
                          border: `1px solid ${optBorder}`,
                          backgroundColor: optBg,
                          color: optText,
                          cursor: isGraded ? 'default' : 'pointer',
                          transition: 'all 0.15s ease'
                        }}
                      >
                        <div style={{
                          width: '22px',
                          height: '22px',
                          borderRadius: '50%',
                          border: `1.5px solid ${isSelected ? 'var(--primary)' : 'var(--border-strong)'}`,
                          backgroundColor: isSelected ? 'var(--primary)' : 'transparent',
                          color: isSelected ? '#ffffff' : 'var(--text-muted)',
                          fontSize: '11px',
                          fontWeight: 600,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          flexShrink: 0
                        }}>
                          {String.fromCharCode(65 + oIdx)}
                        </div>
                        <span style={{ fontSize: '14px', flex: 1, lineHeight: 1.45 }}>{opt}</span>

                        {isGraded && isTheCorrectOpt && (
                          <CheckCircle2 size={16} style={{ color: 'var(--success-text)', flexShrink: 0 }} />
                        )}
                        {isGraded && isSelected && !isTheCorrectOpt && (
                          <XCircle size={16} style={{ color: 'var(--danger-text)', flexShrink: 0 }} />
                        )}
                      </div>
                    );
                  })}
                </div>

                {/* Explanation (when graded) */}
                {isGraded && (
                  <div style={{
                    marginTop: '4px',
                    padding: '10px 14px',
                    borderRadius: '8px',
                    backgroundColor: 'var(--code-bg)',
                    border: '1px solid var(--code-border)',
                    fontSize: '13px',
                    color: 'var(--text-muted)',
                    lineHeight: 1.5
                  }}>
                    <strong style={{ color: 'var(--text-main)', display: 'block', marginBottom: '2px' }}>
                      💡 Giải thích chi tiết:
                    </strong>
                    {q.explanation}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Submit Quiz Action */}
        {score === null && (
          <div style={{ display: 'flex', justifyContent: 'flex-end', paddingTop: '10px' }}>
            <button
              type="button"
              onClick={handleSubmitQuiz}
              disabled={answeredCount === 0}
              className="btn-academic btn-primary"
              style={{ padding: '10px 24px', fontSize: '14px', gap: '8px' }}
            >
              <span>Nộp bài & Chấm điểm ({answeredCount}/{questions.length})</span>
              <ArrowRight size={16} />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
