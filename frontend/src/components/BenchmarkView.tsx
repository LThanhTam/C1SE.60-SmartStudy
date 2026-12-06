import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  Play,
  CheckCircle2,
  Sliders,
  Save,
  Zap,
  ShieldCheck,
  Target,
  FileCheck,
  AlertCircle,
  AlertTriangle,
  Database
} from 'lucide-react';
import { adminApi, evaluationApi } from '../services/api';

interface BenchmarkViewProps {
  isAdmin: boolean;
  canRunBenchmark?: boolean;
  courseId?: number;
  courseCode?: string;
  courseTitle?: string;
  viewMode?: 'config' | 'benchmark';
}

interface BenchmarkDetailItem {
  question_id: string;
  question_text: string;
  expected_doc: string;
  expected_page: number;
  retrieved_docs: string[];
  retrieved_pages: number[];
  cited_docs?: string[];
  cited_pages?: number[];
  top_similarity_score?: number;
  recall_hit: boolean;
  citation_accuracy: boolean;
  is_unanswerable: boolean;
  correctly_flagged_unanswerable: boolean;
  latency_ms: number;
  answer_preview: string;
}

interface BenchmarkReport {
  course_id?: number;
  course_code?: string;
  course_title?: string;
  dataset_name?: string;
  indexed_documents_count?: number;
  indexed_chunks_count?: number;
  indexed_document_names?: string[];
  applied_top_k?: number;
  applied_cosine_threshold?: number;
  applied_chunk_size?: number;
  dataset_compatible?: boolean;
  missing_reference_docs?: string[];
  warning_message?: string | null;
  total_questions: number;
  recall_at_k: number;
  citation_accuracy: number;
  hallucination_rate: number;
  unanswerable_detection_rate: number;
  mean_latency_ms: number;
  median_latency_ms: number;
  p95_latency_ms: number;
  details: BenchmarkDetailItem[];
}

export const BenchmarkView: React.FC<BenchmarkViewProps> = ({
  isAdmin,
  canRunBenchmark = isAdmin,
  courseId = 1,
  courseCode = 'CMU-SE 450',
  courseTitle = '',
  viewMode = 'benchmark',
}) => {
  const [isRunning, setIsRunning] = useState(false);
  const [isSavingConfig, setIsSavingConfig] = useState(false);
  const [report, setReport] = useState<BenchmarkReport | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [ragThreshold, setRagThreshold] = useState(0.50);
  const [ragTopK, setRagTopK] = useState(4);
  const [ragChunkSize, setRagChunkSize] = useState(600);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    if (!isAdmin) return;
    let cancelled = false;
    adminApi
      .getRagConfig()
      .then((cfg) => {
        if (!cancelled && cfg) {
          setRagThreshold(Number(cfg.cosine_threshold ?? 0.50));
          setRagTopK(Number(cfg.top_k ?? 4));
          setRagChunkSize(Number(cfg.chunk_size ?? 600));
        }
      })
      .catch(() => {
        // Keep defaults if offline or unauthorized
      });
    return () => {
      cancelled = true;
    };
  }, [isAdmin]);

  useEffect(() => {
    setReport(null);
    setErrorMsg(null);
  }, [courseId]);

  const handleRunEvaluation = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    setNotice(null);

    try {
      const data: BenchmarkReport = await evaluationApi.runBenchmark(courseId, ragTopK, ragThreshold);
      setReport(data);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      const msg =
        typeof detail === 'string'
          ? detail
          : 'Không thể chạy đánh giá (chỉ Quản trị viên được phép thực thi hoặc thiếu dữ liệu Ground-Truth).';
      setErrorMsg(msg);
    } finally {
      setIsRunning(false);
    }
  };

  const handleSaveTuning = async () => {
    setIsSavingConfig(true);
    setErrorMsg(null);
    try {
      const updated = await adminApi.updateRagConfig({
        cosine_threshold: ragThreshold,
        top_k: ragTopK,
        chunk_size: ragChunkSize,
      });
      setRagThreshold(Number(updated.cosine_threshold));
      setRagTopK(Number(updated.top_k));
      setRagChunkSize(Number(updated.chunk_size));
      setNotice(
        `Đã lưu cấu hình vào hệ thống: Cosine >= ${Number(updated.cosine_threshold).toFixed(2)}, Top-K = ${updated.top_k}, Chunk Size = ${updated.chunk_size} ký tự.`
      );
      setTimeout(() => setNotice(null), 3500);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorMsg(typeof detail === 'string' ? detail : 'Không thể lưu cấu hình siêu tham số RAG.');
    } finally {
      setIsSavingConfig(false);
    }
  };

  const isConfigMode = viewMode === 'config';

  const configCard = isAdmin ? (
    <div style={{
      backgroundColor: 'var(--bg-surface)',
      border: '1px solid var(--border-color)',
      borderRadius: '12px',
      padding: '20px 24px'
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Sliders size={16} style={{ color: 'var(--primary)' }} />
          <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
            Cấu Hình Siêu Tham Số RAG Engine (Lưu & Áp Dụng Trực Tiếp)
          </h3>
        </div>
        <button
          type="button"
          onClick={handleSaveTuning}
          disabled={isSavingConfig}
          className="btn-academic btn-primary"
          style={{ fontSize: '12.5px', padding: '6px 14px' }}
        >
          <Save size={13} />
          <span>{isSavingConfig ? 'Đang lưu...' : 'Lưu cấu hình'}</span>
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '18px' }}>
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '6px' }}>
            <span style={{ color: 'var(--text-muted)' }}>Ngưỡng Cosine Similarity:</span>
            <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{ragThreshold.toFixed(2)}</strong>
          </div>
          <input
            type="range"
            min="0.30"
            max="0.85"
            step="0.05"
            value={ragThreshold}
            onChange={(e) => setRagThreshold(parseFloat(e.target.value))}
            style={{ width: '100%', cursor: 'pointer' }}
          />
          <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>
            Lọc bỏ chunk có độ tương đồng thấp hơn ngưỡng (chống ảo giác)
          </div>
        </div>

        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '6px' }}>
            <span style={{ color: 'var(--text-muted)' }}>Số đoạn trích xuất (Top-K):</span>
            <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>K = {ragTopK}</strong>
          </div>
          <input
            type="range"
            min="1"
            max="10"
            step="1"
            value={ragTopK}
            onChange={(e) => setRagTopK(parseInt(e.target.value, 10))}
            style={{ width: '100%', cursor: 'pointer' }}
          />
          <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>
            Áp dụng ngay cho RAG Chat và Benchmark tiếp theo
          </div>
        </div>

        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '6px' }}>
            <span style={{ color: 'var(--text-muted)' }}>Kích thước Chunk Size:</span>
            <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{ragChunkSize} ký tự</strong>
          </div>
          <input
            type="range"
            min="300"
            max="1000"
            step="50"
            value={ragChunkSize}
            onChange={(e) => setRagChunkSize(parseInt(e.target.value, 10))}
            style={{ width: '100%', cursor: 'pointer' }}
          />
          <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '4px' }}>
            Áp dụng khi tải lên hoặc lập chỉ mục lại (Re-index) tài liệu PDF
          </div>
        </div>
      </div>
    </div>
  ) : null;

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ maxWidth: '1020px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
                width: '28px',
                height: '28px',
                borderRadius: '6px',
                backgroundColor: 'var(--primary-subtle)',
                color: 'var(--primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                {isConfigMode ? <Sliders size={16} /> : <BarChart3 size={16} />}
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                {isConfigMode ? 'Cấu Hình Siêu Tham Số RAG Engine' : 'Đo Lường Định Lượng RAG Benchmark'}
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              {isConfigMode
                ? 'Điều chỉnh và lưu trực tiếp ngưỡng Cosine, Top-K và Chunk Size vào cơ sở dữ liệu hệ thống'
                : `Môn học đang chọn: ${courseCode}${courseTitle ? ` — ${courseTitle}` : ''}`}
            </p>
          </div>

          {!isConfigMode && (canRunBenchmark ? (
            <button
              type="button"
              onClick={handleRunEvaluation}
              disabled={isRunning}
              className="btn-academic btn-primary"
              style={{ fontSize: '13px', padding: '8px 16px' }}
            >
              <Play size={14} className={isRunning ? 'animate-spin' : ''} />
              <span>{isRunning ? 'Đang chạy đánh giá thực nghiệm...' : 'Run Live Review'}</span>
            </button>
          ) : (
            <span style={{
              fontSize: '12px',
              color: 'var(--text-muted)',
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)',
              borderRadius: '8px',
              padding: '6px 12px'
            }}>
              Chỉ Quản trị viên có quyền chạy kiểm thử Benchmark
            </span>
          ))}
        </div>

        {errorMsg && (
          <div style={{
            padding: '12px 18px',
            borderRadius: '8px',
            backgroundColor: 'var(--danger-bg)',
            border: '1px solid var(--danger-border)',
            color: 'var(--danger-text)',
            fontSize: '13.5px',
            display: 'flex',
            alignItems: 'center',
            gap: '8px'
          }}>
            <AlertCircle size={16} />
            <span>{errorMsg}</span>
          </div>
        )}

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

        {/* Render Config Card first when in Config Mode */}
        {isConfigMode && configCard}

        {/* Benchmark Scope & Context Metadata Bar */}
        {report && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '14px 18px',
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
            gap: '12px',
            fontSize: '12.5px'
          }}>
            <div>
              <div style={{ color: 'var(--text-dim)', marginBottom: '2px' }}>Môn học đánh giá</div>
              <div style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                {report.course_code || courseCode} — {report.course_title || courseTitle}
              </div>
            </div>
            <div>
              <div style={{ color: 'var(--text-dim)', marginBottom: '2px' }}>Dữ liệu môn học</div>
              <div className="font-mono" style={{ fontWeight: 600, color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '5px' }}>
                <Database size={13} style={{ color: 'var(--primary)' }} />
                <span>{report.indexed_documents_count ?? 0} tài liệu • {report.indexed_chunks_count ?? 0} chunks</span>
              </div>
            </div>
            <div>
              <div style={{ color: 'var(--text-dim)', marginBottom: '2px' }}>Bộ Ground-Truth</div>
              <div style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                {report.dataset_name || 'CMU-SE 450 Ground-Truth (25 câu)'}
              </div>
            </div>
            <div>
              <div style={{ color: 'var(--text-dim)', marginBottom: '2px' }}>Tham số đang áp dụng</div>
              <div className="font-mono" style={{ fontWeight: 600, color: 'var(--primary)' }}>
                Cosine &ge; {(report.applied_cosine_threshold ?? ragThreshold).toFixed(2)} • Top-K={report.applied_top_k ?? ragTopK} • Chunk={report.applied_chunk_size ?? ragChunkSize}
              </div>
            </div>
          </div>
        )}

        {/* Warning Banner when incompatible dataset or SHA-256 alias mapping occurred */}
        {report?.warning_message && (
          <div style={{
            padding: '13px 16px',
            borderRadius: '10px',
            backgroundColor: 'var(--guardrail-bg)',
            border: '1px solid var(--guardrail-border)',
            color: 'var(--guardrail-text)',
            fontSize: '13px',
            display: 'flex',
            alignItems: 'flex-start',
            gap: '10px',
            lineHeight: 1.55
          }}>
            <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
            <div>
              <strong>{report.dataset_compatible === false ? 'Không tương thích phạm vi Ground-Truth:' : 'Thông báo ánh xạ tài liệu:'}</strong>{' '}
              {report.warning_message}
            </div>
          </div>
        )}

        {/* Summary Metric Cards */}
        {!isConfigMode && (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: '12px' }}>
            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '18px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '12.5px', marginBottom: '8px' }}>
                <Target size={15} style={{ color: 'var(--primary)' }} />
                <span>Độ bao phủ Recall@{report?.applied_top_k ?? ragTopK}</span>
              </div>
              <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                {report && report.dataset_compatible !== false ? `${report.recall_at_k}%` : '—'}
              </div>
              <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                Mục tiêu ISO-9126: &ge; 85%
              </div>
            </div>

            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '18px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '12.5px', marginBottom: '8px' }}>
                <FileCheck size={15} style={{ color: 'var(--primary)' }} />
                <span>Độ chính xác trích dẫn</span>
              </div>
              <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                {report && report.dataset_compatible !== false ? `${report.citation_accuracy}%` : '—'}
              </div>
              <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                Xác thực trực tiếp đến tên tài liệu & trang
              </div>
            </div>

            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '18px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '12.5px', marginBottom: '8px' }}>
                <ShieldCheck size={15} style={{ color: 'var(--success-text)' }} />
                <span>Tỷ lệ ảo giác (Hallucination)</span>
              </div>
              <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--success-text)', fontFamily: 'var(--font-mono)' }}>
                {report && report.dataset_compatible !== false ? `${report.hallucination_rate}%` : '—'}
              </div>
              <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                {report && report.dataset_compatible !== false
                  ? `Chặn câu bẫy: ${report.unanswerable_detection_rate}%`
                  : 'Bấm Run Live Review để đo'}
              </div>
            </div>

            <div style={{
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '18px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '12.5px', marginBottom: '8px' }}>
                <Zap size={15} style={{ color: 'var(--primary)' }} />
                <span>Độ trễ trung bình</span>
              </div>
              <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
                {report && report.dataset_compatible !== false ? `${report.mean_latency_ms} ms` : '—'}
              </div>
              <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                Mục tiêu: &le; 4000 ms
              </div>
            </div>
          </div>
        )}

        {/* Also show inline Hyperparameters card in Benchmark mode for quick tuning */}
        {!isConfigMode && configCard}

        {/* Full Per-Question Diagnostic Log Table ([Q01]..[Q25]) */}
        {report && report.details && report.details.length > 0 && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            overflow: 'hidden'
          }}>
            <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
              <span style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)' }}>
                Nhật Ký Kiểm Định Từng Câu Hỏi ({report.details.length} câu)
              </span>
              <span className="font-mono" style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Recall={report.recall_at_k}% | Citation={report.citation_accuracy}% | Hallucination={report.hallucination_rate}%
              </span>
            </div>

            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12.5px' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-color)', backgroundColor: 'var(--bg-main)', textAlign: 'left' }}>
                    <th style={{ padding: '10px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>MÃ CÂU</th>
                    <th style={{ padding: '10px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>CÂU HỎI</th>
                    <th style={{ padding: '10px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>RECALL</th>
                    <th style={{ padding: '10px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>CITATION</th>
                    <th style={{ padding: '10px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>KỲ VỌNG vs THỰC TẾ</th>
                    <th style={{ padding: '10px 14px', color: 'var(--text-muted)', fontWeight: 600, textAlign: 'right' }}>LATENCY</th>
                  </tr>
                </thead>
                <tbody>
                  {report.details.map((d) => {
                    const citedSummary = d.cited_pages && d.cited_pages.length > 0
                      ? d.cited_pages.map((p, idx) => `${d.cited_docs?.[idx] || '?'} (Tr.${p})`).join(', ')
                      : 'Không có trích dẫn';
                    const retPagesStr = d.retrieved_pages.length > 0
                      ? `Tr.${d.retrieved_pages.join(', Tr.')}`
                      : 'Không truy xuất';
                    return (
                      <tr key={d.question_id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                        <td className="font-mono" style={{ padding: '10px 14px', fontWeight: 700, color: 'var(--primary)', whiteSpace: 'nowrap' }}>
                          {d.question_id}
                        </td>
                        <td style={{ padding: '10px 14px', color: 'var(--text-main)', maxWidth: '300px' }}>
                          {d.question_text}
                        </td>
                        <td style={{ padding: '10px 14px', whiteSpace: 'nowrap' }}>
                          {d.is_unanswerable ? (
                            <span style={{
                              fontWeight: 600,
                              color: d.correctly_flagged_unanswerable ? 'var(--success-text)' : 'var(--danger-text)'
                            }}>
                              {d.correctly_flagged_unanswerable ? 'Chặn bẫy đạt' : 'Lỗi ảo giác'}
                            </span>
                          ) : (
                            <span style={{
                              fontWeight: 600,
                              color: d.recall_hit ? 'var(--success-text)' : 'var(--danger-text)'
                            }}>
                              {d.recall_hit ? 'Đạt' : 'Trượt'}
                            </span>
                          )}
                        </td>
                        <td style={{ padding: '10px 14px', whiteSpace: 'nowrap' }}>
                          {d.is_unanswerable ? (
                            <span style={{ color: 'var(--text-dim)' }}>N/A</span>
                          ) : (
                            <span style={{
                              fontWeight: 600,
                              color: d.citation_accuracy ? 'var(--success-text)' : 'var(--danger-text)'
                            }}>
                              {d.citation_accuracy ? 'Đạt' : 'Trượt'}
                            </span>
                          )}
                        </td>
                        <td className="font-mono" style={{ padding: '10px 14px', fontSize: '11.5px', color: 'var(--text-muted)' }}>
                          {d.is_unanswerable ? (
                            <span>Câu hỏi bẫy (ngoài giáo trình)</span>
                          ) : (
                            <div>
                              <div>Kỳ vọng: {d.expected_doc || '—'} (Tr.{d.expected_page})</div>
                              <div>Truy xuất: {retPagesStr} • Trích dẫn: {citedSummary}</div>
                            </div>
                          )}
                        </td>
                        <td className="font-mono" style={{ padding: '10px 14px', textAlign: 'right', color: 'var(--text-dim)', whiteSpace: 'nowrap' }}>
                          {d.latency_ms} ms
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
