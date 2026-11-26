import React, { useState, useEffect } from 'react';
import {
  TrendingUp,
  Users,
  FileText,
  Award,
  AlertTriangle,
  MessageSquare,
  RefreshCw,
  BookOpen,
  CheckCircle2,
  BarChart3
} from 'lucide-react';
import { courseApi } from '../services/api';

interface CourseAnalyticsData {
  scope: 'class' | 'personal';
  course_id: number;
  course_code: string;
  course_title: string;
  overview: {
    total_students: number;
    total_documents: number;
    indexed_documents: number;
    total_chunks: number;
    total_quizzes: number;
    total_attempts: number;
    avg_score_10: number;
    pass_rate_pct: number;
    total_chat_sessions: number;
    total_chat_messages: number;
  };
  grade_distribution: {
    label: string;
    count: number;
    tone: 'success' | 'primary' | 'warning' | 'danger';
  }[];
  top_weak_topics: {
    topic: string;
    wrong_count: number;
    total_count: number;
    error_rate_pct: number;
    source_doc_name: string;
    source_page_number: number;
  }[];
  recent_attempts_trend: {
    attempt_id: string;
    quiz_title: string;
    student_name: string;
    score: number;
    total_questions: number;
    score_scale_10: number;
    percentage: number;
    completed_at: string;
  }[];
  student_progress: {
    user_id: string;
    student_name: string;
    email: string;
    attempts_count: number;
    avg_score_10: number;
    best_score_10: number;
  }[];
}

interface AnalyticsViewProps {
  courseId?: number;
  courseCode: string;
  isLecturerOrAdmin: boolean;
  onAskAssistant?: (promptText: string) => void;
}

const TONE_COLORS = {
  success: { bar: 'var(--success-text)', bg: 'var(--success-bg)', border: 'var(--success-border)' },
  primary: { bar: 'var(--primary)', bg: 'var(--primary-subtle)', border: 'var(--citation-border)' },
  warning: { bar: 'var(--guardrail-text)', bg: 'var(--guardrail-bg)', border: 'var(--guardrail-border)' },
  danger: { bar: 'var(--danger-text)', bg: 'var(--danger-bg)', border: 'var(--danger-border)' },
};

export const AnalyticsView: React.FC<AnalyticsViewProps> = ({
  courseId = 1,
  courseCode,
  isLecturerOrAdmin,
  onAskAssistant,
}) => {
  const [data, setData] = useState<CourseAnalyticsData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [reloadTick, setReloadTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    const loadAnalytics = async () => {
      try {
        const res = await courseApi.getAnalytics(courseId);
        if (!cancelled) {
          setData(res);
          setErrorMsg(null);
        }
      } catch (err: any) {
        if (!cancelled) {
          const detail = err.response?.data?.detail;
          setErrorMsg(typeof detail === 'string' ? detail : 'Không thể tải dữ liệu phân tích học tập.');
        }
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    };
    loadAnalytics();
    return () => {
      cancelled = true;
    };
  }, [courseId, reloadTick]);

  const handleRefresh = () => {
    setIsLoading(true);
    setReloadTick((t) => t + 1);
  };

  const maxBucket = data
    ? Math.max(1, ...data.grade_distribution.map((g) => g.count))
    : 1;

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ maxWidth: '1040px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
          gap: '12px'
        }}>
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
                <TrendingUp size={17} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                {isLecturerOrAdmin
                  ? `Phân Tích Lớp Học & Điểm Yếu Kiến Thức (${courseCode})`
                  : `Tiến Độ Học Tập Cá Nhân (${courseCode})`}
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Tổng hợp thời gian thực từ kết quả trắc nghiệm 20–30 câu, lỗ hổng chủ đề và mức độ tương tác RAG Chat
            </p>
          </div>

          <button
            type="button"
            onClick={handleRefresh}
            disabled={isLoading}
            className="btn-academic btn-outline"
            style={{ fontSize: '12.5px', padding: '6px 12px' }}
          >
            <RefreshCw size={13} className={isLoading ? 'animate-spin' : ''} />
            <span>Cập nhật số liệu</span>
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

        {isLoading && !data ? (
          <div style={{ padding: '48px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '14px' }}>
            Đang tổng hợp dữ liệu phân tích từ máy chủ...
          </div>
        ) : data && (
          <>
            {/* 4 KPI Cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '14px' }}>
              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                padding: '18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <Award size={15} style={{ color: 'var(--primary)' }} />
                  <span>Điểm trung bình (Thang 10)</span>
                </div>
                <div className="font-mono" style={{ fontSize: '26px', fontWeight: 800, color: 'var(--primary)' }}>
                  {data.overview.total_attempts > 0 ? `${data.overview.avg_score_10.toFixed(1)} / 10` : '—'}
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Tỷ lệ đạt (&ge;5.0): <strong>{data.overview.pass_rate_pct}%</strong> • {data.overview.total_attempts} lượt nộp bài
                </div>
              </div>

              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                padding: '18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <FileText size={15} style={{ color: 'var(--primary)' }} />
                  <span>Tài liệu & Vector Chunks</span>
                </div>
                <div className="font-mono" style={{ fontSize: '26px', fontWeight: 800, color: 'var(--text-main)' }}>
                  {data.overview.indexed_documents}/{data.overview.total_documents}
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Tổng cộng <strong>{data.overview.total_chunks}</strong> chunks trong ChromaDB
                </div>
              </div>

              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                padding: '18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <MessageSquare size={15} style={{ color: 'var(--primary)' }} />
                  <span>Tương tác Trợ lý RAG</span>
                </div>
                <div className="font-mono" style={{ fontSize: '26px', fontWeight: 800, color: 'var(--text-main)' }}>
                  {data.overview.total_chat_messages}
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Trên <strong>{data.overview.total_chat_sessions}</strong> phiên hội thoại học tập
                </div>
              </div>

              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                padding: '18px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '12.5px', color: 'var(--text-muted)', marginBottom: '8px' }}>
                  <Users size={15} style={{ color: 'var(--primary)' }} />
                  <span>{isLecturerOrAdmin ? 'Quy mô lớp & Bộ đề' : 'Bộ đề đã tạo'}</span>
                </div>
                <div className="font-mono" style={{ fontSize: '26px', fontWeight: 800, color: 'var(--text-main)' }}>
                  {isLecturerOrAdmin ? `${data.overview.total_students} SV` : `${data.overview.total_quizzes} đề`}
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  {data.overview.total_quizzes} bộ đề trắc nghiệm AI trong môn học
                </div>
              </div>
            </div>

            {/* 2-Column Charts Grid: Grade Distribution + Score Trend */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))', gap: '16px' }}>
              {/* Grade Distribution Bar Chart */}
              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                padding: '20px'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
                  <BarChart3 size={16} style={{ color: 'var(--primary)' }} />
                  <h3 style={{ fontSize: '14.5px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                    Phân Bố Xếp Loại Điểm Kiểm Tra
                  </h3>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {data.grade_distribution.map((bucket) => {
                    const pct = Math.round((bucket.count / maxBucket) * 100);
                    const tone = TONE_COLORS[bucket.tone];
                    return (
                      <div key={bucket.label}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12.5px', marginBottom: '4px' }}>
                          <span style={{ color: 'var(--text-main)', fontWeight: 500 }}>{bucket.label}</span>
                          <span className="font-mono" style={{ color: tone.bar, fontWeight: 700 }}>
                            {bucket.count} lượt
                          </span>
                        </div>
                        <div style={{ height: '10px', borderRadius: '9999px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)', overflow: 'hidden' }}>
                          <div style={{
                            height: '100%',
                            width: `${bucket.count > 0 ? Math.max(6, pct) : 0}%`,
                            backgroundColor: tone.bar,
                            borderRadius: '9999px',
                            transition: 'width 0.4s ease'
                          }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Recent Attempts Score Trend SVG Chart */}
              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                padding: '20px',
                display: 'flex',
                flexDirection: 'column'
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '16px' }}>
                  <TrendingUp size={16} style={{ color: 'var(--primary)' }} />
                  <h3 style={{ fontSize: '14.5px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                    Biểu Đồ Điểm Các Lượt Nộp Bài Gần Nhất
                  </h3>
                </div>
                {data.recent_attempts_trend.length === 0 ? (
                  <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-dim)', fontSize: '13px', minHeight: '150px' }}>
                    Chưa có lượt làm bài trắc nghiệm nào trong môn học này.
                  </div>
                ) : (
                  <div style={{ display: 'flex', alignItems: 'flex-end', gap: '8px', height: '160px', paddingTop: '16px' }}>
                    {data.recent_attempts_trend.map((item, idx) => {
                      const heightPct = Math.max(8, Math.round((item.score_scale_10 / 10) * 100));
                      const barColor = item.score_scale_10 >= 8.5
                        ? 'var(--success-text)'
                        : item.score_scale_10 >= 5.0
                        ? 'var(--primary)'
                        : 'var(--danger-text)';
                      return (
                        <div
                          key={item.attempt_id}
                          style={{
                            flex: 1,
                            height: '100%',
                            display: 'flex',
                            flexDirection: 'column',
                            justifyContent: 'flex-end',
                            alignItems: 'center',
                            gap: '4px'
                          }}
                          title={`${item.student_name} • ${item.quiz_title}: ${item.score_scale_10}/10`}
                        >
                          <span className="font-mono" style={{ fontSize: '10.5px', fontWeight: 700, color: barColor }}>
                            {item.score_scale_10.toFixed(1)}
                          </span>
                          <div style={{
                            width: '100%',
                            maxWidth: '34px',
                            height: `${heightPct}%`,
                            backgroundColor: barColor,
                            borderRadius: '6px 6px 2px 2px',
                            opacity: 0.9,
                            transition: 'height 0.4s ease'
                          }} />
                          <span className="font-mono" style={{ fontSize: '10px', color: 'var(--text-dim)' }}>
                            #{idx + 1}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            </div>

            {/* Most Missed Topics (Knowledge Gaps) */}
            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '12px',
              padding: '20px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '14px' }}>
                <AlertTriangle size={16} style={{ color: 'var(--guardrail-text)' }} />
                <h3 style={{ fontSize: '15px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                  {isLecturerOrAdmin
                    ? 'Các Chủ Đề Sinh Viên Hay Làm Sai Nhất (Cần Giảng Lại)'
                    : 'Các Chủ Đề Bạn Cần Ưu Tiên Ôn Tập'}
                </h3>
              </div>

              {data.top_weak_topics.length === 0 ? (
                <div style={{
                  padding: '20px',
                  borderRadius: '8px',
                  backgroundColor: 'var(--success-bg)',
                  border: '1px solid var(--success-border)',
                  color: 'var(--success-text)',
                  fontSize: '13px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px'
                }}>
                  <CheckCircle2 size={16} />
                  <span>Chưa ghi nhận lỗ hổng kiến thức nào. Hãy hoàn thành thêm các bài kiểm tra trắc nghiệm để hệ thống phân tích!</span>
                </div>
              ) : (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(290px, 1fr))', gap: '12px' }}>
                  {data.top_weak_topics.map((wt) => (
                    <div
                      key={wt.topic}
                      style={{
                        padding: '14px',
                        borderRadius: '10px',
                        backgroundColor: 'var(--bg-main)',
                        border: '1px solid var(--border-color)',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '8px'
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '8px' }}>
                        <strong style={{ fontSize: '13.5px', color: 'var(--text-main)' }}>{wt.topic}</strong>
                        <span className="font-mono" style={{
                          fontSize: '11.5px',
                          fontWeight: 700,
                          color: 'var(--danger-text)',
                          backgroundColor: 'var(--danger-bg)',
                          padding: '2px 7px',
                          borderRadius: '5px',
                          flexShrink: 0
                        }}>
                          Sai {wt.wrong_count}/{wt.total_count} ({wt.error_rate_pct}%)
                        </span>
                      </div>

                      <div style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                        <BookOpen size={12} style={{ color: 'var(--primary)' }} />
                        <span>{wt.source_doc_name} • Trang {wt.source_page_number}</span>
                      </div>

                      {onAskAssistant && (
                        <button
                          type="button"
                          onClick={() =>
                            onAskAssistant(
                              `Hãy tóm tắt và giải thích kỹ các khái niệm dễ nhầm lẫn của chủ đề "${wt.topic}" dựa trên tài liệu ${wt.source_doc_name} (Trang ${wt.source_page_number}).`
                            )
                          }
                          className="btn-academic btn-outline"
                          style={{ padding: '4px 10px', fontSize: '12px', width: 'fit-content', color: 'var(--primary)' }}
                        >
                          <MessageSquare size={12} />
                          <span>Hỏi Trợ lý AI về phần này</span>
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Per-Student Performance Table (Lecturer / Admin) */}
            {isLecturerOrAdmin && data.student_progress.length > 0 && (
              <div style={{
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                overflow: 'hidden'
              }}>
                <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-color)' }}>
                  <h3 style={{ fontSize: '14.5px', fontWeight: 700, color: 'var(--text-main)', margin: 0 }}>
                    Bảng Theo Dõi Kết Quả Sinh Viên ({data.student_progress.length})
                  </h3>
                </div>
                <div style={{ overflowX: 'auto' }}>
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
                    <thead>
                      <tr style={{ backgroundColor: 'var(--bg-main)', borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                        <th style={{ padding: '11px 16px', color: 'var(--text-muted)' }}>SINH VIÊN</th>
                        <th style={{ padding: '11px 16px', color: 'var(--text-muted)' }}>EMAIL</th>
                        <th style={{ padding: '11px 16px', color: 'var(--text-muted)' }}>SỐ LƯỢT THI</th>
                        <th style={{ padding: '11px 16px', color: 'var(--text-muted)' }}>ĐIỂM TB (/10)</th>
                        <th style={{ padding: '11px 16px', color: 'var(--text-muted)' }}>CAO NHẤT (/10)</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.student_progress.map((st) => (
                        <tr key={st.user_id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                          <td style={{ padding: '11px 16px', fontWeight: 600, color: 'var(--text-main)' }}>{st.student_name}</td>
                          <td className="font-mono" style={{ padding: '11px 16px', fontSize: '12px', color: 'var(--text-muted)' }}>{st.email}</td>
                          <td className="font-mono" style={{ padding: '11px 16px', color: 'var(--text-main)' }}>{st.attempts_count}</td>
                          <td className="font-mono" style={{ padding: '11px 16px', fontWeight: 700, color: st.avg_score_10 >= 5 ? 'var(--primary)' : 'var(--danger-text)' }}>
                            {st.avg_score_10.toFixed(1)}
                          </td>
                          <td className="font-mono" style={{ padding: '11px 16px', fontWeight: 700, color: 'var(--success-text)' }}>
                            {st.best_score_10.toFixed(1)}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};
