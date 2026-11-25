import React, { useRef } from 'react';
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
  Info
} from 'lucide-react';

export interface SourceDocumentItem {
  id: string;
  filename: string;
  pages: number;
  chunks: number;
  size: string;
  uploadedAt: string;
  status: 'indexed' | 'processing' | 'error';
}

interface SourcesPanelProps {
  documents: SourceDocumentItem[];
  selectedDocIds: Set<string>;
  onToggleDoc: (id: string) => void;
  onSelectAll: () => void;
  onDeselectAll: () => void;
  onSelectDocDetails: (doc: SourceDocumentItem) => void;
  isLecturerOrAdmin: boolean;
  onUploadPdf: (file: File) => void;
  onDeleteDoc: (id: string) => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
  uploadProgress?: number | null;
  uploadStage?: string;
}

export const SourcesPanel: React.FC<SourcesPanelProps> = ({
  documents,
  selectedDocIds,
  onToggleDoc,
  onSelectAll,
  onDeselectAll,
  onSelectDocDetails,
  isLecturerOrAdmin,
  onUploadPdf,
  onDeleteDoc,
  collapsed,
  onToggleCollapse,
  uploadProgress,
  uploadStage
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const allSelected = documents.length > 0 && selectedDocIds.size === documents.length;
  const someSelected = selectedDocIds.size > 0 && selectedDocIds.size < documents.length;

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      onUploadPdf(e.target.files[0]);
      e.target.value = '';
    }
  };

  if (collapsed) {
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
            title={`Nguồn: ${selectedDocIds.size}/${documents.length} tài liệu đang kích hoạt`}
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

        {/* Vertical Icon List */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '8px 4px', display: 'flex', flexDirection: 'column', gap: '8px', alignItems: 'center' }}>
          {documents.map((doc) => {
            const isChecked = selectedDocIds.has(doc.id);
            return (
              <button
                key={doc.id}
                type="button"
                onClick={() => onToggleDoc(doc.id)}
                title={`${doc.filename} (${isChecked ? 'Đang chọn' : 'Bỏ chọn'})`}
                style={{
                  width: '32px',
                  height: '32px',
                  borderRadius: '6px',
                  border: isChecked ? '1.5px solid var(--primary)' : '1px solid var(--border-color)',
                  backgroundColor: isChecked ? 'var(--primary-subtle)' : 'var(--bg-main)',
                  color: isChecked ? 'var(--primary)' : 'var(--text-muted)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease'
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
    <aside className="sources-panel" aria-label="Bảng tài liệu bài giảng nguồn">
      {/* Hidden File Input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        style={{ display: 'none' }}
        onChange={handleFileChange}
      />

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
          onClick={allSelected ? onDeselectAll : onSelectAll}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            background: 'none',
            border: 'none',
            color: 'var(--text-muted)',
            fontSize: '12.5px',
            cursor: 'pointer',
            padding: 0
          }}
          title={allSelected ? 'Bỏ chọn toàn bộ nguồn' : 'Chọn toàn bộ nguồn'}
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
          className="font-mono text-[11.5px] px-2 py-0.5 rounded font-medium"
          style={{
            backgroundColor: selectedDocIds.size > 0 ? 'var(--primary-subtle)' : 'var(--guardrail-bg)',
            color: selectedDocIds.size > 0 ? 'var(--primary)' : 'var(--guardrail-text)',
            border: `1px solid ${selectedDocIds.size > 0 ? 'var(--citation-border)' : 'var(--guardrail-border)'}`
          }}
        >
          {selectedDocIds.size}/{documents.length} đang chọn
        </span>
      </div>

      {/* Upload Button for Lecturer */}
      {isLecturerOrAdmin && (
        <div style={{ padding: '10px 16px', borderBottom: '1px solid var(--border-subtle)' }}>
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="btn-academic btn-primary"
            style={{ width: '100%', padding: '7px 12px', fontSize: '12.5px', justifyContent: 'center' }}
          >
            <Upload size={14} />
            <span>+ Thêm tài liệu PDF</span>
          </button>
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
              Đang lập chỉ mục vector...
            </span>
            <span className="font-mono" style={{ color: 'var(--primary)', fontWeight: 600 }}>{uploadProgress}%</span>
          </div>
          <div style={{
            height: '4px',
            borderRadius: '9999px',
            backgroundColor: 'rgba(37, 99, 235, 0.2)',
            overflow: 'hidden',
            marginBottom: '4px'
          }}>
            <div style={{
              width: `${uploadProgress}%`,
              height: '100%',
              backgroundColor: 'var(--primary)',
              transition: 'width 0.3s ease'
            }} />
          </div>
          <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{uploadStage}</span>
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
            {isLecturerOrAdmin && (
              <p style={{ margin: '6px 0 0', fontSize: '12px', color: 'var(--text-dim)' }}>
                Bấm "+ Thêm tài liệu PDF" để bắt đầu lập chỉ mục bài giảng.
              </p>
            )}
          </div>
        ) : (
          documents.map((doc) => {
            const isChecked = selectedDocIds.has(doc.id);
            return (
              <div
                key={doc.id}
                style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  gap: '10px',
                  padding: '9px 10px',
                  borderRadius: '8px',
                  backgroundColor: isChecked ? 'var(--bg-main)' : 'transparent',
                  border: isChecked ? '1px solid var(--border-color)' : '1px solid transparent',
                  boxShadow: isChecked ? 'var(--shadow-sm)' : 'none',
                  transition: 'all 0.15s ease'
                }}
              >
                {/* Checkbox */}
                <input
                  type="checkbox"
                  id={`doc-check-${doc.id}`}
                  checked={isChecked}
                  onChange={() => onToggleDoc(doc.id)}
                  className="notebook-checkbox"
                  style={{ marginTop: '2px' }}
                  aria-label={`Chọn nguồn ${doc.filename}`}
                />

                {/* File Details */}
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
                    gap: '8px',
                    marginTop: '3px',
                    fontSize: '11px',
                    color: 'var(--text-dim)'
                  }}>
                    <span className="font-mono">{doc.pages} trang</span>
                    <span>•</span>
                    <span className="font-mono">{doc.chunks} chunks</span>
                    <span>•</span>
                    {doc.status === 'indexed' ? (
                      <span style={{ color: 'var(--success-text)', display: 'inline-flex', alignItems: 'center', gap: '3px' }}>
                        <FileCheck2 size={11} /> Đã lập chỉ mục
                      </span>
                    ) : doc.status === 'processing' ? (
                      <span style={{ color: 'var(--primary)', display: 'inline-flex', alignItems: 'center', gap: '3px' }}>
                        <Loader2 size={11} className="animate-spin" /> Đang bóc tách
                      </span>
                    ) : (
                      <span style={{ color: 'var(--danger-text)', display: 'inline-flex', alignItems: 'center', gap: '3px' }}>
                        <AlertCircle size={11} /> Lỗi trích xuất
                      </span>
                    )}
                  </div>
                </div>

                {/* Actions */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '2px', flexShrink: 0 }}>
                  <button
                    type="button"
                    onClick={() => onSelectDocDetails(doc)}
                    className="btn-academic btn-subtle"
                    style={{ width: '24px', height: '24px', padding: 0 }}
                    title="Xem chi tiết tài liệu"
                  >
                    <Info size={13} />
                  </button>
                  {isLecturerOrAdmin && (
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

      {/* Footer Helper */}
      <div style={{
        padding: '10px 14px',
        borderTop: '1px solid var(--border-color)',
        fontSize: '11.5px',
        color: 'var(--text-dim)',
        backgroundColor: 'var(--bg-surface)'
      }}>
        💡 <strong>Mẹo:</strong> Chỉ các tài liệu được tick chọn mới được đưa vào ngữ cảnh truy vấn RAG của câu trả lời.
      </div>
    </aside>
  );
};
