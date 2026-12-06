import React, { useEffect, useState } from 'react';
import { X, FileText, Copy, Check, Bookmark, Eye, EyeOff, Loader2, ExternalLink } from 'lucide-react';
import { documentApi } from '../services/api';
import type { DocumentPageContent } from '../services/api';
import { renderHighlightedPageText } from '../utils/highlightText';

export interface CitationData {
  index?: number;
  documentId?: number;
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

const CitationDrawerInner: React.FC<{ citation: CitationData; onClose: () => void }> = ({
  citation,
  onClose,
}) => {
  const hasDocId = Boolean(citation.documentId);
  const [copied, setCopied] = useState(false);
  const [showPdfPreview, setShowPdfPreview] = useState(hasDocId);
  const [pdfBlobUrl, setPdfBlobUrl] = useState<string | null>(null);
  const [isLoadingPdf, setIsLoadingPdf] = useState(hasDocId);
  const [pdfError, setPdfError] = useState<string | null>(null);

  const [fullPageData, setFullPageData] = useState<DocumentPageContent | null>(null);
  const [isLoadingPage, setIsLoadingPage] = useState(hasDocId);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  // Fetch full page text & PDF blob on mount (keyed by citation)
  useEffect(() => {
    const docId = citation.documentId;
    if (!docId) return;

    let cancelled = false;
    let activeBlobUrl: string | null = null;

    documentApi
      .getDocumentPageContent(docId, citation.page)
      .then((res) => {
        if (!cancelled) setFullPageData(res);
      })
      .catch(() => {
        if (!cancelled) setFullPageData(null);
      })
      .finally(() => {
        if (!cancelled) setIsLoadingPage(false);
      });

    documentApi
      .fetchDocumentBlobUrl(docId)
      .then((url) => {
        if (!cancelled) {
          activeBlobUrl = url;
          setPdfBlobUrl(url);
        } else {
          window.URL.revokeObjectURL(url);
        }
      })
      .catch(() => {
        if (!cancelled) setPdfError('Không thể tải file PDF gốc từ máy chủ.');
      })
      .finally(() => {
        if (!cancelled) setIsLoadingPdf(false);
      });

    return () => {
      cancelled = true;
      if (activeBlobUrl) {
        window.URL.revokeObjectURL(activeBlobUrl);
      }
    };
  }, [citation.documentId, citation.page]);

  const displayedText = fullPageData?.full_text || citation.snippet;

  const handleCopy = () => {
    navigator.clipboard.writeText(displayedText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleTogglePdfPreview = async () => {
    if (showPdfPreview) {
      setShowPdfPreview(false);
      return;
    }
    if (!citation.documentId) {
      setPdfError('Không có mã định danh tài liệu gốc để mở trình xem PDF.');
      return;
    }
    setPdfError(null);
    setShowPdfPreview(true);
    if (pdfBlobUrl) return;

    setIsLoadingPdf(true);
    try {
      const url = await documentApi.fetchDocumentBlobUrl(citation.documentId);
      setPdfBlobUrl(url);
    } catch {
      setPdfError('Không thể tải file PDF gốc từ máy chủ.');
    } finally {
      setIsLoadingPdf(false);
    }
  };

  const cosinePercent = Math.min(100, Math.max(0, Math.round(citation.cosine * 100)));
  const pdfTargetUrl = pdfBlobUrl ? `${pdfBlobUrl}#page=${citation.page}` : null;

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
      <div
        className="citation-drawer-content"
        style={{ width: showPdfPreview ? 'min(760px, 100%)' : '480px' }}
      >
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
                Nội dung đầy đủ trang {citation.page} &amp; Trình xem PDF gốc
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
                Trang {citation.page}{fullPageData?.total_pages ? ` / ${fullPageData.total_pages}` : ''}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Độ tương đồng ngữ nghĩa:</span>
              <span className="font-mono" style={{ fontSize: '12.5px', fontWeight: 700, color: 'var(--primary)' }}>
                {cosinePercent}% ({citation.cosine.toFixed(3)})
              </span>
            </div>

            {citation.documentId && (
              <div style={{ display: 'flex', gap: '8px', paddingTop: '6px', borderTop: '1px solid var(--border-subtle)' }}>
                <button
                  type="button"
                  onClick={handleTogglePdfPreview}
                  className="btn-academic btn-primary"
                  style={{ flex: 1, padding: '7px 12px', fontSize: '12.5px' }}
                >
                  {showPdfPreview ? <EyeOff size={14} /> : <Eye size={14} />}
                  <span>{showPdfPreview ? 'Ẩn trình xem PDF' : `Xem trang PDF gốc (Trang ${citation.page})`}</span>
                </button>
                {pdfTargetUrl && (
                  <a
                    href={pdfTargetUrl}
                    target="_blank"
                    rel="noreferrer"
                    className="btn-academic btn-outline"
                    style={{ padding: '7px 10px', fontSize: '12.5px', textDecoration: 'none' }}
                    title="Mở PDF ở tab mới"
                  >
                    <ExternalLink size={14} />
                  </a>
                )}
              </div>
            )}
          </div>

          {/* Embedded PDF Viewer Panel */}
          {showPdfPreview && (
            <div style={{
              borderRadius: '10px',
              border: '1px solid var(--border-color)',
              backgroundColor: 'var(--bg-main)',
              overflow: 'hidden',
              minHeight: '380px',
              display: 'flex',
              flexDirection: 'column'
            }}>
              {isLoadingPdf ? (
                <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '13px', padding: '40px' }}>
                  <Loader2 size={18} className="animate-spin" />
                  <span>Đang tải file PDF gốc đến Trang {citation.page}...</span>
                </div>
              ) : pdfError ? (
                <div style={{ padding: '20px', color: 'var(--danger-text)', fontSize: '13px' }}>{pdfError}</div>
              ) : pdfTargetUrl ? (
                <iframe
                  key={`${citation.documentId}-${citation.page}-${pdfBlobUrl}`}
                  src={pdfTargetUrl}
                  title={`${citation.doc} - Trang ${citation.page}`}
                  style={{ width: '100%', height: '420px', border: 'none' }}
                />
              ) : null}
            </div>
          )}

          {/* Full Page Text Box (with highlighted citation match) */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12.5px', fontWeight: 600, color: 'var(--text-main)' }}>
                <Bookmark size={14} style={{ color: 'var(--primary)' }} />
                <span>
                  {fullPageData
                    ? `Toàn bộ nội dung Trang ${citation.page}`
                    : 'Nội dung trích dẫn nguyên văn'}
                </span>
              </div>
              <button
                type="button"
                onClick={handleCopy}
                className="btn-academic btn-outline"
                style={{ padding: '4px 10px', fontSize: '12px', height: '28px' }}
              >
                {copied ? (
                  <>
                    <Check size={13} style={{ color: 'var(--success-text)' }} />
                    <span style={{ color: 'var(--success-text)' }}>Đã chép</span>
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
              {isLoadingPage ? (
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '13px' }}>
                  <Loader2 size={15} className="animate-spin" />
                  <span>Đang tải toàn bộ nội dung Trang {citation.page}...</span>
                </div>
              ) : (
                renderHighlightedPageText(displayedText, citation.snippet)
              )}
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

export const CitationDrawer: React.FC<CitationDrawerProps> = ({ citation, onClose }) => {
  if (!citation) return null;
  return (
    <CitationDrawerInner
      key={`${citation.documentId ?? 'none'}-${citation.page}-${citation.chunkId}`}
      citation={citation}
      onClose={onClose}
    />
  );
};
