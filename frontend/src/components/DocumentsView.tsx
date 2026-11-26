import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  FileText,
  Upload,
  Download,
  Trash2,
  CheckCircle2,
  Clock,
  AlertCircle,
  RotateCcw,
  RefreshCw
} from 'lucide-react';
import { documentApi } from '../services/api';

interface DocumentRowItem {
  id: number;
  filename: string;
  title: string;
  pages: number;
  chunks: number;
  size: string;
  uploadedAt: string;
  status: 'PENDING' | 'UPLOADED' | 'PROCESSING' | 'INDEXED' | 'FAILED';
  errorMessage?: string;
  uploaderId?: string;
}

interface UploadQueueItem {
  key: string;
  filename: string;
  progress: number;
  status: 'uploading' | 'indexed' | 'error';
  detail: string;
  fileRef?: File;
}

interface DocumentsViewProps {
  courseId?: number;
  courseCode: string;
  courseTitle: string;
  isLecturerOrAdmin: boolean;
  currentUserId?: string;
  onDocumentsMutated?: () => void;
}

const MAX_FILE_BYTES = 25 * 1024 * 1024;

export const DocumentsView: React.FC<DocumentsViewProps> = ({
  courseId = 1,
  courseCode,
  courseTitle,
  isLecturerOrAdmin,
  currentUserId,
  onDocumentsMutated,
}) => {
  const [docs, setDocs] = useState<DocumentRowItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [uploadQueue, setUploadQueue] = useState<UploadQueueItem[]>([]);
  const [notice, setNotice] = useState<string | null>(null);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);
  const [retryingId, setRetryingId] = useState<number | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const loadDocuments = useCallback(async () => {
    if (!courseId) return;
    setIsLoading(true);
    try {
      const data = await documentApi.getDocuments(courseId);
      if (Array.isArray(data)) {
        setDocs(
          data.map((d: any) => ({
            id: d.id,
            filename: d.file_name,
            title: d.title,
            pages: d.total_pages ?? d.page_count ?? 0,
            chunks: d.total_chunks ?? d.chunk_count ?? 0,
            size: `${Math.max(0.05, (d.file_size || 0) / (1024 * 1024)).toFixed(2)} MB`,
            uploadedAt: new Date(d.created_at || Date.now()).toLocaleString('vi-VN'),
            status: d.status,
            errorMessage: d.error_message || undefined,
            uploaderId: d.uploader_id ? String(d.uploader_id) : undefined,
          }))
        );
      }
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorBanner(typeof detail === 'string' ? detail : 'Không thể tải danh sách tài liệu của môn học.');
    } finally {
      setIsLoading(false);
    }
  }, [courseId]);

  useEffect(() => {
    let cancelled = false;
    const initialFetch = async () => {
      if (!courseId) return;
      try {
        const data = await documentApi.getDocuments(courseId);
        if (!cancelled && Array.isArray(data)) {
          setDocs(
            data.map((d: any) => ({
              id: d.id,
              filename: d.file_name,
              title: d.title,
              pages: d.total_pages ?? d.page_count ?? 0,
              chunks: d.total_chunks ?? d.chunk_count ?? 0,
              size: `${Math.max(0.05, (d.file_size || 0) / (1024 * 1024)).toFixed(2)} MB`,
              uploadedAt: new Date(d.created_at || Date.now()).toLocaleString('vi-VN'),
              status: d.status,
              errorMessage: d.error_message || undefined,
              uploaderId: d.uploader_id ? String(d.uploader_id) : undefined,
            }))
          );
        }
      } catch (err: any) {
        if (!cancelled) {
          const detail = err.response?.data?.detail;
          setErrorBanner(typeof detail === 'string' ? detail : 'Không thể tải danh sách tài liệu của môn học.');
        }
      }
    };
    initialFetch();
    return () => {
      cancelled = true;
    };
  }, [courseId]);

  // Poll if any document is PROCESSING/PENDING
  useEffect(() => {
    const active = docs.some((d) => d.status === 'PROCESSING' || d.status === 'PENDING');
    if (!active) return;
    const interval = setInterval(loadDocuments, 2500);
    return () => clearInterval(interval);
  }, [docs, loadDocuments]);

  const validateFileClientSide = (file: File): string | null => {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      return 'Chỉ chấp nhận định dạng tài liệu .pdf.';
    }
    if (
      file.type &&
      !['application/pdf', 'application/x-pdf', 'application/octet-stream'].includes(file.type.toLowerCase())
    ) {
      return `MIME type "${file.type}" không phải application/pdf.`;
    }
    if (file.size === 0) {
      return 'File rỗng (0 byte).';
    }
    if (file.size > MAX_FILE_BYTES) {
      return `Dung lượng ${(file.size / (1024 * 1024)).toFixed(1)}MB vượt quá giới hạn 25MB.`;
    }
    return null;
  };

  const uploadSingleFile = async (file: File, existingKey?: string) => {
    const itemKey = existingKey || `${file.name}_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`;
    const clientError = validateFileClientSide(file);

    if (clientError) {
      setUploadQueue((prev) => {
        const filtered = prev.filter((q) => q.key !== itemKey);
        return [
          {
            key: itemKey,
            filename: file.name,
            progress: 0,
            status: 'error',
            detail: clientError,
          },
          ...filtered,
        ];
      });
      return false;
    }

    setUploadQueue((prev) => {
      const nextItem: UploadQueueItem = {
        key: itemKey,
        filename: file.name,
        progress: 10,
        status: 'uploading',
        detail: 'Đang tải file lên & kiểm tra chữ ký %PDF-...',
        fileRef: file,
      };
      const exists = prev.some((q) => q.key === itemKey);
      return exists ? prev.map((q) => (q.key === itemKey ? nextItem : q)) : [nextItem, ...prev];
    });

    try {
      const created = await documentApi.uploadDocument(courseId, file, undefined, (pct) => {
        setUploadQueue((prev) =>
          prev.map((q) =>
            q.key === itemKey
              ? {
                  ...q,
                  progress: pct,
                  detail: pct < 80 ? `Đang tải lên (${pct}%)...` : 'Đang bóc tách trang, chunking & nạp ChromaDB...',
                }
              : q
          )
        );
      });

      setUploadQueue((prev) =>
        prev.map((q) =>
          q.key === itemKey
            ? {
                ...q,
                progress: 100,
                status: 'indexed',
                detail: `Đã lập chỉ mục (${created.total_pages} trang • ${created.total_chunks} chunks)`,
              }
            : q
        )
      );
      return true;
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      const msg = typeof detail === 'string' ? detail : detail?.message || err.message || 'Lỗi không xác định khi lập chỉ mục.';
      setUploadQueue((prev) =>
        prev.map((q) =>
          q.key === itemKey
            ? {
                ...q,
                progress: 100,
                status: 'error',
                detail: msg,
                fileRef: file,
              }
            : q
        )
      );
      return false;
    }
  };

  const handleUploadFiles = async (files: File[]) => {
    if (!files.length) return;
    setErrorBanner(null);

    let successCount = 0;
    for (const file of files) {
      const ok = await uploadSingleFile(file);
      if (ok) successCount++;
    }

    await loadDocuments();
    if (onDocumentsMutated) onDocumentsMutated();

    if (successCount > 0) {
      setNotice(`Đã tải lên và lập chỉ mục thành công ${successCount}/${files.length} tài liệu PDF vào ChromaDB!`);
      setTimeout(() => setNotice(null), 4000);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleUploadFiles(Array.from(e.dataTransfer.files));
    }
  };

  const handleReindex = async (docId: number, filename: string) => {
    setRetryingId(docId);
    setErrorBanner(null);
    try {
      const updated = await documentApi.reindexDocument(docId);
      await loadDocuments();
      if (onDocumentsMutated) onDocumentsMutated();
      setNotice(`Đã lập chỉ mục lại "${filename}" (${updated.total_pages} trang • ${updated.total_chunks} chunks)!`);
      setTimeout(() => setNotice(null), 3500);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorBanner(typeof detail === 'string' ? detail : `Không thể lập chỉ mục lại "${filename}".`);
      await loadDocuments();
    } finally {
      setRetryingId(null);
    }
  };

  const handleDownload = async (docId: number, filename: string) => {
    try {
      await documentApi.downloadDocument(docId, filename);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorBanner(typeof detail === 'string' ? detail : `Không thể tải xuống "${filename}".`);
    }
  };

  const handleDelete = async (docId: number, name: string) => {
    if (!confirm(`Xác nhận xóa vĩnh viễn giáo trình "${name}", file PDF trên ổ đĩa và toàn bộ chunks trong ChromaDB?`)) {
      return;
    }
    setErrorBanner(null);
    try {
      await documentApi.deleteDocument(docId);
      setDocs((prev) => prev.filter((d) => d.id !== docId));
      if (onDocumentsMutated) onDocumentsMutated();
      setNotice(`Đã xóa đồng bộ tài liệu "${name}" khỏi hệ thống.`);
      setTimeout(() => setNotice(null), 3000);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setErrorBanner(typeof detail === 'string' ? detail : 'Không thể xóa tài liệu.');
    }
  };

  const indexedCount = docs.filter((d) => d.status === 'INDEXED').length;

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ maxWidth: '960px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,application/pdf"
          multiple
          style={{ display: 'none' }}
          onChange={(e) => {
            if (e.target.files && e.target.files.length > 0) {
              handleUploadFiles(Array.from(e.target.files));
              e.target.value = '';
            }
          }}
        />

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
                <FileText size={16} />
              </div>
              <h2 style={{ fontSize: '18px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                Giáo Trình & Quản Lý Lập Chỉ Mục PDF
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Môn học: <strong>{courseCode}</strong> - {courseTitle} • <strong>{indexedCount}/{docs.length}</strong> tài liệu đã lập chỉ mục sẵn sàng
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <button
              type="button"
              onClick={loadDocuments}
              className="btn-academic btn-outline"
              style={{ padding: '5px 10px', fontSize: '12px' }}
              title="Làm mới danh sách"
            >
              <RefreshCw size={13} className={isLoading ? 'animate-spin' : ''} />
              <span>Làm mới</span>
            </button>
            <div style={{
              fontSize: '12px',
              fontFamily: 'var(--font-mono)',
              padding: '5px 10px',
              borderRadius: '6px',
              backgroundColor: 'var(--primary-subtle)',
              color: 'var(--primary)',
              border: '1px solid var(--border-color)'
            }}>
              {isLecturerOrAdmin ? 'Quyền: Giảng viên / Admin (Quản lý toàn bộ)' : 'Quyền: Sinh viên (Tải lên, Xem & Tải PDF)'}
            </div>
          </div>
        </div>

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

        {errorBanner && (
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
            <span>{errorBanner}</span>
          </div>
        )}

        {/* Drag & Drop Multi-PDF Upload Zone (Available for Students, Lecturers & Admins) */}
        <div
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          style={{
            border: `2px dashed ${isDragging ? 'var(--primary)' : 'var(--border-strong)'}`,
            borderRadius: '12px',
            padding: '28px 20px',
            textAlign: 'center',
            backgroundColor: isDragging ? 'var(--primary-subtle)' : 'var(--bg-surface)',
            transition: 'all 0.15s ease',
            cursor: 'pointer'
          }}
        >
          <div style={{
            width: '44px',
            height: '44px',
            borderRadius: '10px',
            backgroundColor: 'var(--primary-subtle)',
            color: 'var(--primary)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 12px auto'
          }}>
            <Upload size={22} />
          </div>
          <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--text-main)', margin: '0 0 4px 0' }}>
            Kéo thả 1 hoặc nhiều file PDF vào đây hoặc nhấp để chọn từ máy tính
          </h3>
          <p style={{ fontSize: '12.5px', color: 'var(--text-muted)', margin: 0 }}>
            Kiểm định chữ ký nhị phân <code>%PDF-</code>, chống trùng SHA-256, trích xuất PyMuPDF (NFKC) & lập chỉ mục ChromaDB • Tối đa 25MB/file
          </p>
        </div>

        {/* Active Upload Progress & Queue */}
        {uploadQueue.length > 0 && (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '12px',
            padding: '16px 18px',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>
                Tiến trình tải lên & xử lý gần đây ({uploadQueue.length})
              </span>
              <button
                type="button"
                onClick={() => setUploadQueue([])}
                className="btn-academic btn-subtle"
                style={{ padding: '2px 8px', fontSize: '11.5px' }}
              >
                Ẩn nhật ký
              </button>
            </div>
            {uploadQueue.map((item) => (
              <div
                key={item.key}
                style={{
                  padding: '10px 12px',
                  borderRadius: '8px',
                  backgroundColor: item.status === 'error' ? 'var(--danger-bg)' : item.status === 'indexed' ? 'var(--success-bg)' : 'var(--bg-main)',
                  border: `1px solid ${item.status === 'error' ? 'var(--danger-border)' : item.status === 'indexed' ? 'var(--success-border)' : 'var(--border-color)'}`,
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <strong style={{ fontSize: '12.5px', color: 'var(--text-main)' }}>{item.filename}</strong>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span className="font-mono" style={{ fontSize: '11.5px', color: 'var(--text-muted)' }}>
                      {item.status === 'uploading' ? `${item.progress}%` : item.status === 'indexed' ? 'HOÀN TẤT' : 'THẤT BẠI'}
                    </span>
                    {item.status === 'error' && item.fileRef && (
                      <button
                        type="button"
                        onClick={() => uploadSingleFile(item.fileRef!, item.key)}
                        className="btn-academic btn-outline"
                        style={{ padding: '2px 8px', fontSize: '11px', height: '24px' }}
                      >
                        <RotateCcw size={11} />
                        <span>Thử lại</span>
                      </button>
                    )}
                  </div>
                </div>
                {item.status === 'uploading' && (
                  <div style={{ height: '5px', backgroundColor: 'var(--border-color)', borderRadius: '9999px', overflow: 'hidden', marginBottom: '4px' }}>
                    <div style={{ height: '100%', width: `${item.progress}%`, backgroundColor: 'var(--primary)', transition: 'width 0.25s ease' }} />
                  </div>
                )}
                <div style={{
                  fontSize: '12px',
                  color: item.status === 'error' ? 'var(--danger-text)' : item.status === 'indexed' ? 'var(--success-text)' : 'var(--text-muted)'
                }}>
                  {item.detail}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Documents Table */}
        <div style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '12px',
          overflow: 'hidden'
        }}>
          <div style={{ padding: '14px 18px', borderBottom: '1px solid var(--border-color)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-main)' }}>
              Danh sách tài liệu môn học ({docs.length})
            </span>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
              Vector Store: ChromaDB (Cosine)
            </span>
          </div>

          {docs.length === 0 ? (
            <div style={{ padding: '36px 20px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13.5px' }}>
              {isLoading ? 'Đang tải danh sách tài liệu từ máy chủ...' : 'Chưa có tài liệu PDF nào được tải lên môn học này.'}
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
                <thead>
                  <tr style={{
                    borderBottom: '1px solid var(--border-color)',
                    backgroundColor: 'var(--bg-main)',
                    textAlign: 'left'
                  }}>
                    <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>TÊN TÀI LIỆU</th>
                    <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>DUNG LƯỢNG</th>
                    <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>TRẠNG THÁI LẬP CHỈ MỤC</th>
                    <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600, textAlign: 'right' }}>THAO TÁC</th>
                  </tr>
                </thead>
                <tbody>
                  {docs.map((doc) => (
                    <tr
                      key={doc.id}
                      style={{
                        borderBottom: '1px solid var(--border-subtle)',
                        transition: 'background-color 0.15s ease'
                      }}
                    >
                      <td style={{ padding: '12px 18px', fontWeight: 500, color: 'var(--text-main)' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                          <FileText size={15} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                          <div>
                            <div>{doc.filename}</div>
                            <div style={{ fontSize: '11px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                              ID #{doc.id} • {doc.uploadedAt}
                            </div>
                          </div>
                        </div>
                      </td>
                      <td style={{ padding: '12px 18px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                        {doc.size}
                      </td>
                      <td style={{ padding: '12px 18px' }}>
                        {doc.status === 'INDEXED' && (
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '5px',
                            color: 'var(--success-text)',
                            fontSize: '12.5px',
                            fontWeight: 500
                          }}>
                            <CheckCircle2 size={14} />
                            <span>Đã lập chỉ mục ({doc.pages} trang • {doc.chunks} chunks)</span>
                          </span>
                        )}
                        {(doc.status === 'PROCESSING' || doc.status === 'PENDING' || doc.status === 'UPLOADED') && (
                          <span style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '5px',
                            color: 'var(--primary)',
                            fontSize: '12.5px',
                            fontWeight: 500
                          }}>
                            <Clock size={14} className="animate-spin" />
                            <span>Đang xử lý...</span>
                          </span>
                        )}
                        {doc.status === 'FAILED' && (
                          <div>
                            <span style={{
                              display: 'inline-flex',
                              alignItems: 'center',
                              gap: '5px',
                              color: 'var(--danger-text)',
                              fontSize: '12.5px',
                              fontWeight: 600
                            }}>
                              <AlertCircle size={14} />
                              <span>Lỗi lập chỉ mục</span>
                            </span>
                            {doc.errorMessage && (
                              <div style={{ fontSize: '11.5px', color: 'var(--danger-text)', marginTop: '2px', maxWidth: '340px' }}>
                                {doc.errorMessage}
                              </div>
                            )}
                          </div>
                        )}
                      </td>
                      <td style={{ padding: '12px 18px', textAlign: 'right' }}>
                        {(() => {
                          const canManageDoc = isLecturerOrAdmin || Boolean(currentUserId && doc.uploaderId === currentUserId);
                          return (
                            <div style={{ display: 'inline-flex', gap: '6px' }}>
                              {canManageDoc && doc.status === 'FAILED' && (
                                <button
                                  type="button"
                                  disabled={retryingId === doc.id}
                                  onClick={() => handleReindex(doc.id, doc.filename)}
                                  className="btn-academic btn-outline"
                                  style={{ padding: '4px 10px', fontSize: '12px', height: '28px', color: 'var(--primary)' }}
                                  title="Thử lại lập chỉ mục"
                                >
                                  <RotateCcw size={13} className={retryingId === doc.id ? 'animate-spin' : ''} />
                                  <span>Thử lại</span>
                                </button>
                              )}

                              <button
                                type="button"
                                onClick={() => handleDownload(doc.id, doc.filename)}
                                className="btn-academic btn-outline"
                                style={{ padding: '4px 10px', fontSize: '12px', height: '28px' }}
                                title="Tải về file PDF gốc"
                              >
                                <Download size={13} />
                                <span>Tải PDF</span>
                              </button>

                              {canManageDoc && (
                                <button
                                  type="button"
                                  onClick={() => handleDelete(doc.id, doc.filename)}
                                  className="btn-academic btn-outline"
                                  style={{ padding: '4px 8px', fontSize: '12px', height: '28px', color: 'var(--danger-text)' }}
                                  title="Xóa tài liệu khỏi DB, ổ đĩa & ChromaDB"
                                >
                                  <Trash2 size={13} />
                                </button>
                              )}
                            </div>
                          );
                        })()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
