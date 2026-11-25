import React, { useState } from 'react';
import {
  FileText,
  Upload,
  Download,
  Trash2,
  CheckCircle2,
  Clock,
  Lock
} from 'lucide-react';

interface DocumentItem {
  id: string;
  filename: string;
  pages: number;
  chunks: number;
  size: string;
  uploadedAt: string;
  status: 'indexed' | 'processing' | 'error';
}

interface DocumentsViewProps {
  courseCode: string;
  courseTitle: string;
  isLecturerOrAdmin: boolean;
}

const INITIAL_DOCS: DocumentItem[] = [
  {
    id: 'doc_1',
    filename: 'Software_Engineering_Requirements_CMU.pdf',
    pages: 5,
    chunks: 14,
    size: '1.2 MB',
    uploadedAt: '05/09/2026',
    status: 'indexed'
  },
  {
    id: 'doc_2',
    filename: 'C1SE.60_Proposal_v2.0.pdf',
    pages: 24,
    chunks: 68,
    size: '3.8 MB',
    uploadedAt: '12/09/2026',
    status: 'indexed'
  },
  {
    id: 'doc_3',
    filename: 'Agile_Scrum_Process_Guide_IS.pdf',
    pages: 18,
    chunks: 46,
    size: '2.5 MB',
    uploadedAt: '28/09/2026',
    status: 'indexed'
  }
];

export const DocumentsView: React.FC<DocumentsViewProps> = ({
  courseCode,
  courseTitle,
  isLecturerOrAdmin,
}) => {
  const [docs, setDocs] = useState<DocumentItem[]>(INITIAL_DOCS);
  const [isDragging, setIsDragging] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [uploadStage, setUploadStage] = useState<string>('');
  const [notice, setNotice] = useState<string | null>(null);

  // Simulate PDF Upload & 4-Stage Ingestion Pipeline
  const handleUploadFile = (file: File) => {
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      alert('Vui lòng chỉ tải lên file tài liệu định dạng PDF (.pdf).');
      return;
    }
    if (file.size > 25 * 1024 * 1024) {
      alert('Dung lượng file vượt quá giới hạn 25MB.');
      return;
    }

    const newDocId = `doc_${Date.now()}`;
    const newDocItem: DocumentItem = {
      id: newDocId,
      filename: file.name,
      pages: Math.floor(10 + Math.random() * 20),
      chunks: Math.floor(30 + Math.random() * 50),
      size: `${(file.size / (1024 * 1024)).toFixed(1)} MB`,
      uploadedAt: new Date().toLocaleDateString('vi-VN'),
      status: 'processing'
    };

    setDocs((prev) => [newDocItem, ...prev]);
    setUploadProgress(15);
    setUploadStage('Bước 1/4: Bóc tách văn bản từng trang bằng PyMuPDF...');

    setTimeout(() => {
      setUploadProgress(45);
      setUploadStage('Bước 2/4: Chuẩn hóa NFKC tiếng Việt & lọc nhiễu...');
    }, 700);

    setTimeout(() => {
      setUploadProgress(75);
      setUploadStage('Bước 3/4: Cắt đoạn 400 ký tự (overlap 50) gắn metadata số trang...');
    }, 1400);

    setTimeout(() => {
      setUploadProgress(100);
      setUploadStage('Bước 4/4: Nạp Vector Embeddings vào phân vùng ChromaDB...');

      setTimeout(() => {
        setUploadProgress(null);
        setUploadStage('');
        setDocs((prev) =>
          prev.map((d) => (d.id === newDocId ? { ...d, status: 'indexed' } : d))
        );
        setNotice(`Đã xử lý và nạp thành công giáo trình "${file.name}" vào ChromaDB!`);
        setTimeout(() => setNotice(null), 3500);
      }, 800);
    }, 2100);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (!isLecturerOrAdmin) return;
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUploadFile(e.dataTransfer.files[0]);
    }
  };

  const handleDelete = (id: string, name: string) => {
    if (confirm(`Bạn có chắc chắn muốn xóa giáo trình "${name}" khỏi cơ sở dữ liệu vector?`)) {
      setDocs((prev) => prev.filter((d) => d.id !== id));
      setNotice(`Đã xóa tài liệu "${name}".`);
      setTimeout(() => setNotice(null), 2500);
    }
  };

  return (
    <div style={{ flex: 1, overflowY: 'auto', padding: '24px 16px' }}>
      <div className="chat-container-max" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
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
                Giáo Trình & Slide Bài Giảng PDF
              </h2>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', margin: 0 }}>
              Môn học: <strong>{courseCode}</strong> - {courseTitle} • Tổng cộng {docs.length} tài liệu đã lập chỉ mục
            </p>
          </div>

          <div style={{
            fontSize: '12px',
            fontFamily: 'var(--font-mono)',
            padding: '4px 10px',
            borderRadius: '6px',
            backgroundColor: isLecturerOrAdmin ? 'var(--primary-subtle)' : 'var(--border-subtle)',
            color: isLecturerOrAdmin ? 'var(--primary)' : 'var(--text-muted)',
            border: '1px solid var(--border-color)'
          }}>
            {isLecturerOrAdmin ? 'Quyền: Giảng viên & Quản trị' : 'Quyền: Sinh viên (Xem & Tải)'}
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

        {/* Lecturer Drag & Drop Upload Zone */}
        {isLecturerOrAdmin ? (
          <div
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            style={{
              border: `2px dashed ${isDragging ? 'var(--primary)' : 'var(--border-strong)'}`,
              borderRadius: '12px',
              padding: '28px 20px',
              textAlign: 'center',
              backgroundColor: isDragging ? 'var(--primary-subtle)' : 'var(--bg-surface)',
              transition: 'all 0.15s ease',
              cursor: 'pointer'
            }}
            onClick={() => {
              const fileInput = document.createElement('input');
              fileInput.type = 'file';
              fileInput.accept = '.pdf';
              fileInput.onchange = (e) => {
                const f = (e.target as HTMLInputElement).files?.[0];
                if (f) handleUploadFile(f);
              };
              fileInput.click();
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
              Tải lên tài liệu giáo trình hoặc Slide bài giảng (PDF)
            </h3>
            <p style={{ fontSize: '12.5px', color: 'var(--text-muted)', margin: 0 }}>
              Kéo thả file vào đây hoặc nhấp để chọn file từ máy tính (Giới hạn tối đa 25MB / file)
            </p>

            {uploadProgress !== null && (
              <div style={{ marginTop: '16px', maxWidth: '460px', margin: '16px auto 0 auto' }}>
                <div style={{
                  height: '6px',
                  backgroundColor: 'var(--border-color)',
                  borderRadius: '9999px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    height: '100%',
                    width: `${uploadProgress}%`,
                    backgroundColor: 'var(--primary)',
                    borderRadius: '9999px',
                    transition: 'width 0.3s ease'
                  }} />
                </div>
                <span style={{
                  display: 'block',
                  fontSize: '12px',
                  fontFamily: 'var(--font-mono)',
                  color: 'var(--primary)',
                  marginTop: '8px'
                }}>
                  {uploadStage} ({uploadProgress}%)
                </span>
              </div>
            )}
          </div>
        ) : (
          <div style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '10px',
            padding: '12px 16px',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            fontSize: '13px',
            color: 'var(--text-muted)'
          }}>
            <Lock size={16} className="text-amber-500" />
            <span>
              Sinh viên có quyền tra cứu, đọc và đối chiếu trích dẫn tài liệu. Quyền tải lên giáo trình mới được bảo vệ riêng cho Giảng viên môn học.
            </span>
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
              Danh sách tài liệu đã lập chỉ mục
            </span>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
              Cơ sở dữ liệu Vector: ChromaDB
            </span>
          </div>

          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
              <thead>
                <tr style={{
                  borderBottom: '1px solid var(--border-color)',
                  backgroundColor: 'var(--bg-main)',
                  textAlign: 'left'
                }}>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>TÊN TÀI LIỆU</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>SỐ TRANG</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>CHUNKS VECTOR</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>DUNG LƯỢNG</th>
                  <th style={{ padding: '12px 18px', color: 'var(--text-muted)', fontWeight: 600 }}>TRẠNG THÁI</th>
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
                        <FileText size={15} className="text-blue-500" />
                        <span>{doc.filename}</span>
                      </div>
                    </td>
                    <td style={{ padding: '12px 18px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                      {doc.pages} trang
                    </td>
                    <td style={{ padding: '12px 18px', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                      {doc.chunks} chunks
                    </td>
                    <td style={{ padding: '12px 18px', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>
                      {doc.size}
                    </td>
                    <td style={{ padding: '12px 18px' }}>
                      {doc.status === 'indexed' && (
                        <span style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '4px',
                          color: 'var(--success-text)',
                          fontSize: '12px',
                          fontWeight: 500
                        }}>
                          <CheckCircle2 size={13} />
                          <span>Đã lập chỉ mục</span>
                        </span>
                      )}
                      {doc.status === 'processing' && (
                        <span style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '4px',
                          color: 'var(--primary)',
                          fontSize: '12px',
                          fontWeight: 500
                        }}>
                          <Clock size={13} className="animate-spin" />
                          <span>Đang xử lý</span>
                        </span>
                      )}
                    </td>
                    <td style={{ padding: '12px 18px', textAlign: 'right' }}>
                      <div style={{ display: 'inline-flex', gap: '6px' }}>
                        <button
                          type="button"
                          onClick={() => alert(`Đang tải về tài liệu: ${doc.filename}`)}
                          className="btn-academic btn-outline"
                          style={{ padding: '4px 10px', fontSize: '12px', height: '28px' }}
                          title="Tải về xem chi tiết"
                        >
                          <Download size={13} />
                          <span>Tải</span>
                        </button>

                        {isLecturerOrAdmin && (
                          <button
                            type="button"
                            onClick={() => handleDelete(doc.id, doc.filename)}
                            className="btn-academic btn-outline"
                            style={{ padding: '4px 8px', fontSize: '12px', height: '28px', color: 'var(--danger-text)' }}
                            title="Xóa tài liệu khỏi vector store"
                          >
                            <Trash2 size={13} />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
