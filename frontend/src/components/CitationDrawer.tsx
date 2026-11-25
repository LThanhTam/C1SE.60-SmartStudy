import React, { useEffect } from 'react';
import { X, FileText, Copy, Check, Bookmark } from 'lucide-react';

export interface CitationData {
  index?: number;
  doc: string;
  page: number;
  chunkId: string;
  cosine: number;
  snippet: string;
}

interface CitationDrawerProps {
  citation: CitationData | null;
  onClose: () => void;
}

export const CitationDrawer: React.FC<CitationDrawerProps> = ({ citation, onClose }) => {
  const [copied, setCopied] = React.useState(false);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  if (!citation) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(citation.snippet);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const cosinePercent = Math.min(100, Math.max(0, Math.round(citation.cosine * 100)));

  return (
    <div
      className="citation-drawer-backdrop"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      role="dialog"
      aria-modal="true"
      aria-label="Căn cứ và trích dẫn bài giảng"
    >
      <div className="citation-drawer-content">
        {/* Drawer Header */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '18px 20px',
          borderBottom: '1px solid var(--border-color)',
          backgroundColor: 'var(--bg-surface)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{
              width: '32px',
              height: '32px',
              borderRadius: '8px',
              backgroundColor: 'var(--primary-subtle)',
              color: 'var(--primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <FileText size={18} />
            </div>
            <div>
              <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Căn Cứ Trích Dẫn Bài Giảng
              </h3>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Truy vết nguồn gốc tài liệu học thuật (Ground-Truth)
              </span>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="btn-academic btn-subtle"
            style={{ width: '32px', height: '32px', padding: 0 }}
            title="Đóng (Phím ESC)"
            aria-label="Đóng"
          >
            <X size={16} />
          </button>
        </div>

        {/* Drawer Body */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '20px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* Metadata Card */}
          <div style={{
            backgroundColor: 'var(--bg-main)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '14px 16px',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '8px' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Tên file tài liệu:</span>
              <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', textAlign: 'right', wordBreak: 'break-all' }}>
                {citation.doc}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Vị trí trang slide:</span>
              <span style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '12.5px',
                fontWeight: 600,
                color: 'var(--primary)',
                backgroundColor: 'var(--primary-subtle)',
                padding: '2px 8px',
                borderRadius: '6px'
              }}>
                Trang {citation.page}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Mã phân đoạn (Chunk ID):</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', color: 'var(--text-sub)' }}>
                {citation.chunkId}
              </span>
            </div>
          </div>

          {/* Cosine Similarity Bar */}
          <div style={{
            backgroundColor: 'var(--bg-main)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '14px 16px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <span style={{ fontSize: '12.5px', fontWeight: 500, color: 'var(--text-muted)' }}>
                Độ tương đồng ngữ nghĩa (Cosine):
              </span>
              <span style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '13px',
                fontWeight: 700,
                color: cosinePercent >= 80 ? 'var(--primary)' : 'var(--text-main)'
              }}>
                {cosinePercent}% ({citation.cosine.toFixed(3)})
              </span>
            </div>
            <div style={{
              width: '100%',
              height: '8px',
              backgroundColor: 'var(--border-subtle)',
              borderRadius: '9999px',
              overflow: 'hidden'
            }}>
              <div
                style={{
                  height: '100%',
                  width: `${cosinePercent}%`,
                  backgroundColor: 'var(--primary)',
                  borderRadius: '9999px',
                  transition: 'width 0.4s ease'
                }}
              />
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: 'var(--text-dim)', marginTop: '6px' }}>
              <span>Ngưỡng lọc tối thiểu: 55%</span>
              <span>Độ khớp cao</span>
            </div>
          </div>

          {/* Verbatim Snippet Box */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12.5px', fontWeight: 600, color: 'var(--text-main)' }}>
                <Bookmark size={14} className="text-blue-500" />
                <span>Nội dung trích dẫn nguyên văn</span>
              </div>
              <button
                type="button"
                onClick={handleCopy}
                className="btn-academic btn-outline"
                style={{ padding: '4px 10px', fontSize: '12px', height: '28px' }}
              >
                {copied ? (
                  <>
                    <Check size={13} style={{ color: '#10b981' }} />
                    <span style={{ color: '#10b981' }}>Đã chép</span>
                  </>
                ) : (
                  <>
                    <Copy size={13} />
                    <span>Sao chép</span>
                  </>
                )}
              </button>
            </div>

            <div style={{
              backgroundColor: 'var(--code-bg)',
              border: '1px solid var(--code-border)',
              borderRadius: '10px',
              padding: '16px',
              color: 'var(--code-text)',
              fontSize: '13.5px',
              lineHeight: 1.65,
              whiteSpace: 'pre-wrap',
              wordBreak: 'break-word',
              fontFamily: 'var(--font-sans)'
            }}>
              {citation.snippet}
            </div>
          </div>
        </div>

        {/* Drawer Footer */}
        <div style={{
          padding: '14px 20px',
          borderTop: '1px solid var(--border-color)',
          backgroundColor: 'var(--bg-surface)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
            Nhấn <kbd style={{ padding: '2px 5px', borderRadius: '4px', border: '1px solid var(--border-color)', backgroundColor: 'var(--bg-main)', fontFamily: 'var(--font-mono)', fontSize: '11px' }}>ESC</kbd> để đóng
          </span>
          <button
            type="button"
            onClick={onClose}
            className="btn-academic btn-primary"
            style={{ padding: '6px 14px', fontSize: '13px' }}
          >
            Đã hiểu
          </button>
        </div>
      </div>
    </div>
  );
};
