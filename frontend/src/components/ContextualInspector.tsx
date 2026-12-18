import React, { useEffect, useState } from 'react';
import {
  X,
  FileText,
  Copy,
  Check,
  Eye,
  ChevronLeft,
  ChevronRight,
  Loader2
} from 'lucide-react';
import { renderHighlightedPageText } from '../utils/highlightText';
import type { CitationData } from './CitationDrawer';
import type { SourceDocumentItem } from './SourcesPanel';
import { documentApi } from '../services/api';
import type { DocumentPageContent } from '../services/api';

interface ContextualInspectorProps {
  isOpen: boolean;
  onClose: () => void;
  activeCitation: CitationData | null;
  selectedDocForDetails: SourceDocumentItem | null;
  allCitations?: CitationData[];
  onSelectCitation?: (c: CitationData) => void;
  onOpenFullCitation?: (c: CitationData) => void;
  courseCode: string;
}

const CitationPageInspector: React.FC<{
  activeCitation: CitationData;
  allCitations: CitationData[];
  onSelectCitation?: (c: CitationData) => void;
  onOpenFullCitation?: (c: CitationData) => void;
}> = ({
  activeCitation,
  allCitations,
  onSelectCitation,
  onOpenFullCitation,
}) => {
  const [copiedSnippet, setCopiedSnippet] = useState(false);
  const [viewingPage, setViewingPage] = useState<number>(activeCitation.page);
  const [pageData, setPageData] = useState<DocumentPageContent | null>(null);
  const [isLoadingPage, setIsLoadingPage] = useState<boolean>(Boolean(activeCitation.documentId));
  const [pageError, setPageError] = useState<string | null>(null);

  // Fetch full untruncated content for (documentId, viewingPage)
  useEffect(() => {
    const docId = activeCitation.documentId;
    if (!docId || viewingPage < 1) return;

    let cancelled = false;
    documentApi
      .getDocumentPageContent(docId, viewingPage)
      .then((res) => {
        if (!cancelled) {
          setPageData(res);
          setPageError(null);
        }
      })
      .catch((err: any) => {
        if (!cancelled) {
          const detail = err.response?.data?.detail;
          setPageData(null);
          setPageError(
            typeof detail === 'string'
              ? detail
              : 'Không thể tải đầy đủ nội dung trang tài liệu.'
          );
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsLoadingPage(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [activeCitation.documentId, viewingPage]);

  const displayedText =
    pageData?.full_text || (viewingPage === activeCitation.page ? activeCitation.snippet || '' : '');
  const totalPages = pageData?.total_pages || 0;
  const isOnCitedPage = viewingPage === activeCitation.page;

  const navigateToPage = (nextPage: number) => {
    if (nextPage === viewingPage || nextPage < 1) return;
    setIsLoadingPage(Boolean(activeCitation.documentId));
    setPageError(null);
    setViewingPage(nextPage);
  };

  const handleCopy = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedSnippet(true);
    setTimeout(() => setCopiedSnippet(false), 2000);
  };

  return (
    <>
      {/* Citation Detail Card */}
      <div style={{
        backgroundColor: 'var(--bg-main)',
        border: '1px solid var(--border-color)',
        borderRadius: '10px',
        padding: '14px',
        boxShadow: 'var(--shadow-sm)'
      }}>
        <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '10px', marginBottom: '8px' }}>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: '11px', textTransform: 'uppercase', letterSpacing: '0.05em', color: 'var(--text-dim)', fontWeight: 600 }}>
              Tài liệu bài giảng
            </div>
            <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', marginTop: '2px', wordBreak: 'break-word' }}>
              {activeCitation.doc}
            </div>
          </div>
          <span
            className="font-mono"
            style={{
              fontSize: '12px',
              fontWeight: 600,
              padding: '2px 8px',
              borderRadius: '6px',
              backgroundColor: 'var(--primary-subtle)',
              color: 'var(--primary)',
              border: '1px solid var(--citation-border)',
              flexShrink: 0
            }}
          >
            Trang {viewingPage}{totalPages > 0 ? `/${totalPages}` : ''}
          </span>
        </div>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '8px',
          paddingTop: '8px',
          borderTop: '1px solid var(--border-subtle)',
          fontSize: '11.5px',
          color: 'var(--text-muted)'
        }}>
          <span className="font-mono">Trang trích dẫn: {activeCitation.page}</span>
          <span>•</span>
          <span style={{ color: 'var(--primary)', fontWeight: 600 }} className="font-mono">
            Cosine: {Math.round(activeCitation.cosine * 100)}%
          </span>
        </div>

        {/* Page Navigation (Previous / Next Page) */}
        {activeCitation.documentId && (
          <div style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '6px',
            marginTop: '10px',
            paddingTop: '10px',
            borderTop: '1px solid var(--border-subtle)'
          }}>
            <button
              type="button"
              disabled={viewingPage <= 1 || isLoadingPage}
              onClick={() => navigateToPage(Math.max(1, viewingPage - 1))}
              className="btn-academic btn-outline"
              style={{ padding: '4px 8px', fontSize: '11.5px', height: '26px', opacity: viewingPage <= 1 ? 0.5 : 1 }}
            >
              <ChevronLeft size={13} />
              <span>Trang trước</span>
            </button>

            {!isOnCitedPage && (
              <button
                type="button"
                onClick={() => navigateToPage(activeCitation.page)}
                className="btn-academic btn-subtle"
                style={{ padding: '4px 8px', fontSize: '11.5px', height: '26px', color: 'var(--primary)' }}
              >
                Về trang {activeCitation.page}
              </button>
            )}

            <button
              type="button"
              disabled={(totalPages > 0 && viewingPage >= totalPages) || isLoadingPage}
              onClick={() => navigateToPage(totalPages > 0 ? Math.min(totalPages, viewingPage + 1) : viewingPage + 1)}
              className="btn-academic btn-outline"
              style={{
                padding: '4px 8px',
                fontSize: '11.5px',
                height: '26px',
                opacity: totalPages > 0 && viewingPage >= totalPages ? 0.5 : 1
              }}
            >
              <span>Trang sau</span>
              <ChevronRight size={13} />
            </button>
          </div>
        )}

        {activeCitation.documentId && onOpenFullCitation && (
          <button
            type="button"
            onClick={() => onOpenFullCitation({ ...activeCitation, page: viewingPage })}
            className="btn-academic btn-primary"
            style={{ width: '100%', marginTop: '10px', padding: '6px 10px', fontSize: '12px' }}
          >
            <Eye size={13} />
            <span>Mở trình xem trang PDF gốc (Trang {viewingPage})</span>
          </button>
        )}
      </div>

      {/* Full Page Content Box */}
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)' }}>
            {pageData
              ? `Toàn bộ nội dung Trang ${viewingPage} (${pageData.char_count} ký tự):`
              : `Nội dung Trang ${viewingPage}:`}
          </span>
          <button
            type="button"
            disabled={!displayedText}
            onClick={() => handleCopy(displayedText)}
            className="btn-academic btn-outline"
            style={{ padding: '2px 8px', fontSize: '11.5px', height: '22px' }}
            title="Sao chép nội dung trang"
          >
            {copiedSnippet ? (
              <>
                <Check size={11} style={{ color: 'var(--success-text)' }} />
                <span style={{ color: 'var(--success-text)' }}>Đã sao chép</span>
              </>
            ) : (
              <>
                <Copy size={11} />
                <span>Sao chép</span>
              </>
            )}
          </button>
        </div>

        {pageError && (
          <div style={{
            marginBottom: '8px',
            padding: '8px 10px',
            borderRadius: '6px',
            backgroundColor: 'var(--guardrail-bg)',
            border: '1px solid var(--guardrail-border)',
            color: 'var(--guardrail-text)',
            fontSize: '11.5px'
          }}>
            {pageError} (Đang hiển thị đoạn trích lưu sẵn)
          </div>
        )}

        <div style={{
          padding: '14px',
          borderRadius: '8px',
          backgroundColor: 'var(--bg-main)',
          borderLeft: '3px solid var(--primary)',
          borderTop: '1px solid var(--border-color)',
          borderRight: '1px solid var(--border-color)',
          borderBottom: '1px solid var(--border-color)',
          fontSize: '13px',
          lineHeight: '1.65',
          color: 'var(--text-main)',
          whiteSpace: 'pre-wrap',
          wordBreak: 'break-word',
          maxHeight: '420px',
          overflowY: 'auto'
        }}>
          {isLoadingPage ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '12.5px' }}>
              <Loader2 size={14} className="animate-spin" />
              <span>Đang tải đầy đủ nội dung Trang {viewingPage}...</span>
            </div>
          ) : displayedText ? (
            isOnCitedPage
              ? renderHighlightedPageText(displayedText, activeCitation.snippet)
              : displayedText
          ) : (
            <span style={{ color: 'var(--text-dim)' }}>Trang này không có văn bản trích xuất.</span>
          )}
        </div>
      </div>

      {/* All citations in active response */}
      {allCitations.length > 1 && (
        <div style={{ paddingTop: '10px', borderTop: '1px solid var(--border-color)' }}>
          <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', display: 'block', marginBottom: '8px' }}>
            Tất cả nguồn tham chiếu trong câu trả lời ({allCitations.length}):
          </span>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {allCitations.map((c, idx) => {
              const isCurrent = c.doc === activeCitation.doc && c.page === activeCitation.page;
              return (
                <button
                  key={idx}
                  type="button"
                  onClick={() => onSelectCitation && onSelectCitation(c)}
                  style={{
                    textAlign: 'left',
                    padding: '8px 10px',
                    borderRadius: '6px',
                    backgroundColor: isCurrent ? 'var(--primary-subtle)' : 'var(--bg-main)',
                    border: isCurrent ? '1px solid var(--primary)' : '1px solid var(--border-color)',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: '8px',
                    transition: 'all 0.15s ease'
                  }}
                >
                  <span style={{ fontSize: '12px', color: 'var(--text-main)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                    [{idx + 1}] {c.doc}
                  </span>
                  <span className="font-mono" style={{ fontSize: '11px', fontWeight: 500, color: 'var(--primary)', flexShrink: 0 }}>
                    Trang {c.page}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </>
  );
};

export const ContextualInspector: React.FC<ContextualInspectorProps> = ({
  isOpen,
  onClose,
  activeCitation,
  selectedDocForDetails,
  allCitations = [],
  onSelectCitation,
  onOpenFullCitation,
  courseCode,
}) => {
  if (!isOpen) return null;

  return (
    <>
      <div className="inspector-mobile-backdrop" onClick={onClose} aria-hidden="true" />
      <aside className="contextual-inspector-pane" aria-label="Trình xem nguồn trích dẫn">
        {/* Single-purpose Header */}
        <div style={{
          padding: '0 14px',
          borderBottom: '1px solid var(--border-color)',
          backgroundColor: 'var(--bg-surface)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          height: '46px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--primary)', fontSize: '13px', fontWeight: 600 }}>
            <FileText size={15} />
            <span>Nội dung tài liệu nguồn</span>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="btn-academic btn-subtle"
            style={{ width: '28px', height: '28px', padding: 0 }}
            title="Thu gọn bảng chi tiết"
            aria-label="Đóng bảng chi tiết"
          >
            <X size={15} />
          </button>
        </div>

        {/* Source Inspector */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '16px', paddingBottom: 'max(16px, env(safe-area-inset-bottom))', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {activeCitation ? (
          <CitationPageInspector
            key={`${activeCitation.documentId ?? 'none'}-${activeCitation.page}-${activeCitation.chunkId}`}
            activeCitation={activeCitation}
            allCitations={allCitations}
            onSelectCitation={onSelectCitation}
            onOpenFullCitation={onOpenFullCitation}
          />
        ) : selectedDocForDetails ? (
          /* Selected Document Info */
          <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
            <div style={{
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '16px',
              boxShadow: 'var(--shadow-sm)'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                <FileText size={18} style={{ color: 'var(--primary)' }} />
                <h3 style={{ fontSize: '13.5px', fontWeight: 600, margin: 0, color: 'var(--text-main)', wordBreak: 'break-word' }}>
                  {selectedDocForDetails.filename}
                </h3>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '10px', marginTop: '12px' }}>
                <div style={{ padding: '8px 10px', backgroundColor: 'var(--bg-surface)', borderRadius: '6px' }}>
                  <span style={{ fontSize: '11px', color: 'var(--text-dim)', display: 'block' }}>Số trang</span>
                  <span className="font-mono" style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>
                    {selectedDocForDetails.pages} trang
                  </span>
                </div>
                <div style={{ padding: '8px 10px', backgroundColor: 'var(--bg-surface)', borderRadius: '6px' }}>
                  <span style={{ fontSize: '11px', color: 'var(--text-dim)', display: 'block' }}>Vector Chunks</span>
                  <span className="font-mono" style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>
                    {selectedDocForDetails.chunks} chunks
                  </span>
                </div>
              </div>
            </div>

            <div style={{
              padding: '14px',
              borderRadius: '8px',
              backgroundColor: 'var(--bg-main)',
              border: '1px solid var(--border-color)',
              fontSize: '12.5px',
              color: 'var(--text-muted)',
              lineHeight: 1.6
            }}>
              <strong style={{ color: 'var(--text-main)', display: 'block', marginBottom: '4px' }}>
                Thông tin lập chỉ mục:
              </strong>
              Tài liệu đã được trích xuất theo từng trang và lập chỉ mục phục vụ hỏi đáp cho môn học `{courseCode}`.
            </div>

            {onOpenFullCitation && selectedDocForDetails.status === 'indexed' && (
              <button
                type="button"
                onClick={() =>
                  onOpenFullCitation({
                    documentId: Number(selectedDocForDetails.id),
                    doc: selectedDocForDetails.filename,
                    page: 1,
                    chunkId: `doc_${selectedDocForDetails.id}_preview`,
                    cosine: 1.0,
                    snippet: '',
                  })
                }
                className="btn-academic btn-primary"
                style={{ width: '100%', padding: '8px 12px', fontSize: '12.5px' }}
              >
                <Eye size={14} />
                <span>Xem trọn trang PDF gốc (Trang 1)</span>
              </button>
            )}
          </div>
        ) : (
          /* Empty Inspector State */
          <div style={{
            padding: '40px 16px',
            textAlign: 'center',
            color: 'var(--text-muted)',
            fontSize: '13px'
          }}>
            <FileText size={32} style={{ margin: '0 auto 12px', opacity: 0.4 }} />
            <p style={{ margin: 0, fontWeight: 500, color: 'var(--text-main)' }}>Chưa chọn trích dẫn nào</p>
            <p style={{ margin: '6px 0 0', fontSize: '12px', color: 'var(--text-dim)', lineHeight: 1.5 }}>
              Bấm vào các thẻ trích dẫn <strong>[1]</strong>, <strong>[2]</strong> trong câu trả lời hoặc bấm vào tài liệu ở Cột Trái để xem đoạn văn bản gốc.
            </p>
          </div>
        )}
      </div>
    </aside>
    </>
  );
};
