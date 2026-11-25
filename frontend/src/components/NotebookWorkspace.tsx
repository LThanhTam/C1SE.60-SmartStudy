import React, { useState, useEffect } from 'react';
import { SourcesPanel } from './SourcesPanel';
import type { SourceDocumentItem } from './SourcesPanel';
import { ChatView } from './ChatView';
import { ContextualInspector } from './ContextualInspector';
import type { CitationData } from './CitationDrawer';
import { documentApi } from '../services/api';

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
}

const DEFAULT_DOCUMENTS: SourceDocumentItem[] = [
  {
    id: '1',
    filename: 'Software_Engineering_Requirements_CMU.pdf',
    pages: 5,
    chunks: 14,
    size: '1.2 MB',
    uploadedAt: '05/09/2026',
    status: 'indexed'
  },
  {
    id: '2',
    filename: 'C1SE.60_Proposal_v2.0.pdf',
    pages: 24,
    chunks: 68,
    size: '3.8 MB',
    uploadedAt: '12/09/2026',
    status: 'indexed'
  },
  {
    id: '3',
    filename: 'Agile_Scrum_Process_Guide_IS.pdf',
    pages: 18,
    chunks: 46,
    size: '2.5 MB',
    uploadedAt: '28/09/2026',
    status: 'indexed'
  }
];

export const NotebookWorkspace: React.FC<NotebookWorkspaceProps> = ({
  courseCode,
  courseTitle,
  isLecturerOrAdmin,
  activeSessionTitle,
  onNewSession,
  showToast,
  courseId = 1,
  activeSessionId,
  onSessionCreated
}) => {
  // Documents State
  const [documents, setDocuments] = useState<SourceDocumentItem[]>(DEFAULT_DOCUMENTS);

  // Checkbox Selection State: all docs selected by default
  const [selectedDocIds, setSelectedDocIds] = useState<Set<string>>(
    () => new Set(DEFAULT_DOCUMENTS.map((d) => d.id))
  );

  // Left Pane Collapse State
  const [leftPaneCollapsed, setLeftPaneCollapsed] = useState(false);

  // Right Pane State
  const [rightPaneOpen, setRightPaneOpen] = useState(false);
  const [rightPaneTab, setRightPaneTab] = useState<'sources' | 'studio'>('sources');
  const [activeCitation, setActiveCitation] = useState<CitationData | null>(null);
  const [selectedDocForDetails, setSelectedDocForDetails] = useState<SourceDocumentItem | null>(null);

  // Ingestion State
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [uploadStage, setUploadStage] = useState<string>('');

  // Fetch real documents from backend
  useEffect(() => {
    if (!courseId) return;
    let isMounted = true;
    documentApi.getDocuments(courseId).then((realDocs) => {
      if (!isMounted) return;
      if (Array.isArray(realDocs) && realDocs.length > 0) {
        const mapped: SourceDocumentItem[] = realDocs.map((d: any) => ({
          id: String(d.id),
          filename: d.file_name,
          pages: d.total_pages || 1,
          chunks: d.total_chunks || 0,
          size: `${((d.file_size || 0) / (1024 * 1024)).toFixed(1)} MB`,
          uploadedAt: new Date(d.created_at || Date.now()).toLocaleDateString('vi-VN'),
          status: d.status === 'INDEXED' ? 'indexed' : d.status === 'FAILED' ? 'error' : 'processing'
        }));
        setDocuments(mapped);
        setSelectedDocIds(new Set(mapped.map((d) => d.id)));
      }
    }).catch(() => {
      // Keep existing default fallback
    });

    return () => {
      isMounted = false;
    };
  }, [courseId]);

  // Toggle single document selection
  const handleToggleDoc = (docId: string) => {
    setSelectedDocIds((prev) => {
      const next = new Set(prev);
      if (next.has(docId)) {
        next.delete(docId);
      } else {
        next.add(docId);
      }
      return next;
    });
  };

  // Select all sources
  const handleSelectAll = () => {
    setSelectedDocIds(new Set(documents.map((d) => d.id)));
  };

  // Deselect all sources
  const handleDeselectAll = () => {
    setSelectedDocIds(new Set());
  };

  // View document details in Right Pane
  const handleSelectDocDetails = (doc: SourceDocumentItem) => {
    setSelectedDocForDetails(doc);
    setActiveCitation(null);
    setRightPaneTab('sources');
    setRightPaneOpen(true);
  };

  // Click on Citation badge (either from message or inline [1], [2])
  const handleOpenCitation = (c: CitationData) => {
    setActiveCitation(c);
    setSelectedDocForDetails(null);
    setRightPaneTab('sources');
    setRightPaneOpen(true);
  };

  // Upload PDF handler (Lecturer)
  const handleUploadPdf = async (file: File) => {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      alert('Vui lòng chỉ tải lên file tài liệu định dạng PDF (.pdf).');
      return;
    }

    setUploadProgress(25);
    setUploadStage('Đang tải file lên và bóc tách cấu trúc trang...');

    try {
      const res = await documentApi.uploadDocument(courseId || 1, file);
      setUploadProgress(100);
      setUploadStage('Lập chỉ mục hoàn tất!');

      const newDoc: SourceDocumentItem = {
        id: String(res.id),
        filename: res.file_name,
        pages: res.total_pages || 1,
        chunks: res.total_chunks || 0,
        size: `${((res.file_size || file.size) / (1024 * 1024)).toFixed(1)} MB`,
        uploadedAt: new Date(res.created_at || Date.now()).toLocaleDateString('vi-VN'),
        status: res.status === 'INDEXED' ? 'indexed' : 'processing'
      };

      setDocuments((prev) => [newDoc, ...prev]);
      setSelectedDocIds((prev) => new Set([...prev, String(res.id)]));

      if (showToast) {
        showToast(`🎉 Đã lập chỉ mục thành công tài liệu: ${file.name}`);
      }
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || err.message || 'Lỗi tải lên tài liệu.';
      alert(`⚠️ Lỗi tải tài liệu: ${errorMsg}`);
    } finally {
      setTimeout(() => {
        setUploadProgress(null);
        setUploadStage('');
      }, 800);
    }
  };

  // Delete Document handler (Lecturer)
  const handleDeleteDoc = async (docId: string) => {
    const doc = documents.find((d) => d.id === docId);
    if (!doc) return;
    if (confirm(`Bạn có chắc chắn muốn xóa tài liệu "${doc.filename}" và toàn bộ vector trong ChromaDB?`)) {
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
        if (showToast) {
          showToast(`Đã xóa tài liệu ${doc.filename} khỏi môn học.`);
        }
      } catch (err: any) {
        alert('Lỗi xóa tài liệu: ' + (err.response?.data?.detail || err.message));
      }
    }
  };

  return (
    <div className="notebook-workspace-grid">
      {/* CỘT TRÁI: Sources Panel (Bảng tài liệu nguồn) */}
      <SourcesPanel
        documents={documents}
        selectedDocIds={selectedDocIds}
        onToggleDoc={handleToggleDoc}
        onSelectAll={handleSelectAll}
        onDeselectAll={handleDeselectAll}
        onSelectDocDetails={handleSelectDocDetails}
        isLecturerOrAdmin={isLecturerOrAdmin}
        onUploadPdf={handleUploadPdf}
        onDeleteDoc={handleDeleteDoc}
        collapsed={leftPaneCollapsed}
        onToggleCollapse={() => setLeftPaneCollapsed(!leftPaneCollapsed)}
        uploadProgress={uploadProgress}
        uploadStage={uploadStage}
      />

      {/* CỘT GIỮA: Grounded Chat Workspace (Không gian hỏi đáp bám sát nguồn) */}
      <ChatView
        courseCode={courseCode}
        courseTitle={courseTitle}
        onOpenCitation={handleOpenCitation}
        activeSessionTitle={activeSessionTitle}
        selectedDocIds={selectedDocIds}
        totalDocsCount={documents.length}
        onNewSession={onNewSession}
        onOpenStudyStudio={() => {
          setRightPaneTab('studio');
          setRightPaneOpen(true);
        }}
        courseId={courseId}
        activeSessionId={activeSessionId}
        onSessionCreated={onSessionCreated}
      />

      {/* CỘT PHẢI: Contextual Inspector & Study Studio (Trình xem nguồn & Công cụ ôn tập) */}
      <ContextualInspector
        isOpen={rightPaneOpen}
        onClose={() => setRightPaneOpen(false)}
        activeTab={rightPaneTab}
        onChangeTab={setRightPaneTab}
        activeCitation={activeCitation}
        selectedDocForDetails={selectedDocForDetails}
        selectedDocIds={selectedDocIds}
        documents={documents}
        courseCode={courseCode}
        courseId={courseId}
      />
    </div>
  );
};
