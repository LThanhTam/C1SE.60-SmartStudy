import React, { useEffect, useState } from 'react';
import {
  X,
  FileText,
  Copy,
  Check,
  Bookmark,
  Eye,
  EyeOff,
  Loader2,
  ExternalLink,
  ChevronLeft,
  ChevronRight,
  ZoomIn,
  ZoomOut,
  Maximize2,
  Minimize2,
  Image as ImageIcon,
} from 'lucide-react';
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

type DrawerTab = 'all' | 'snippet' | 'pdf';
type PdfViewerMode = 'inline' | 'image';

const CitationDrawerInner: React.FC<{ citation: CitationData; onClose: () => void }> = ({
  citation,
  onClose,
}) => {
  const hasDocId = Boolean(citation.documentId);
  const initialPage = Math.max(1, citation.page || 1);

  const [copied, setCopied] = useState(false);
  const [viewingPage, setViewingPage] = useState<number>(initialPage);
  const [activeTab, setActiveTab] = useState<DrawerTab>('all');
  const [viewerMode, setViewerMode] = useState<PdfViewerMode>('inline');
  const [showPdfPreview, setShowPdfPreview] = useState(hasDocId);
  const [zoomPercent, setZoomPercent] = useState<number>(100);
  const [isFullscreen, setIsFullscreen] = useState<boolean>(false);

  const [pdfBlobUrl, setPdfBlobUrl] = useState<string | null>(null);
  const [isLoadingPdf, setIsLoadingPdf] = useState(hasDocId);
  const [pdfError, setPdfError] = useState<string | null>(null);

  const [renderedPageUrl, setRenderedPageUrl] = useState<string | null>(null);
  const [isLoadingRender, setIsLoadingRender] = useState(false);
  const [renderError, setRenderError] = useState<string | null>(null);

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

  // Fetch inline PDF blob once per documentId
  useEffect(() => {
    const docId = citation.documentId;
    if (!docId) return;

    let cancelled = false;
    let activeBlobUrl: string | null = null;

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
  }, [citation.documentId]);

  // Fetch full untruncated text for current viewingPage
  useEffect(() => {
    const docId = citation.documentId;
    if (!docId || viewingPage < 1) return;

    let cancelled = false;
    documentApi
      .getDocumentPageContent(docId, viewingPage)
      .then((res) => {
        if (!cancelled) setFullPageData(res);
      })
      .catch(() => {
        if (!cancelled) setFullPageData(null);
      })
      .finally(() => {
        if (!cancelled) setIsLoadingPage(false);
      });

    return () => {
      cancelled = true;
    };
  }, [citation.documentId, viewingPage]);

  // Lazy-fetch PyMuPDF PNG render ONLY when user picks 'Ảnh trang (PyMuPDF)' mode
  useEffect(() => {
    const docId = citation.documentId;
    if (!docId || !showPdfPreview || activeTab === 'snippet' || viewerMode !== 'image') return;

    let cancelled = false;
    let activeImgUrl: string | null = null;

    documentApi
      .fetchRenderedPageImageUrl(docId, viewingPage, 150)
      .then((url) => {
        if (!cancelled) {
          activeImgUrl = url;
          setRenderedPageUrl(url);
          setRenderError(null);
        } else {
          window.URL.revokeObjectURL(url);
        }
      })
      .catch(() => {
        if (!cancelled) {
          setRenderedPageUrl(null);
          setRenderError('Không thể kết xuất hình ảnh trang PDF từ máy chủ.');
        }
      })
      .finally(() => {
        if (!cancelled) setIsLoadingRender(false);
      });

    return () => {
      cancelled = true;
      if (activeImgUrl) {
        window.URL.revokeObjectURL(activeImgUrl);
      }
    };
  }, [citation.documentId, viewingPage, showPdfPreview, activeTab, viewerMode]);

  const isOnCitedPage = viewingPage === initialPage;
  const totalPages = fullPageData?.total_pages || 0;
  const displayedText =
    fullPageData?.full_text || (isOnCitedPage ? citation.snippet : '');

  const navigateToPage = (nextPage: number) => {
    if (!citation.documentId || nextPage < 1 || nextPage === viewingPage) return;
    if (totalPages > 0 && nextPage > totalPages) return;
    setIsLoadingPage(true);
    if (viewerMode === 'image') {
      setIsLoadingRender(true);
      setRenderError(null);
    }
    setViewingPage(nextPage);
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(displayedText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleTogglePdfPreview = async () => {
    if (showPdfPreview && activeTab !== 'snippet') {
      setShowPdfPreview(false);
      return;
    }
    if (!citation.documentId) {
      setPdfError('Không có mã định danh tài liệu gốc để mở trình xem PDF.');
      return;
    }
    setPdfError(null);
    setShowPdfPreview(true);
    if (activeTab === 'snippet') {
      setActiveTab('all');
    }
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

  const handleSwitchViewerMode = (mode: PdfViewerMode) => {
    if (mode === viewerMode) return;
    if (mode === 'image' && citation.documentId) {
      setIsLoadingRender(true);
      setRenderError(null);
    }
    setViewerMode(mode);
  };

  const handleTabChange = (tab: DrawerTab) => {
    setActiveTab(tab);
    if (tab === 'pdf' && hasDocId && !showPdfPreview) {
      setShowPdfPreview(true);
    }
  };

  const cosinePercent = Math.min(100, Math.max(0, Math.round(citation.cosine * 100)));
  const pdfTargetUrl = pdfBlobUrl ? `${pdfBlobUrl}#page=${viewingPage}` : null;
  const showPdfSection = hasDocId && activeTab !== 'snippet' && (showPdfPreview || activeTab === 'pdf');
  const showTextSection = activeTab !== 'pdf';
  const drawerWidth = isFullscreen
    ? 'min(1180px, 96vw)'
    : showPdfSection
      ? 'min(820px, 100%)'
      : '500px';
  const viewerHeight = isFullscreen ? '70vh' : '440px';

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
        style={{ width: drawerWidth, transition: 'width 0.2s ease' }}
      >
        {/* Drawer Header */}
        <div
          className="citation-drawer-header"
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '16px 20px',
            borderBottom: '1px solid var(--border-color)',
            backgroundColor: 'var(--bg-surface)',
            gap: '12px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', minWidth: 0 }}>
            <div style={{
              width: '32px',
              height: '32px',
              borderRadius: '8px',
              backgroundColor: 'var(--primary-subtle)',
              color: 'var(--primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
            }}>
              <FileText size={18} />
            </div>
            <div style={{ minWidth: 0 }}>
              <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Căn Cứ Trích Dẫn Bài Giảng
              </h3>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Nội dung đầy đủ trang {viewingPage} &amp; Trình xem PDF gốc
              </span>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexShrink: 0 }}>
            {hasDocId && (
              <button
                type="button"
                onClick={() => setIsFullscreen((v) => !v)}
                className="btn-academic btn-subtle citation-fullscreen-btn"
                style={{ width: '32px', height: '32px', padding: 0 }}
                title={isFullscreen ? 'Thu gọn khung xem' : 'Mở toàn màn hình'}
                aria-label={isFullscreen ? 'Thu gọn khung xem' : 'Mở toàn màn hình'}
              >
                {isFullscreen ? <Minimize2 size={15} /> : <Maximize2 size={15} />}
              </button>
            )}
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
        </div>

        {/* Drawer Body */}
        <div
          className="citation-drawer-body"
          style={{ flex: 1, overflowY: 'auto', padding: '18px 20px', display: 'flex', flexDirection: 'column', gap: '14px' }}
        >
          {/* Metadata Card */}
          <div style={{
            backgroundColor: 'var(--bg-main)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '14px 16px',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '8px' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Tên file tài liệu:</span>
              <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', textAlign: 'right', wordBreak: 'break-all' }}>
                {citation.doc}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '6px' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Vị trí trang slide:</span>
              <span style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '12.5px',
                fontWeight: 600,
                color: 'var(--primary)',
                backgroundColor: 'var(--primary-subtle)',
                padding: '2px 8px',
                borderRadius: '6px',
              }}>
                Trang {viewingPage}{totalPages > 0 ? ` / ${totalPages}` : ''}
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '6px' }}>
              <span style={{ fontSize: '12.5px', color: 'var(--text-muted)', fontWeight: 500 }}>Độ tương đồng ngữ nghĩa:</span>
              <span className="font-mono" style={{ fontSize: '12.5px', fontWeight: 700, color: 'var(--primary)' }}>
                {cosinePercent}% ({citation.cosine.toFixed(3)})
              </span>
            </div>

            {citation.documentId && (
              <>
                {/* View Mode Tabs + PDF Toggle */}
                <div style={{
                  display: 'flex',
                  flexWrap: 'wrap',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: '8px',
                  paddingTop: '8px',
                  borderTop: '1px solid var(--border-subtle)',
                }}>
                  <div style={{ display: 'inline-flex', flexWrap: 'wrap', gap: '4px', padding: '2px', borderRadius: '8px', backgroundColor: 'var(--bg-surface)', border: '1px solid var(--border-color)' }}>
                    {([
                      ['all', 'Tất cả'],
                      ['snippet', 'Trích đoạn'],
                      ['pdf', 'Xem trọn trang PDF'],
                    ] as const).map(([key, label]) => {
                      const active = activeTab === key;
                      return (
                        <button
                          key={key}
                          type="button"
                          onClick={() => handleTabChange(key)}
                          style={{
                            padding: '4px 10px',
                            borderRadius: '6px',
                            border: 'none',
                            fontSize: '12px',
                            fontWeight: 600,
                            cursor: 'pointer',
                            backgroundColor: active ? 'var(--primary)' : 'transparent',
                            color: active ? 'var(--primary-text)' : 'var(--text-muted)',
                            transition: 'all 0.15s ease',
                          }}
                        >
                          {label}
                        </button>
                      );
                    })}
                  </div>

                  <div style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
                    <button
                      type="button"
                      onClick={handleTogglePdfPreview}
                      className="btn-academic btn-primary"
                      style={{ padding: '6px 12px', fontSize: '12.5px' }}
                    >
                      {showPdfPreview && activeTab !== 'snippet' ? <EyeOff size={14} /> : <Eye size={14} />}
                      <span>
                        {showPdfPreview && activeTab !== 'snippet'
                          ? 'Ẩn trình xem PDF'
                          : `Xem trang PDF gốc (Trang ${viewingPage})`}
                      </span>
                    </button>
                    {pdfTargetUrl && (
                      <a
                        href={pdfTargetUrl}
                        target="_blank"
                        rel="noreferrer"
                        className="btn-academic btn-outline"
                        style={{ padding: '6px 10px', fontSize: '12.5px', textDecoration: 'none' }}
                        title="Mở PDF ở tab mới"
                      >
                        <ExternalLink size={14} />
                      </a>
                    )}
                  </div>
                </div>

                {/* Page Navigation Controls */}
                <div style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '8px',
                  paddingTop: '6px',
                  borderTop: '1px solid var(--border-subtle)',
                }}>
                  <button
                    type="button"
                    disabled={viewingPage <= 1 || isLoadingPage}
                    onClick={() => navigateToPage(viewingPage - 1)}
                    className="btn-academic btn-outline"
                    style={{ padding: '4px 10px', fontSize: '12px', opacity: viewingPage <= 1 ? 0.5 : 1 }}
                  >
                    <ChevronLeft size={13} />
                    <span>Trang trước</span>
                  </button>

                  {!isOnCitedPage ? (
                    <button
                      type="button"
                      onClick={() => navigateToPage(initialPage)}
                      className="btn-academic btn-subtle"
                      style={{ padding: '4px 10px', fontSize: '12px', color: 'var(--primary)' }}
                    >
                      Về trang trích dẫn ({initialPage})
                    </button>
                  ) : (
                    <span style={{ fontSize: '11.5px', color: 'var(--text-dim)' }}>
                      Đang xem đúng trang trích dẫn
                    </span>
                  )}

                  <button
                    type="button"
                    disabled={(totalPages > 0 && viewingPage >= totalPages) || isLoadingPage}
                    onClick={() => navigateToPage(viewingPage + 1)}
                    className="btn-academic btn-outline"
                    style={{
                      padding: '4px 10px',
                      fontSize: '12px',
                      opacity: totalPages > 0 && viewingPage >= totalPages ? 0.5 : 1,
                    }}
                  >
                    <span>Trang sau</span>
                    <ChevronRight size={13} />
                  </button>
                </div>
              </>
            )}
          </div>

          {/* Embedded PDF Viewer Panel (Inline PDF + PyMuPDF Page Render Fallback) */}
          {showPdfSection && (
            <div style={{
              borderRadius: '10px',
              border: '1px solid var(--border-color)',
              backgroundColor: 'var(--bg-main)',
              overflow: 'hidden',
              minHeight: '240px',
              display: 'flex',
              flexDirection: 'column',
            }}>
              {/* Viewer Toolbar */}
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: '8px',
                padding: '8px 12px',
                backgroundColor: 'var(--bg-surface)',
                borderBottom: '1px solid var(--border-color)',
              }}>
                <div style={{ display: 'inline-flex', gap: '4px' }}>
                  <button
                    type="button"
                    onClick={() => handleSwitchViewerMode('inline')}
                    className={`btn-academic ${viewerMode === 'inline' ? 'btn-primary' : 'btn-outline'}`}
                    style={{ padding: '4px 10px', fontSize: '11.5px', height: '26px' }}
                  >
                    <FileText size={12} />
                    <span>PDF gốc (Inline)</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleSwitchViewerMode('image')}
                    className={`btn-academic ${viewerMode === 'image' ? 'btn-primary' : 'btn-outline'}`}
                    style={{ padding: '4px 10px', fontSize: '11.5px', height: '26px' }}
                  >
                    <ImageIcon size={12} />
                    <span>Ảnh trang (PyMuPDF)</span>
                  </button>
                </div>

                {viewerMode === 'image' && (
                  <div style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                    <button
                      type="button"
                      onClick={() => setZoomPercent((z) => Math.max(75, z - 25))}
                      disabled={zoomPercent <= 75}
                      className="btn-academic btn-outline"
                      style={{ width: '26px', height: '26px', padding: 0 }}
                      title="Thu nhỏ"
                      aria-label="Thu nhỏ"
                    >
                      <ZoomOut size={12} />
                    </button>
                    <span className="font-mono" style={{ fontSize: '11.5px', minWidth: '42px', textAlign: 'center', color: 'var(--text-main)' }}>
                      {zoomPercent}%
                    </span>
                    <button
                      type="button"
                      onClick={() => setZoomPercent((z) => Math.min(200, z + 25))}
                      disabled={zoomPercent >= 200}
                      className="btn-academic btn-outline"
                      style={{ width: '26px', height: '26px', padding: 0 }}
                      title="Phóng to"
                      aria-label="Phóng to"
                    >
                      <ZoomIn size={12} />
                    </button>
                  </div>
                )}
              </div>

              {viewerMode === 'inline' ? (
                isLoadingPdf ? (
                  <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '13px', padding: '40px' }}>
                    <Loader2 size={18} className="animate-spin" />
                    <span>Đang tải file PDF gốc đến Trang {viewingPage}...</span>
                  </div>
                ) : pdfError ? (
                  <div style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '10px', alignItems: 'flex-start' }}>
                    <div style={{ color: 'var(--danger-text)', fontSize: '13px' }}>{pdfError}</div>
                    <button
                      type="button"
                      onClick={() => handleSwitchViewerMode('image')}
                      className="btn-academic btn-outline"
                      style={{ fontSize: '12px', padding: '5px 10px' }}
                    >
                      <ImageIcon size={13} />
                      <span>Thử chế độ Ảnh trang (PyMuPDF)</span>
                    </button>
                  </div>
                ) : pdfTargetUrl ? (
                  <iframe
                    key={`${citation.documentId}-${viewingPage}-${pdfBlobUrl}`}
                    src={pdfTargetUrl}
                    title={`${citation.doc} - Trang ${viewingPage}`}
                    style={{
                      width: '100%',
                      height: viewerHeight,
                      maxHeight: isFullscreen ? undefined : '58vh',
                      border: 'none',
                      backgroundColor: '#ffffff',
                    }}
                  />
                ) : null
              ) : isLoadingRender ? (
                <div style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '13px', padding: '40px' }}>
                  <Loader2 size={18} className="animate-spin" />
                  <span>Đang kết xuất trang {viewingPage} độ phân giải cao...</span>
                </div>
              ) : renderError ? (
                <div style={{ padding: '20px', color: 'var(--danger-text)', fontSize: '13px' }}>{renderError}</div>
              ) : renderedPageUrl ? (
                <div style={{
                  height: viewerHeight,
                  maxHeight: isFullscreen ? undefined : '58vh',
                  overflow: 'auto',
                  padding: '16px',
                  display: 'flex',
                  justifyContent: 'center',
                  alignItems: 'flex-start',
                  backgroundColor: 'var(--bg-main)',
                }}>
                  <img
                    src={renderedPageUrl}
                    alt={`${citation.doc} - Trang ${viewingPage}`}
                    style={{
                      width: `${zoomPercent}%`,
                      maxWidth: 'none',
                      height: 'auto',
                      backgroundColor: '#ffffff',
                      borderRadius: '6px',
                      boxShadow: '0 8px 24px rgba(0, 0, 0, 0.28)',
                    }}
                  />
                </div>
              ) : null}
            </div>
          )}

          {/* Full Page Text Box (with highlighted citation match) */}
          {showTextSection && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '12.5px', fontWeight: 600, color: 'var(--text-main)' }}>
                  <Bookmark size={14} style={{ color: 'var(--primary)' }} />
                  <span>
                    {fullPageData
                      ? `Toàn bộ nội dung Trang ${viewingPage}`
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
                fontFamily: 'var(--font-sans)',
              }}>
                {isLoadingPage ? (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '13px' }}>
                    <Loader2 size={15} className="animate-spin" />
                    <span>Đang tải toàn bộ nội dung Trang {viewingPage}...</span>
                  </div>
                ) : isOnCitedPage && citation.snippet ? (
                  renderHighlightedPageText(displayedText, citation.snippet)
                ) : (
                  displayedText || <span style={{ color: 'var(--text-dim)' }}>Trang này không có văn bản trích xuất.</span>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Drawer Footer */}
        <div
          className="citation-drawer-footer"
          style={{
            padding: '14px 20px',
            borderTop: '1px solid var(--border-color)',
            backgroundColor: 'var(--bg-surface)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <span className="citation-esc-hint" style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
            Nhấn <kbd style={{ padding: '2px 5px', borderRadius: '4px', border: '1px solid var(--border-color)', backgroundColor: 'var(--bg-main)', fontFamily: 'var(--font-mono)', fontSize: '11px' }}>ESC</kbd> để đóng
          </span>
          <button
            type="button"
            onClick={onClose}
            className="btn-academic btn-primary"
            style={{ padding: '6px 14px', fontSize: '13px', marginLeft: 'auto' }}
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
