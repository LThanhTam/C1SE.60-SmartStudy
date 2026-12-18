import React, { useRef, useState } from 'react';
import {
  FileText,
  Upload,
  Trash2,
  CheckSquare,
  Square,
  ChevronLeft,
  ChevronRight,
  Layers,
  FileCheck2,
  AlertCircle,
  Loader2,
  Info,
  RotateCcw,
  X
} from 'lucide-react';

import type { CanonicalDocStatus } from '../utils/documentStatus';

export interface SourceDocumentItem {
  id: string;
  filename: string;
  pages: number;
  chunks: number;
  size: string;
  uploadedAt: string;
  status: CanonicalDocStatus;
  errorMessage?: string;
  uploaderId?: string;
}

interface SourcesPanelProps {
  documents: SourceDocumentItem[];
  selectedDocIds: Set<string>;
  onToggleDoc: (id: string) => void;
  onSelectAll: () => void;
  onDeselectAll: () => void;
  onSelectDocDetails: (doc: SourceDocumentItem) => void;
  isLecturerOrAdmin: boolean;
  onUploadPdfs: (files: File[]) => void;
  onRetryDoc?: (id: string) => void;
  onDeleteDoc: (id: string) => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
  mobileOpen?: boolean;
  onCloseMobile?: () => void;
  uploadProgress?: number | null;
  uploadStage?: string;
  uploadError?: string | null;
}

export const SourcesPanel: React.FC<SourcesPanelProps> = ({
  documents,
  selectedDocIds,
  onToggleDoc,
  onSelectAll,
  onDeselectAll,
  onSelectDocDetails,
  isLecturerOrAdmin,
  onUploadPdfs,
  onRetryDoc,
  onDeleteDoc,
  collapsed,
  onToggleCollapse,
  mobileOpen = false,
  onCloseMobile,
  uploadProgress,
  uploadStage,
  uploadError
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const isCollapsed = collapsed && !mobileOpen;

  const indexedDocs = documents.filter((d) => d.status === 'indexed');
  const allSelected = indexedDocs.length > 0 && selectedDocIds.size === indexedDocs.length;
  const someSelected = selectedDocIds.size > 0 && selectedDocIds.size < indexedDocs.length;

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      onUploadPdfs(Array.from(e.target.files));
      e.target.value = '';
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      onUploadPdfs(Array.from(e.dataTransfer.files));
    }
  };

  if (isCollapsed) {
    return (
      <aside className="sources-panel collapsed" aria-label="Bảng tài liệu nguồn đã thu gọn">
        <div style={{
          padding: '12px 8px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: '12px',
          borderBottom: '1px solid var(--border-color)'
        }}>
          <button
            type="button"
            onClick={onToggleCollapse}
            className="btn-academic btn-subtle"
            style={{ width: '32px', height: '32px', padding: 0 }}
            title="Mở rộng Bảng Nguồn (Sources)"
            aria-label="Mở rộng bảng nguồn"
          >
            <ChevronRight size={18} />
          </button>
          <div
            title={`Nguồn: ${selectedDocIds.size}/${indexedDocs.length} tài liệu đang kích hoạt`}
            style={{
              width: '28px',
              height: '28px',
              borderRadius: '6px',
              backgroundColor: 'var(--primary-subtle)',
              color: 'var(--primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '11px',
              fontFamily: 'var(--font-mono)',
              fontWeight: 700
            }}
          >
            {selectedDocIds.size}
          </div>
        </div>

        <div style={{ flex: 1, overflowY: 'auto', padding: '8px 4px', display: 'flex', flexDirection: 'column', gap: '8px', alignItems: 'center' }}>
          {documents.map((doc) => {
            const isChecked = selectedDocIds.has(doc.id);
            const isIndexed = doc.status === 'indexed';
            return (
              <button
                key={doc.id}
                type="button"
                disabled={!isIndexed}
                onClick={() => isIndexed && onToggleDoc(doc.id)}
                title={`${doc.filename} (${isIndexed ? (isChecked ? 'Đang chọn' : 'Bỏ chọn') : 'Chưa lập chỉ mục'})`}
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '6px',
                  border: isChecked ? '1.5px solid var(--primary)' : '1px solid var(--border-color)',
                  backgroundColor: isChecked ? 'var(--primary-subtle)' : 'var(--bg-main)',
                  color: doc.status === 'failed' ? 'var(--danger-text)' : isChecked ? 'var(--primary)' : 'var(--text-muted)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: isIndexed ? 'pointer' : 'not-allowed',
                  opacity: isIndexed ? 1 : 0.55
                }}
              >
                <FileText size={16} />
              </button>
            );
          })}
        </div>
      </aside>
    );
  }

  return (
    <>
      <div
        className={`sources-mobile-backdrop ${mobileOpen ? 'open' : ''}`}
        onClick={onCloseMobile}
      />
      <aside
        className={`sources-panel ${mobileOpen ? 'mobile-open' : ''}`}
        aria-label="Bảng tài liệu bài giảng nguồn"
        onDragOver={isLecturerOrAdmin ? (e) => {
          e.preventDefault();
          setIsDragging(true);
        } : undefined}
        onDragLeave={isLecturerOrAdmin ? () => setIsDragging(false) : undefined}
        onDrop={isLecturerOrAdmin ? handleDrop : undefined}
      >
        {isLecturerOrAdmin && (
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,application/pdf"
            multiple
            style={{ display: 'none' }}
            onChange={handleFileChange}
          />
        )}

        {/* Header */}
        <div style={{
          padding: '14px 16px',
          borderBottom: '1px solid var(--border-color)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          backgroundColor: 'var(--bg-surface)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Layers size={17} style={{ color: 'var(--primary)' }} />
            <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
              Tài liệu nguồn (Sources)
            </h2>
          </div>
          {mobileOpen && onCloseMobile ? (
            <button
              type="button"
              onClick={onCloseMobile}
              className="btn-academic btn-subtle"
              style={{ width: '28px', height: '28px', padding: 0 }}
              title="Đóng bảng nguồn"
              aria-label="Đóng bảng nguồn"
            >
              <X size={16} />
            </button>
          ) : (
            <button
              type="button"
              onClick={onToggleCollapse}
              className="btn-academic btn-subtle"
              style={{ width: '28px', height: '28px', padding: 0 }}
              title="Thu gọn bảng nguồn"
              aria-label="Thu gọn bảng nguồn"
            >
              <ChevronLeft size={16} />
            </button>
          )}
        </div>

      {/* Source Selection & Counter Bar */}
      <div style={{
        padding: '10px 16px',
        borderBottom: '1px solid var(--border-color)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        backgroundColor: 'var(--bg-surface)'
      }}>
        <button
          type="button"
          disabled={indexedDocs.length === 0}
          onClick={allSelected ? onDeselectAll : onSelectAll}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'none',
            border: 'none',
            color: 'var(--text-muted)',
            fontSize: '12.5px',
            cursor: indexedDocs.length === 0 ? 'not-allowed' : 'pointer',
            padding: 0,
            opacity: indexedDocs.length === 0 ? 0.5 : 1
          }}
        >
          {allSelected ? (
            <CheckSquare size={16} style={{ color: 'var(--primary)' }} />
          ) : someSelected ? (
            <Square size={16} style={{ color: 'var(--primary)', strokeDasharray: '4' }} />
          ) : (
            <Square size={16} />
          )}
          <span>{allSelected ? 'Bỏ chọn tất cả' : 'Chọn tất cả nguồn'}</span>
        </button>

        <span
          className="font-mono sources-count-badge"
          style={{
            backgroundColor: selectedDocIds.size > 0 ? 'var(--primary-subtle)' : 'var(--guardrail-bg)',
            color: selectedDocIds.size > 0 ? 'var(--primary)' : 'var(--guardrail-text)',
            border: `1px solid ${selectedDocIds.size > 0 ? 'var(--citation-border)' : 'var(--guardrail-border)'}`
          }}
        >
          {selectedDocIds.size}/{indexedDocs.length} đang chọn
        </span>
      </div>

      {/* Drag & Drop + Multi-file Upload Zone (Lecturer & Admin only) */}
      {isLecturerOrAdmin && (
        <div style={{ padding: '10px 12px', borderBottom: '1px solid var(--border-subtle)' }}>
          <div
            onClick={() => fileInputRef.current?.click()}
            style={{
              border: `1.5px dashed ${isDragging ? 'var(--primary)' : 'var(--border-strong)'}`,
              backgroundColor: isDragging ? 'var(--primary-subtle)' : 'var(--bg-main)',
              borderRadius: '8px',
              padding: '10px',
              textAlign: 'center',
              cursor: 'pointer',
              transition: 'all 0.15s ease'
            }}
          >
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', color: 'var(--primary)', fontWeight: 600, fontSize: '12.5px' }}>
              <Upload size={14} />
              <span>+ Tải lên / Kéo thả PDF</span>
            </div>
            <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginTop: '2px' }}>
              Hỗ trợ chọn nhiều file • Tối đa 25MB/file
            </div>
          </div>
        </div>
      )}

      {/* Ingestion Progress Notice */}
      {uploadProgress !== null && uploadProgress !== undefined && (
        <div style={{
          padding: '10px 16px',
          borderBottom: '1px solid var(--border-color)',
          backgroundColor: 'var(--primary-subtle)',
          fontSize: '12px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
            <span style={{ fontWeight: 600, color: 'var(--primary)', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Loader2 size={13} className="animate-spin" />
              Đang xử lý & lập chỉ mục...
            </span>
            <span className="font-mono" style={{ color: 'var(--primary)', fontWeight: 600 }}>{uploadProgress}%</span>
          </div>
          <div style={{
            height: '5px',
            borderRadius: '9999px',
            backgroundColor: 'var(--border-color)',
            overflow: 'hidden',
            marginBottom: '4px'
          }}>
            <div style={{
              width: `${uploadProgress}%`,
              height: '100%',
              backgroundColor: 'var(--primary)',
              transition: 'width 0.25s ease'
            }} />
          </div>
          <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{uploadStage}</span>
        </div>
      )}

      {/* Upload / Validation Error Notice */}
      {uploadError && (
        <div style={{
          padding: '10px 14px',
          borderBottom: '1px solid var(--danger-border)',
          backgroundColor: 'var(--danger-bg)',
          color: 'var(--danger-text)',
          fontSize: '11.5px',
          display: 'flex',
          alignItems: 'flex-start',
          gap: '6px'
        }}>
          <AlertCircle size={14} style={{ flexShrink: 0, marginTop: '2px' }} />
          <span style={{ lineHeight: 1.45 }}>{uploadError}</span>
        </div>
      )}

      {/* Document List */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '10px 12px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
        {documents.length === 0 ? (
          <div style={{
            padding: '30px 16px',
            textAlign: 'center',
            color: 'var(--text-muted)',
            fontSize: '13px'
          }}>
            <Layers size={28} style={{ margin: '0 auto 10px', opacity: 0.5 }} />
            <p style={{ margin: 0, fontWeight: 500 }}>Chưa có tài liệu nào trong môn học này.</p>
            <p style={{ margin: '6px 0 0', fontSize: '12px', color: 'var(--text-dim)' }}>
              {isLecturerOrAdmin
                ? 'Kéo thả hoặc bấm "+ Tải lên / Kéo thả PDF" để lập chỉ mục tài liệu học tập.'
                : 'Giảng viên chưa tải lên tài liệu nào cho môn học này.'}
            </p>
          </div>
        ) : (
          documents.map((doc) => {
            const isIndexed = doc.status === 'indexed';
            const isChecked = isIndexed && selectedDocIds.has(doc.id);
            const canManageDoc = isLecturerOrAdmin;
            return (
              <div
                key={doc.id}
                style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '10px',
                  padding: '9px 10px',
                  borderRadius: '8px',
                  backgroundColor: doc.status === 'failed' ? 'var(--danger-bg)' : isChecked ? 'var(--bg-main)' : 'transparent',
                  border: doc.status === 'failed'
                    ? '1px solid var(--danger-border)'
                    : isChecked
                    ? '1px solid var(--border-color)'
                    : '1px solid transparent',
                  boxShadow: isChecked ? 'var(--shadow-sm)' : 'none',
                  transition: 'all 0.15s ease'
                }}
              >
                <input
                  type="checkbox"
                  id={`doc-check-${doc.id}`}
                  checked={isChecked}
                  disabled={!isIndexed}
                  onChange={() => isIndexed && onToggleDoc(doc.id)}
                  className="notebook-checkbox"
                  style={{ marginTop: '2px', opacity: isIndexed ? 1 : 0.4 }}
                  aria-label={`Chọn nguồn ${doc.filename}`}
                />

                <div style={{ flex: 1, minWidth: 0 }}>
                  <div
                    onClick={() => onSelectDocDetails(doc)}
                    style={{
                      fontSize: '12.5px',
                      fontWeight: 500,
                      color: isChecked ? 'var(--text-main)' : 'var(--text-muted)',
                      cursor: 'pointer',
                      whiteSpace: 'nowrap',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      lineHeight: 1.4
                    }}
                    title={`Bấm để xem chi tiết: ${doc.filename}`}
                  >
                    {doc.filename}
                  </div>

                  <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    flexWrap: 'wrap',
                    gap: '6px',
                    marginTop: '3px',
                    fontSize: '11px',
                    color: 'var(--text-dim)'
                  }}>
                    {doc.status === 'indexed' ? (
                      <span style={{ color: 'var(--success-text)', display: 'inline-flex', alignItems: 'center', gap: '3px', fontWeight: 500 }}>
                        <FileCheck2 size={11} />
                        Đã lập chỉ mục ({doc.pages} trang • {doc.chunks} chunks)
                      </span>
                    ) : doc.status === 'uploading' || doc.status === 'processing' ? (
                      <span style={{ color: 'var(--primary)', display: 'inline-flex', alignItems: 'center', gap: '3px', fontWeight: 500 }}>
                        <Loader2 size={11} className="animate-spin" /> {doc.status === 'uploading' ? 'Đang tải lên...' : 'Đang xử lý...'}
                      </span>
                    ) : (
                      <span style={{ color: 'var(--danger-text)', display: 'inline-flex', alignItems: 'center', gap: '3px', fontWeight: 500 }}>
                        <AlertCircle size={11} /> Lỗi: {doc.errorMessage || 'Không thể lập chỉ mục'}
                      </span>
                    )}
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '2px', flexShrink: 0 }}>
                  {doc.status === 'failed' && canManageDoc && onRetryDoc && (
                    <button
                      type="button"
                      onClick={() => onRetryDoc(doc.id)}
                      className="btn-academic btn-subtle"
                      style={{ width: '24px', height: '24px', padding: 0, color: 'var(--primary)' }}
                      title="Thử lại lập chỉ mục (Re-index)"
                    >
                      <RotateCcw size={12} />
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => onSelectDocDetails(doc)}
                    className="btn-academic btn-subtle"
                    style={{ width: '24px', height: '24px', padding: 0 }}
                    title="Xem chi tiết tài liệu"
                  >
                    <Info size={13} />
                  </button>
                  {canManageDoc && (
                    <button
                      type="button"
                      onClick={() => onDeleteDoc(doc.id)}
                      className="btn-academic btn-subtle"
                      style={{ width: '24px', height: '24px', padding: 0, color: 'var(--danger-text)' }}
                      title="Xóa tài liệu và vector ChromaDB"
                    >
                      <Trash2 size={13} />
                    </button>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>

      <div style={{
        padding: '10px 14px',
        paddingBottom: 'max(10px, env(safe-area-inset-bottom))',
        borderTop: '1px solid var(--border-color)',
        fontSize: '11.5px',
        color: 'var(--text-dim)',
        backgroundColor: 'var(--bg-surface)'
      }}>
        Chỉ các tài liệu đã lập chỉ mục và được tích chọn mới đưa vào ngữ cảnh RAG Chat & Quiz.
      </div>
    </aside>
    </>
  );
};
