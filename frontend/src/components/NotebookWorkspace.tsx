import React, { useState, useEffect, useCallback } from 'react';
import { SourcesPanel } from './SourcesPanel';
import type { SourceDocumentItem } from './SourcesPanel';
import { ChatView } from './ChatView';
import { ContextualInspector } from './ContextualInspector';
import type { CitationData } from './CitationDrawer';
import { documentApi } from '../services/api';
import { normalizeDocStatus } from '../utils/documentStatus';

interface NotebookWorkspaceProps {
  courseCode: string;
  courseTitle: string;
  isLecturerOrAdmin: boolean;
  activeSessionTitle?: string;
  onNewSession?: () => void;
  showToast?: (msg: string) => void;
  courseId?: number;
  activeSessionId?: string;
  onSessionCreated?: (sessionId: string) => void;
  documentsRefreshKey?: number;
  onDocumentsMutated?: () => void;
  pendingAssistantPrompt?: string | null;
  onConsumePendingPrompt?: () => void;
  onNavigateToQuiz?: () => void;
  onOpenFullCitation?: (c: CitationData) => void;
}

const MAX_SIZE_BYTES = 25 * 1024 * 1024;

export const NotebookWorkspace: React.FC<NotebookWorkspaceProps> = ({
  courseCode,
  courseTitle,
  isLecturerOrAdmin,
  activeSessionTitle,
  onNewSession,
  showToast,
  courseId = 1,
  activeSessionId,
  onSessionCreated,
  documentsRefreshKey = 0,
  onDocumentsMutated,
  pendingAssistantPrompt,
  onConsumePendingPrompt,
  onOpenFullCitation,
}) => {
  const [documents, setDocuments] = useState<SourceDocumentItem[]>([]);
  const [selectedDocIds, setSelectedDocIds] = useState<Set<string>>(new Set());
  const [leftPaneCollapsed, setLeftPaneCollapsed] = useState(false);
  const [mobileSourcesOpen, setMobileSourcesOpen] = useState(false);

  const [rightPaneOpen, setRightPaneOpen] = useState(false);
  const [activeCitation, setActiveCitation] = useState<CitationData | null>(null);
  const [selectedDocForDetails, setSelectedDocForDetails] = useState<SourceDocumentItem | null>(null);

  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [uploadStage, setUploadStage] = useState<string>('');
  const [uploadError, setUploadError] = useState<string | null>(null);

  const mapBackendDoc = (d: any): SourceDocumentItem => ({
    id: String(d.id),
    filename: d.file_name,
    pages: d.total_pages ?? d.page_count ?? 0,
    chunks: d.total_chunks ?? d.chunk_count ?? 0,
    size: `${Math.max(0.1, (d.file_size || 0) / (1024 * 1024)).toFixed(2)} MB`,
    uploadedAt: new Date(d.created_at || Date.now()).toLocaleDateString('vi-VN'),
    status: normalizeDocStatus(d),
    errorMessage: d.error_message || undefined,
    uploaderId: d.uploader_id ? String(d.uploader_id) : undefined,
  });

  const fetchCourseDocuments = useCallback(
    async (preserveSelection: boolean = false, isCancelled?: () => boolean) => {
      if (!courseId) return;
      try {
        const realDocs = await documentApi.getDocuments(courseId);
        if (isCancelled?.()) return;
        if (Array.isArray(realDocs)) {
          const mapped = realDocs.map(mapBackendDoc);
          setDocuments(mapped);
          const indexedIds = mapped.filter((d) => d.status === 'indexed').map((d) => d.id);
          setSelectedDocIds((prev) => {
            if (!preserveSelection || prev.size === 0) {
              return new Set(indexedIds);
            }
            const validSet = new Set(indexedIds);
            const kept = Array.from(prev).filter((id) => validSet.has(id));
            return kept.length > 0 ? new Set(kept) : new Set(indexedIds);
          });
        }
      } catch {
        if (!isCancelled?.()) {
          setDocuments([]);
          setSelectedDocIds(new Set());
        }
      }
    },
    [courseId]
  );

  useEffect(() => {
    let cancelled = false;
    fetchCourseDocuments(false, () => cancelled);
    return () => {
      cancelled = true;
    };
  }, [fetchCourseDocuments, documentsRefreshKey]);

  // Conditional polling every 2s ONLY while any document is uploading/processing
  const hasInProgressDocs = documents.some((d) => d.status === 'uploading' || d.status === 'processing');
  useEffect(() => {
    if (!hasInProgressDocs) return;
    const timer = setInterval(() => {
      fetchCourseDocuments(true);
    }, 2000);
    return () => clearInterval(timer);
  }, [hasInProgressDocs, fetchCourseDocuments]);

  // Auto-close mobile Sources drawer when resizing back to desktop
  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth > 960) {
        setMobileSourcesOpen(false);
      }
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const handleToggleDoc = (docId: string) => {
    setSelectedDocIds((prev) => {
      const next = new Set(prev);
      if (next.has(docId)) next.delete(docId);
      else next.add(docId);
      return next;
    });
  };

  const handleSelectAll = () => {
    setSelectedDocIds(new Set(documents.filter((d) => d.status === 'indexed').map((d) => d.id)));
  };

  const handleDeselectAll = () => {
    setSelectedDocIds(new Set());
  };

  const handleSelectDocDetails = (doc: SourceDocumentItem) => {
    setMobileSourcesOpen(false);
    setSelectedDocForDetails(doc);
    setActiveCitation(null);
    setRightPaneOpen(true);
  };

  const handleOpenCitation = (c: CitationData) => {
    setActiveCitation(c);
    setSelectedDocForDetails(null);
    setRightPaneOpen(true);
  };

  const handleUploadPdfs = async (files: File[]) => {
    if (!files.length) return;
    setUploadError(null);

    // Client-side format & size pre-validation
    for (const file of files) {
      if (!file.name.toLowerCase().endsWith('.pdf')) {
        setUploadError(`Từ chối "${file.name}": Hệ thống chỉ hỗ trợ file định dạng PDF (.pdf).`);
        return;
      }
      if (file.type && file.type !== 'application/pdf' && file.type !== 'application/x-pdf' && file.type !== 'application/octet-stream') {
        setUploadError(`Từ chối "${file.name}": MIME type "${file.type}" không hợp lệ.`);
        return;
      }
      if (file.size === 0) {
        setUploadError(`Từ chối "${file.name}": File rỗng (0 byte).`);
        return;
      }
      if (file.size > MAX_SIZE_BYTES) {
        setUploadError(`Từ chối "${file.name}": Dung lượng vượt quá giới hạn tối đa 25MB.`);
        return;
      }
    }

    let uploadedOk = 0;
    const errors: string[] = [];

    try {
      for (let idx = 0; idx < files.length; idx++) {
        const file = files[idx];
        const prefix = files.length > 1 ? `[${idx + 1}/${files.length}] ` : '';
        setUploadProgress(10);
        setUploadStage(`${prefix}Đang tải lên & bóc tách "${file.name}"...`);

        try {
          const res = await documentApi.uploadDocument(courseId, file, undefined, (pct) => {
            setUploadProgress(pct);
            if (pct >= 80) {
              setUploadStage(`${prefix}Đang tạo Embeddings & nạp ChromaDB cho "${file.name}"...`);
            }
          });
          uploadedOk++;

          // Upsert newly uploaded document immediately into Sources Panel and select it for RAG Chat
          const mapped = mapBackendDoc(res);
          setDocuments((prev) => [mapped, ...prev.filter((d) => d.id !== mapped.id)]);
          if (mapped.status === 'indexed') {
            setSelectedDocIds((prev) => new Set([...prev, mapped.id]));
          }
        } catch (err: any) {
          const detail = err.response?.data?.detail;
          const msg = typeof detail === 'string' ? detail : detail?.message || err.message || 'Lỗi tải lên tài liệu.';
          errors.push(`${file.name}: ${msg}`);
        }
      }

      await fetchCourseDocuments(true);
      if (onDocumentsMutated) onDocumentsMutated();

      if (errors.length > 0) {
        setUploadError(errors.join(' | '));
      } else if (uploadedOk > 0 && showToast) {
        showToast(`Đã lập chỉ mục thành công ${uploadedOk} tài liệu PDF mới!`);
      }
    } finally {
      setUploadProgress(null);
      setUploadStage('');
    }
  };

  const handleRetryDoc = async (docId: string) => {
    const numId = Number(docId);
    if (isNaN(numId)) return;
    setUploadError(null);
    setUploadProgress(35);
    setUploadStage('Đang thử lại lập chỉ mục vector...');
    try {
      const res = await documentApi.reindexDocument(numId);
      const mapped = mapBackendDoc(res);
      setDocuments((prev) => prev.map((d) => (d.id === mapped.id ? mapped : d)));
      if (mapped.status === 'indexed') {
        setSelectedDocIds((prev) => new Set([...prev, mapped.id]));
      }
      await fetchCourseDocuments(true);
      if (onDocumentsMutated) onDocumentsMutated();
      if (showToast) showToast(`Đã lập chỉ mục lại tài liệu "${res.file_name}" thành công!`);
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      setUploadError(typeof detail === 'string' ? detail : 'Thử lại lập chỉ mục thất bại.');
      await fetchCourseDocuments(true);
    } finally {
      setUploadProgress(null);
      setUploadStage('');
    }
  };

  const handleDeleteDoc = async (docId: string) => {
    const doc = documents.find((d) => d.id === docId);
    if (!doc) return;
    if (confirm(`Xóa đồng bộ tài liệu "${doc.filename}", file vật lý và toàn bộ vector trong ChromaDB?`)) {
      try {
        const numId = Number(docId);
        if (!isNaN(numId)) {
          await documentApi.deleteDocument(numId);
        }
        setDocuments((prev) => prev.filter((d) => d.id !== docId));
        setSelectedDocIds((prev) => {
          const next = new Set(prev);
          next.delete(docId);
          return next;
        });
        if (selectedDocForDetails?.id === docId) {
          setSelectedDocForDetails(null);
        }
        if (onDocumentsMutated) onDocumentsMutated();
        if (showToast) showToast(`Đã xóa hoàn toàn tài liệu "${doc.filename}" khỏi hệ thống.`);
      } catch (err: any) {
        const detail = err.response?.data?.detail;
        setUploadError(typeof detail === 'string' ? detail : 'Lỗi khi xóa tài liệu.');
      }
    }
  };

  return (
    <div className="notebook-workspace-grid">
      <SourcesPanel
        documents={documents}
        selectedDocIds={selectedDocIds}
        onToggleDoc={handleToggleDoc}
        onSelectAll={handleSelectAll}
        onDeselectAll={handleDeselectAll}
        onSelectDocDetails={handleSelectDocDetails}
        isLecturerOrAdmin={isLecturerOrAdmin}
        onUploadPdfs={handleUploadPdfs}
        onRetryDoc={handleRetryDoc}
        onDeleteDoc={handleDeleteDoc}
        collapsed={leftPaneCollapsed}
        onToggleCollapse={() => setLeftPaneCollapsed(!leftPaneCollapsed)}
        mobileOpen={mobileSourcesOpen}
        onCloseMobile={() => setMobileSourcesOpen(false)}
        uploadProgress={uploadProgress}
        uploadStage={uploadStage}
        uploadError={uploadError}
      />

      <ChatView
        courseCode={courseCode}
        courseTitle={courseTitle}
        onOpenCitation={handleOpenCitation}
        onOpenMobileSources={() => setMobileSourcesOpen(true)}
        activeSessionTitle={activeSessionTitle}
        selectedDocIds={selectedDocIds}
        totalDocsCount={documents.filter((d) => d.status === 'indexed').length}
        onNewSession={onNewSession}
        courseId={courseId}
        activeSessionId={activeSessionId}
        onSessionCreated={onSessionCreated}
        pendingAssistantPrompt={pendingAssistantPrompt}
        onConsumePendingPrompt={onConsumePendingPrompt}
      />

      <ContextualInspector
        isOpen={rightPaneOpen}
        onClose={() => setRightPaneOpen(false)}
        activeCitation={activeCitation}
        selectedDocForDetails={selectedDocForDetails}
        onOpenFullCitation={onOpenFullCitation}
        courseCode={courseCode}
      />
    </div>
  );
};
