import React, { useState, useEffect } from 'react';
import type { Course, DocumentItem } from '../types/auth';
import { documentApi } from '../services/api';
import { X, Upload, FileText, Trash2, Bot, HelpCircle, CheckCircle, Clock, AlertCircle } from 'lucide-react';

interface CourseDetailModalProps {
  course: Course;
  isLecturer: boolean;
  onClose: () => void;
  onOpenChat: () => void;
  onOpenQuiz: () => void;
}

export const CourseDetailModal: React.FC<CourseDetailModalProps> = ({
  course,
  isLecturer,
  onClose,
  onOpenChat,
  onOpenQuiz,
}) => {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const fetchDocs = async () => {
    setIsLoading(true);
    try {
      const data = await documentApi.getDocuments(course.id);
      setDocuments(data);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, [course.id]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setUploadError(null);
    setIsUploading(true);

    try {
      await documentApi.uploadDocument(course.id, file);
      await fetchDocs();
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Không thể tải lên tài liệu.';
      setUploadError(msg);
    } finally {
      setIsUploading(false);
      e.target.value = '';
    }
  };

  const handleDeleteDoc = async (docId: number) => {
    if (!window.confirm('Bạn có chắc muốn xóa tài liệu này và toàn bộ dữ liệu vector liên quan?')) return;
    try {
      await documentApi.deleteDocument(docId);
      await fetchDocs();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Lỗi khi xóa tài liệu');
    }
  };

  return (
    <div className="modal-backdrop">
      <div className="course-detail-window">
        {/* Header */}
        <div className="course-detail-header">
          <div>
            <div className="course-badge-row">
              <span className="course-code-tag">{course.course_code}</span>
              <span className="enrollment-pill">Mã ghi danh: <strong>{course.enrollment_code}</strong></span>
            </div>
            <h2>{course.title}</h2>
            <p>{course.description || 'Chưa có mô tả cho môn học này.'}</p>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        {/* Feature Triggers */}
        <div className="course-launch-row">
          <button className="launch-btn rag-btn" onClick={onOpenChat}>
            <Bot size={20} />
            <div>
              <strong>Trợ lý AI Hỏi Đáp (RAG Chat)</strong>
              <span>Hỏi đáp trực tiếp bám sát slide bài giảng kèm số trang</span>
            </div>
          </button>

          <button className="launch-btn quiz-btn" onClick={onOpenQuiz}>
            <HelpCircle size={20} />
            <div>
              <strong>Ôn tập Trắc nghiệm (Quiz)</strong>
              <span>Làm bài tập trắc nghiệm tự động sinh từ giáo trình</span>
            </div>
          </button>
        </div>

        {/* Document Ingestion Section */}
        <div className="documents-section">
          <div className="docs-header">
            <h4>Tài liệu bài giảng môn học ({documents.length})</h4>
            {isLecturer && (
              <label className="btn btn-primary btn-sm upload-label">
                <Upload size={14} />
                <span>{isUploading ? 'Đang nạp Vector...' : 'Upload PDF bài giảng'}</span>
                <input
                  type="file"
                  accept="application/pdf"
                  onChange={handleFileUpload}
                  disabled={isUploading}
                  style={{ display: 'none' }}
                />
              </label>
            )}
          </div>

          {uploadError && (
            <div className="alert alert-error">
              <AlertCircle size={16} />
              <span>{uploadError}</span>
            </div>
          )}

          {isLoading ? (
            <p>Đang tải tài liệu...</p>
          ) : documents.length === 0 ? (
            <div className="empty-docs-box">
              <FileText size={32} color="#94a3b8" />
              <p>Môn học chưa có tài liệu nào được tải lên.</p>
              {isLecturer && <p className="hint">Hãy tải lên file PDF để kích hoạt trợ lý hỏi đáp AI!</p>}
            </div>
          ) : (
            <div className="docs-list">
              {documents.map((d) => (
                <div key={d.id} className="doc-row">
                  <div className="doc-icon-box">
                    <FileText size={18} color="#4f46e5" />
                  </div>
                  <div className="doc-info">
                    <strong>{d.file_name}</strong>
                    <span>
                      {(d.file_size / 1024 / 1024).toFixed(2)} MB • {d.total_pages} trang • {d.total_chunks} vector chunks
                    </span>
                  </div>
                  <div className="doc-status">
                    {d.status === 'INDEXED' && (
                      <span className="status-tag indexed">
                        <CheckCircle size={12} /> Đã nạp Vector DB
                      </span>
                    )}
                    {d.status === 'PROCESSING' && (
                      <span className="status-tag processing">
                        <Clock size={12} /> Đang xử lý
                      </span>
                    )}
                    {d.status === 'FAILED' && (
                      <span className="status-tag failed">
                        <AlertCircle size={12} /> Lỗi trích xuất
                      </span>
                    )}
                  </div>
                  {isLecturer && (
                    <button className="doc-delete-btn" onClick={() => handleDeleteDoc(d.id)} title="Xóa tài liệu">
                      <Trash2 size={16} />
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
