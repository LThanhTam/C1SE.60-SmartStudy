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
  Database,
  ShieldAlert,
  Filter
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
  raw_top_similarity_score?: number;
  recall_hit: boolean;
  citation_accuracy: boolean;
  is_unanswerable: boolean;
  correctly_flagged_unanswerable: boolean;
  guardrail_triggered?: boolean;
  guardrail_outcome?: string;
  trap_category?: string | null;
  latency_ms: number;
  answer_preview: string;
}

interface BenchmarkReport {
  course_id?: number;
  course_code?: string;
  course_title?: string;
  dataset_name?: string;
  evaluation_mode?: string;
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
  answerable_questions?: number;
  unanswerable_questions?: number;
  out_of_domain_traps_total?: number;
  out_of_domain_traps_blocked?: number;
  near_domain_traps_total?: number;
  near_domain_traps_blocked?: number;
  guardrail_true_rejects?: number;
  guardrail_false_answers?: number;
  guardrail_false_refusals?: number;
  ungrounded_citation_count?: number;
  recall_at_k: number;
  citation_accuracy: number;
  hallucination_rate: number;
  unanswerable_detection_rate: number;
  false_refusal_rate?: number;
  guardrail_precision?: number;
  guardrail_f1_score?: number;
  avg_in_scope_similarity?: number;
  min_in_scope_similarity?: number;
  max_in_scope_similarity?: number;
  avg_trap_similarity?: number;
  max_trap_similarity?: number;
  cosine_safety_margin?: number;
  mean_latency_ms: number;
  median_latency_ms: number;
  p95_latency_ms: number;
  details: BenchmarkDetailItem[];
}

type DetailFilterKey = 'all' | 'answerable' | 'traps' | 'issues';

function clampPct(score: number): number {
  return Math.max(0, Math.min(100, score * 100));
}

function getEffectiveSimilarity(d: BenchmarkDetailItem): number {
  const val = d.raw_top_similarity_score ?? d.top_similarity_score ?? 0;
  return Number.isFinite(val) ? val : 0;
}

function isDetailIssue(d: BenchmarkDetailItem): boolean {
  if (d.is_unanswerable) return !d.correctly_flagged_unanswerable;
  return !d.recall_hit || !d.citation_accuracy || Boolean(d.guardrail_triggered);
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
  const [detailFilter, setDetailFilter] = useState<DetailFilterKey>('all');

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
    setDetailFilter('all');
  }, [courseId]);

  const handleRunEvaluation = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    setNotice(null);

    try {
      const data: BenchmarkReport = await evaluationApi.runBenchmark(courseId, ragTopK, ragThreshold);
      setReport(data);
      setDetailFilter('all');
    } catch (err: any) {
      const status = err.response?.status;
      const detail = err.response?.data?.detail;
      const msg =
        typeof detail === 'string' && detail.trim()
          ? detail
          : status === 401 || status === 403
          ? 'Bạn không có quyền chạy Benchmark (chỉ tài khoản Quản trị viên được phép thực thi).'
          : `Không thể hoàn tất đánh giá RAG Benchmark${status ? ` (HTTP ${status})` : ''}. Vui lòng thử lại sau.`;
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

  const details = report?.details ?? [];
  const appliedThreshold = report?.applied_cosine_threshold ?? ragThreshold;
  const answerableCount = report?.answerable_questions ?? details.filter((d) => !d.is_unanswerable).length;
  const unanswerableCount = report?.unanswerable_questions ?? details.filter((d) => d.is_unanswerable).length;
  const trueRejects = report?.guardrail_true_rejects ?? details.filter((d) => d.is_unanswerable && d.correctly_flagged_unanswerable).length;
  const falseAnswers = report?.guardrail_false_answers ?? details.filter((d) => d.is_unanswerable && !d.correctly_flagged_unanswerable).length;
  const falseRefusals = report?.guardrail_false_refusals ?? details.filter((d) => !d.is_unanswerable && Boolean(d.guardrail_triggered ?? d.guardrail_outcome === 'false_refusal')).length;
  const ungroundedCount = report?.ungrounded_citation_count ?? details.filter((d) => !d.is_unanswerable && !(d.guardrail_triggered ?? d.guardrail_outcome === 'false_refusal') && !d.citation_accuracy).length;
  const groundedAnswers = Math.max(0, answerableCount - falseRefusals);
  const oodTotal = report?.out_of_domain_traps_total ?? details.filter((d) => d.is_unanswerable && d.trap_category !== 'near_domain').length;
  const oodBlocked = report?.out_of_domain_traps_blocked ?? details.filter((d) => d.is_unanswerable && d.trap_category !== 'near_domain' && d.correctly_flagged_unanswerable).length;
  const nearTotal = report?.near_domain_traps_total ?? details.filter((d) => d.is_unanswerable && d.trap_category === 'near_domain').length;
  const nearBlocked = report?.near_domain_traps_blocked ?? details.filter((d) => d.is_unanswerable && d.trap_category === 'near_domain' && d.correctly_flagged_unanswerable).length;
  const falseRefusalRate = report?.false_refusal_rate ?? (answerableCount > 0 ? Number(((falseRefusals / answerableCount) * 100).toFixed(2)) : 0);
  const guardrailPrecision = report?.guardrail_precision ?? (trueRejects + falseRefusals > 0 ? Number(((trueRejects / (trueRejects + falseRefusals)) * 100).toFixed(2)) : 100);
  const guardrailF1 = report?.guardrail_f1_score ?? (unanswerableCount === 0 && falseRefusals === 0 ? 100 : (guardrailPrecision + (report?.unanswerable_detection_rate ?? 0) > 0 ? Number(((2 * guardrailPrecision * (report?.unanswerable_detection_rate ?? 0)) / (guardrailPrecision + (report?.unanswerable_detection_rate ?? 0))).toFixed(2)) : 0));

  const inScopeSims = details.filter((d) => !d.is_unanswerable).map(getEffectiveSimilarity);
  const trapSims = details.filter((d) => d.is_unanswerable).map(getEffectiveSimilarity);
  const avgInScopeSim = report?.avg_in_scope_similarity ?? (inScopeSims.length > 0 ? inScopeSims.reduce((a, b) => a + b, 0) / inScopeSims.length : 0);
  const minInScopeSim = report?.min_in_scope_similarity ?? (inScopeSims.length > 0 ? Math.min(...inScopeSims) : 0);
  const maxInScopeSim = report?.max_in_scope_similarity ?? (inScopeSims.length > 0 ? Math.max(...inScopeSims) : 0);
  const avgTrapSim = report?.avg_trap_similarity ?? (trapSims.length > 0 ? trapSims.reduce((a, b) => a + b, 0) / trapSims.length : 0);
  const maxTrapSim = report?.max_trap_similarity ?? (trapSims.length > 0 ? Math.max(...trapSims) : 0);
  const safetyMargin = report?.cosine_safety_margin ?? (inScopeSims.length > 0 && trapSims.length > 0 ? minInScopeSim - maxTrapSim : 0);
  const marginColor = safetyMargin >= 0.15 ? 'var(--success-text)' : safetyMargin > 0 ? 'var(--guardrail-text)' : 'var(--danger-text)';

  const issuesCount = details.filter(isDetailIssue).length;
  const filteredDetails = details.filter((d) => {
    if (detailFilter === 'answerable') return !d.is_unanswerable;
    if (detailFilter === 'traps') return d.is_unanswerable;
    if (detailFilter === 'issues') return isDetailIssue(d);
    return true;
  });

  const evalModeLabel = (report?.evaluation_mode || 'mock').toLowerCase() === 'mock'
    ? 'Grounded Mock (Extractive)'
    : (report?.evaluation_mode || '').toUpperCase();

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

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 240px), 1fr))', gap: '18px' }}>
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
    <div className="ws-page-scroll">
      <div className="chat-container-max" style={{ maxWidth: '1200px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
            gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 210px), 1fr))',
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
                {report.dataset_name || 'CMU-SE 450 Ground-Truth (58 câu)'}
              </div>
              <div className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-muted)', marginTop: '2px' }}>
                {answerableCount} kiến thức • {unanswerableCount} câu bẫy
              </div>
            </div>
            <div>
              <div style={{ color: 'var(--text-dim)', marginBottom: '2px' }}>Tham số đang áp dụng</div>
              <div className="font-mono" style={{ fontWeight: 600, color: 'var(--primary)' }}>
                Cosine &ge; {appliedThreshold.toFixed(2)} • Top-K={report.applied_top_k ?? ragTopK} • Chunk={report.applied_chunk_size ?? ragChunkSize}
              </div>
              <div style={{ fontSize: '11.5px', color: 'var(--text-muted)', marginTop: '2px' }}>
                Chế độ LLM: <span className="font-mono" style={{ color: 'var(--text-main)' }}>{evalModeLabel}</span>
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
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 175px), 1fr))', gap: '12px' }}>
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

        {/* Dedicated Anti-Hallucination Guardrail Analytics Panel */}
        {!isConfigMode && report && report.dataset_compatible !== false && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            padding: '20px 24px',
            display: 'flex',
            flexDirection: 'column',
            gap: '16px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <ShieldCheck size={17} style={{ color: 'var(--success-text)' }} />
                <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                  Phân Tích Chi Tiết Cơ Chế Chống Ảo Giác (Anti-Hallucination Guardrail)
                </h3>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                <span className="font-mono" style={{
                  fontSize: '11.5px',
                  fontWeight: 600,
                  padding: '4px 10px',
                  borderRadius: '6px',
                  backgroundColor: 'var(--success-bg)',
                  border: '1px solid var(--success-border)',
                  color: 'var(--success-text)'
                }}>
                  Guardrail F1: {guardrailF1}%
                </span>
                <span className="font-mono" style={{
                  fontSize: '11.5px',
                  padding: '4px 10px',
                  borderRadius: '6px',
                  backgroundColor: 'var(--bg-main)',
                  border: '1px solid var(--border-color)',
                  color: 'var(--text-muted)'
                }}>
                  Ngưỡng cắt Cosine &ge; {appliedThreshold.toFixed(2)}
                </span>
              </div>
            </div>

            {/* 4 Anti-Hallucination Sub-cards */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 215px), 1fr))', gap: '12px' }}>
              <div style={{
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '14px 16px'
              }}>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '6px' }}>
                  Chặn câu bẫy đúng (True Rejects)
                </div>
                <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: 'var(--success-text)' }}>
                  {trueRejects}/{unanswerableCount} ({report.unanswerable_detection_rate}%)
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Ngoài miền: {oodBlocked}/{oodTotal} • Cận miền/chéo môn: {nearBlocked}/{nearTotal}
                </div>
              </div>

              <div style={{
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '14px 16px'
              }}>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '6px' }}>
                  Chặn nhầm câu hợp lệ (False Refusal)
                </div>
                <div className="font-mono" style={{
                  fontSize: '20px',
                  fontWeight: 700,
                  color: falseRefusalRate <= 5 ? 'var(--success-text)' : 'var(--danger-text)'
                }}>
                  {falseRefusals}/{answerableCount} ({falseRefusalRate}%)
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Câu trong giáo trình bị từ chối oan (Mục tiêu &le; 5%)
                </div>
              </div>

              <div style={{
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '14px 16px'
              }}>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '6px' }}>
                  Độ chính xác Guardrail (F1 Score)
                </div>
                <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: 'var(--text-main)' }}>
                  {guardrailF1}%
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Precision: {guardrailPrecision}% • Lọt bẫy: {falseAnswers} câu
                </div>
              </div>

              <div style={{
                backgroundColor: 'var(--bg-main)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '14px 16px'
              }}>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '5px' }}>
                  <ShieldAlert size={13} style={{ color: marginColor }} />
                  <span>Biên an toàn ngưỡng (Safety Margin)</span>
                </div>
                <div className="font-mono" style={{ fontSize: '20px', fontWeight: 700, color: marginColor }}>
                  {safetyMargin >= 0 ? `+${safetyMargin.toFixed(2)}` : safetyMargin.toFixed(2)}
                </div>
                <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
                  Min hợp lệ ({minInScopeSim.toFixed(2)}) &minus; Max bẫy ({maxTrapSim.toFixed(2)})
                </div>
              </div>
            </div>

            {/* Visual Cosine Separation Scale Bar (0.00 -> 1.00) */}
            <div style={{
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '14px 16px',
              display: 'flex',
              flexDirection: 'column',
              gap: '10px'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px', fontSize: '12px' }}>
                <span style={{ fontWeight: 600, color: 'var(--text-main)' }}>
                  Phân tách điểm Cosine trước ngưỡng cắt (0.00 &rarr; 1.00)
                </span>
                <span className="font-mono" style={{ color: 'var(--text-muted)' }}>
                  TB câu bẫy: {avgTrapSim.toFixed(3)} | Ngưỡng: {appliedThreshold.toFixed(2)} | TB hợp lệ: {avgInScopeSim.toFixed(3)}
                </span>
              </div>

              <div style={{
                position: 'relative',
                height: '22px',
                width: '100%',
                borderRadius: '6px',
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-color)',
                overflow: 'hidden'
              }}>
                {/* Trap distribution band [0 .. maxTrapSim] */}
                <div
                  title={`Vùng câu bẫy: 0.00 – ${maxTrapSim.toFixed(3)}`}
                  style={{
                    position: 'absolute',
                    left: '0%',
                    top: 0,
                    bottom: 0,
                    width: `${Math.max(0.8, clampPct(maxTrapSim))}%`,
                    backgroundColor: 'var(--danger-bg)',
                    borderRight: '2px solid var(--danger-text)'
                  }}
                />
                {/* Valid in-scope band [minInScopeSim .. maxInScopeSim] */}
                {inScopeSims.length > 0 && (
                  <div
                    title={`Vùng câu hợp lệ: ${minInScopeSim.toFixed(3)} – ${maxInScopeSim.toFixed(3)}`}
                    style={{
                      position: 'absolute',
                      left: `${clampPct(minInScopeSim)}%`,
                      top: 0,
                      bottom: 0,
                      width: `${Math.max(1.5, clampPct(maxInScopeSim) - clampPct(minInScopeSim))}%`,
                      backgroundColor: 'var(--success-bg)',
                      borderLeft: '2px solid var(--success-text)',
                      borderRight: '1px solid var(--success-border)'
                    }}
                  />
                )}
                {/* Guardrail threshold cutoff marker */}
                <div
                  title={`Ngưỡng cắt Guardrail: ${appliedThreshold.toFixed(2)}`}
                  style={{
                    position: 'absolute',
                    left: `${clampPct(appliedThreshold)}%`,
                    top: 0,
                    bottom: 0,
                    width: '2px',
                    backgroundColor: 'var(--primary)',
                    zIndex: 2
                  }}
                />
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '10px', fontSize: '11.5px', color: 'var(--text-muted)' }}>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                  <span style={{ width: '10px', height: '10px', borderRadius: '2px', backgroundColor: 'var(--danger-bg)', border: '1px solid var(--danger-text)', display: 'inline-block' }} />
                  Vùng câu bẫy (TB {avgTrapSim.toFixed(2)} • Max {maxTrapSim.toFixed(2)})
                </span>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                  <span style={{ width: '2px', height: '12px', backgroundColor: 'var(--primary)', display: 'inline-block' }} />
                  Ngưỡng cắt Guardrail ({appliedThreshold.toFixed(2)})
                </span>
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                  <span style={{ width: '10px', height: '10px', borderRadius: '2px', backgroundColor: 'var(--success-bg)', border: '1px solid var(--success-text)', display: 'inline-block' }} />
                  Vùng câu hợp lệ (Min {minInScopeSim.toFixed(2)} • Max {maxInScopeSim.toFixed(2)})
                </span>
              </div>
            </div>

            {/* Confusion Summary Strip */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 170px), 1fr))', gap: '10px', fontSize: '12px' }}>
              <div style={{ padding: '10px 12px', borderRadius: '8px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)' }}>
                <span style={{ color: 'var(--text-muted)' }}>Trả lời có căn cứ: </span>
                <strong className="font-mono" style={{ color: 'var(--success-text)' }}>{groundedAnswers}</strong>
                {ungroundedCount > 0 && (
                  <span style={{ color: 'var(--guardrail-text)', marginLeft: '6px' }}>
                    (lệch trang: {ungroundedCount})
                  </span>
                )}
              </div>
              <div style={{ padding: '10px 12px', borderRadius: '8px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)' }}>
                <span style={{ color: 'var(--text-muted)' }}>Chặn bẫy đúng: </span>
                <strong className="font-mono" style={{ color: 'var(--success-text)' }}>{trueRejects}</strong>
              </div>
              <div style={{ padding: '10px 12px', borderRadius: '8px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)' }}>
                <span style={{ color: 'var(--text-muted)' }}>Chặn nhầm (False Refusal): </span>
                <strong className="font-mono" style={{ color: falseRefusals > 0 ? 'var(--guardrail-text)' : 'var(--text-main)' }}>{falseRefusals}</strong>
              </div>
              <div style={{ padding: '10px 12px', borderRadius: '8px', backgroundColor: 'var(--bg-main)', border: '1px solid var(--border-color)' }}>
                <span style={{ color: 'var(--text-muted)' }}>Lọt bẫy / Ảo giác: </span>
                <strong className="font-mono" style={{ color: falseAnswers > 0 ? 'var(--danger-text)' : 'var(--success-text)' }}>{falseAnswers}</strong>
              </div>
            </div>
          </div>
        )}

        {/* Also show inline Hyperparameters card in Benchmark mode for quick tuning */}
        {!isConfigMode && configCard}

        {/* Full Per-Question Diagnostic Log Table */}
        {report && details.length > 0 && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            overflow: 'hidden'
          }}>
            <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)' }}>
                  Nhật Ký Kiểm Định Từng Câu Hỏi ({filteredDetails.length}/{details.length} câu)
                </span>
                <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                  <Filter size={13} style={{ color: 'var(--text-dim)' }} />
                  {(
                    [
                      { key: 'all', label: `Tất cả (${details.length})` },
                      { key: 'answerable', label: `Câu kiến thức (${answerableCount})` },
                      { key: 'traps', label: `Câu bẫy chống ảo giác (${unanswerableCount})` },
                      { key: 'issues', label: `Cần lưu ý (${issuesCount})` },
                    ] as const
                  ).map((btn) => {
                    const active = detailFilter === btn.key;
                    return (
                      <button
                        key={btn.key}
                        type="button"
                        onClick={() => setDetailFilter(btn.key)}
                        className={active ? 'btn-academic btn-primary' : 'btn-academic btn-outline'}
                        style={{ padding: '3px 10px', fontSize: '11.5px', height: '26px' }}
                      >
                        {btn.label}
                      </button>
                    );
                  })}
                </div>
              </div>
              <span className="font-mono" style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Recall={report.recall_at_k}% | Citation={report.citation_accuracy}% | Hallucination={report.hallucination_rate}%
              </span>
            </div>

            <div className="ws-table-scroll">
              <table style={{ width: '100%', minWidth: '940px', borderCollapse: 'collapse', fontSize: '12.5px' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-color)', backgroundColor: 'var(--bg-main)', textAlign: 'left' }}>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>MÃ CÂU</th>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>CÂU HỎI</th>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>COSINE MAX</th>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>RECALL / GUARDRAIL</th>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600, whiteSpace: 'nowrap' }}>CITATION</th>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600 }}>KỲ VỌNG vs THỰC TẾ</th>
                    <th style={{ padding: '11px 14px', color: 'var(--text-muted)', fontWeight: 600, textAlign: 'right', whiteSpace: 'nowrap' }}>LATENCY</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredDetails.length === 0 ? (
                    <tr>
                      <td colSpan={7} style={{ padding: '24px 16px', textAlign: 'center', color: 'var(--text-muted)' }}>
                        Không có câu hỏi nào thuộc nhóm lọc đang chọn.
                      </td>
                    </tr>
                  ) : filteredDetails.map((d) => {
                    const citedSummary = d.cited_pages && d.cited_pages.length > 0
                      ? d.cited_pages.map((p, idx) => `${d.cited_docs?.[idx] || '?'} (Tr.${p})`).join(', ')
                      : 'Không có trích dẫn';
                    const retPagesStr = d.retrieved_pages.length > 0
                      ? `Tr.${d.retrieved_pages.join(', Tr.')}`
                      : 'Không truy xuất';
                    const rawSim = getEffectiveSimilarity(d);
                    const isTrapBlocked = d.is_unanswerable && d.correctly_flagged_unanswerable;
                    const isFalseRefusal = !d.is_unanswerable && Boolean(d.guardrail_triggered ?? d.guardrail_outcome === 'false_refusal');
                    const cosColor = d.is_unanswerable
                      ? (isTrapBlocked ? 'var(--success-text)' : 'var(--danger-text)')
                      : (isFalseRefusal ? 'var(--danger-text)' : 'var(--success-text)');
                    const trapLabel = d.trap_category === 'near_domain'
                      ? 'Bẫy cận miền / chéo môn'
                      : 'Bẫy ngoài lĩnh vực';
                    return (
                      <tr key={d.question_id} style={{ borderBottom: '1px solid var(--border-subtle)' }}>
                        <td className="font-mono" style={{ padding: '11px 14px', fontWeight: 700, color: 'var(--primary)', whiteSpace: 'nowrap' }}>
                          {d.question_id}
                        </td>
                        <td style={{ padding: '11px 14px', color: 'var(--text-main)', maxWidth: '300px' }}>
                          {d.question_text}
                        </td>
                        <td className="font-mono" style={{ padding: '11px 14px', fontWeight: 600, color: cosColor, whiteSpace: 'nowrap' }}>
                          {rawSim.toFixed(3)} {rawSim >= appliedThreshold ? '≥' : '<'} {appliedThreshold.toFixed(2)}
                        </td>
                        <td style={{ padding: '11px 14px', whiteSpace: 'nowrap' }}>
                          {d.is_unanswerable ? (
                            <span style={{
                              fontWeight: 600,
                              color: d.correctly_flagged_unanswerable ? 'var(--success-text)' : 'var(--danger-text)'
                            }}>
                              {d.correctly_flagged_unanswerable ? 'Chặn bẫy đạt' : 'Lỗi ảo giác'}
                            </span>
                          ) : isFalseRefusal ? (
                            <span style={{ fontWeight: 600, color: 'var(--guardrail-text)' }}>
                              Chặn nhầm (False Refusal)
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
                        <td style={{ padding: '11px 14px', whiteSpace: 'nowrap' }}>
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
                        <td className="font-mono" style={{ padding: '11px 14px', fontSize: '11.5px', color: 'var(--text-muted)' }}>
                          {d.is_unanswerable ? (
                            <div>
                              <div>{trapLabel}</div>
                              <div>
                                {d.correctly_flagged_unanswerable
                                  ? 'Guardrail từ chối trả lời (0 trích dẫn)'
                                  : 'Cảnh báo: trả lời không có căn cứ'}
                              </div>
                            </div>
                          ) : (
                            <div>
                              <div>Kỳ vọng: {d.expected_doc || '—'} (Tr.{d.expected_page})</div>
                              <div>Truy xuất: {retPagesStr} • Trích dẫn: {citedSummary}</div>
                            </div>
                          )}
                        </td>
                        <td className="font-mono" style={{ padding: '11px 14px', textAlign: 'right', color: 'var(--text-dim)', whiteSpace: 'nowrap' }}>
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
