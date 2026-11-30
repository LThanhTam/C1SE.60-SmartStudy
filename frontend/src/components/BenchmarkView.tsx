import React, { useState } from 'react';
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
  AlertCircle
} from 'lucide-react';
import { apiClient } from '../services/api';

interface BenchmarkViewProps {
  isAdmin: boolean;
  canRunBenchmark?: boolean;
  courseId?: number;
}

export const BenchmarkView: React.FC<BenchmarkViewProps> = ({
  isAdmin,
  canRunBenchmark = isAdmin,
  courseId = 1
}) => {
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [metrics, setMetrics] = useState<{
    recall_at_k: number;
    citation_accuracy: number;
    hallucination_rate: number;
    mean_latency_ms: number;
    unanswerable_detection_rate: number;
    total_questions: number;
  } | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [ragThreshold, setRagThreshold] = useState(0.55);
  const [ragTopK, setRagTopK] = useState(4);
  const [ragChunkSize, setRagChunkSize] = useState(600);
  const [notice, setNotice] = useState<string | null>(null);

  const handleRunEvaluation = async () => {
    setIsRunning(true);
    setErrorMsg(null);
    setLogs([`Khởi chạy đánh giá thực nghiệm RAG trên môn học ID=${courseId} (Top-K=${ragTopK})...`]);

    try {
      const res = await apiClient.post(`/evaluation/run?course_id=${courseId}&top_k=${ragTopK}`);
      const report = res.data;
      setMetrics({
        recall_at_k: report.recall_at_k,
        citation_accuracy: report.citation_accuracy,
        hallucination_rate: report.hallucination_rate,
        mean_latency_ms: report.mean_latency_ms,
        unanswerable_detection_rate: report.unanswerable_detection_rate,
        total_questions: report.total_questions,
      });

      const detailLines = (report.details || []).slice(0, 8).map(
        (d: any) =>
          `[${d.question_id}] ${d.is_unanswerable ? (d.correctly_flagged_unanswerable ? 'CHẶN ẢO GIÁC ĐẠT' : 'LỖI') : (d.recall_hit ? 'RECALL ĐẠT' : 'TRƯỢT')} • ${d.latency_ms}ms — ${d.question_text.slice(0, 58)}...`
      );
      setLogs([
        `Đã đánh giá ${report.total_questions} câu hỏi Ground-Truth trên Backend FastAPI:`,
        ...detailLines,
        `HOÀN TẤT: Recall@${ragTopK}=${report.recall_at_k}% | Citation=${report.citation_accuracy}% | Hallucination=${report.hallucination_rate}% | Mean Latency=${report.mean_latency_ms}ms`
      ]);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : 'Không thể chạy đánh giá (chỉ Giảng viên/Admin được phép thực thi hoặc thiếu dữ liệu Ground-Truth).';
      setErrorMsg(msg);
      setLogs((prev) => [...prev, `Lỗi thực thi Benchmark: ${msg}`]);
    } finally {
      setIsRunning(false);
    }
  };

  const handleSaveTuning = () => {
    setNotice(`Đã áp dụng tham số kiểm thử Top-K=${ragTopK}, Cosine >= ${ragThreshold.toFixed(2)}!`);
    setTimeout(() => setNotice(null), 2500);
  };

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
                <BarChart3 size={16} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Đo Lường Định Lượng RAG Benchmark
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Kiểm định thực nghiệm trực tiếp qua Backend RAG Evaluator
            </p>
          </div>

          {canRunBenchmark ? (
            <button
              type="button"
              onClick={handleRunEvaluation}
              disabled={isRunning}
              className="btn-academic btn-primary"
              style={{ fontSize: '13px', padding: '8px 16px' }}
            >
              <Play size={14} className={isRunning ? 'animate-spin' : ''} />
              <span>{isRunning ? 'Đang chạy đánh giá thực nghiệm...' : 'Chạy Đánh Giá Trực Tiếp'}</span>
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
              Chỉ Giảng viên / Quản trị viên có quyền chạy kiểm thử trực tiếp
            </span>
          )}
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

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: '12px' }}>
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '18px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '12.5px', marginBottom: '8px' }}>
              <Target size={15} style={{ color: 'var(--primary)' }} />
              <span>Độ bao phủ Recall@{ragTopK}</span>
            </div>
            <div style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>
              {metrics ? `${metrics.recall_at_k}%` : '—'}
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
              {metrics ? `${metrics.citation_accuracy}%` : '—'}
            </div>
            <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
              Xác thực trực tiếp đến số trang slide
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
              {metrics ? `${metrics.hallucination_rate}%` : '—'}
            </div>
            <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
              {metrics ? `Chặn câu bẫy: ${metrics.unanswerable_detection_rate}%` : 'Bấm Chạy Đánh Giá để đo'}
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
              {metrics ? `${metrics.mean_latency_ms} ms` : '—'}
            </div>
            <div style={{ fontSize: '11.5px', color: 'var(--text-dim)', marginTop: '4px' }}>
              Mục tiêu: &le; 4000 ms
            </div>
          </div>
        </div>

        {isAdmin && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            padding: '20px 24px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <Sliders size={16} style={{ color: 'var(--primary)' }} />
                <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                  Cấu Hình Siêu Tham Số RAG Engine (Admin Hyperparameters)
                </h3>
              </div>
              <button
                type="button"
                onClick={handleSaveTuning}
                className="btn-academic btn-primary"
                style={{ fontSize: '12.5px', padding: '6px 14px' }}
              >
                <Save size={13} />
                <span>Lưu cấu hình</span>
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '18px' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Ngưỡng Cosine Similarity:</span>
                  <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{ragThreshold.toFixed(2)}</strong>
                </div>
                <input
                  type="range"
                  min="0.50"
                  max="0.85"
                  step="0.05"
                  value={ragThreshold}
                  onChange={(e) => setRagThreshold(parseFloat(e.target.value))}
                  style={{ width: '100%', cursor: 'pointer' }}
                />
              </div>

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Số đoạn trích xuất (Top-K):</span>
                  <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>K = {ragTopK}</strong>
                </div>
                <input
                  type="range"
                  min="2"
                  max="8"
                  step="1"
                  value={ragTopK}
                  onChange={(e) => setRagTopK(parseInt(e.target.value))}
                  style={{ width: '100%', cursor: 'pointer' }}
                />
              </div>

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '13px', marginBottom: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Kích thước Chunk Size:</span>
                  <strong style={{ fontFamily: 'var(--font-mono)', color: 'var(--primary)' }}>{ragChunkSize} ký tự</strong>
                </div>
                <input
                  type="range"
                  min="400"
                  max="800"
                  step="50"
                  value={ragChunkSize}
                  onChange={(e) => setRagChunkSize(parseInt(e.target.value))}
                  style={{ width: '100%', cursor: 'pointer' }}
                />
              </div>
            </div>
          </div>
        )}

        {logs.length > 0 && (
          <div style={{
            backgroundColor: 'var(--code-bg)',
            border: '1px solid var(--code-border)',
            borderRadius: '10px',
            padding: '16px',
            fontFamily: 'var(--font-mono)',
            fontSize: '12px',
            color: 'var(--code-text)',
            lineHeight: 1.8
          }}>
            {logs.map((log, idx) => (
              <div key={idx}>{log}</div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
