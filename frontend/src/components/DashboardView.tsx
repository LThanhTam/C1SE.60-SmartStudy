import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import type { Course } from '../types/auth';
import { courseApi } from '../services/api';
import { CourseDetailModal } from './CourseDetailModal';
import { ChatModal } from './ChatModal';
import { QuizModal } from './QuizModal';
import { Sparkles, FileText, PlusCircle, LogIn, Users, RefreshCw, X, AlertCircle, HelpCircle } from 'lucide-react';

export const DashboardView: React.FC = () => {
  const { user } = useAuth();
  const isLecturer = user?.role?.name === 'LECTURER';
  const isAdmin = user?.role?.name === 'ADMIN';

  const [courses, setCourses] = useState<Course[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  // Modals state
  const [selectedCourse, setSelectedCourse] = useState<Course | null>(null);
  const [chatCourse, setChatCourse] = useState<Course | null>(null);
  const [quizCourse, setQuizCourse] = useState<Course | null>(null);

  // Action Modals
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEnrollModal, setShowEnrollModal] = useState(false);
  const [newCourseCode, setNewCourseCode] = useState('');
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');
  const [enrollCode, setEnrollCode] = useState('');
  const [actionError, setActionError] = useState<string | null>(null);

  const fetchCourses = async () => {
    setIsLoading(true);
    try {
      const data = await courseApi.getCourses();
      setCourses(data);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCourses();
  }, []);

  const handleCreateCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    setActionError(null);
    try {
      await courseApi.createCourse({
        course_code: newCourseCode.trim().toUpperCase(),
        title: newTitle.trim(),
        description: newDesc.trim(),
      });
      setShowCreateModal(false);
      setNewCourseCode('');
      setNewTitle('');
      setNewDesc('');
      await fetchCourses();
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Lỗi khi tạo môn học.');
    }
  };

  const handleEnrollCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    setActionError(null);
    try {
      await courseApi.enroll(enrollCode.trim().toUpperCase());
      setShowEnrollModal(false);
      setEnrollCode('');
      await fetchCourses();
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Lỗi khi ghi danh.');
    }
  };

  return (
    <div className="dashboard-container">
      {/* Banner */}
      <div className="welcome-banner">
        <div className="welcome-text">
          <div className="portal__chip" style={{ fontSize: '10px', padding: '4px 8px', marginBottom: '10px' }}>
            [ CMU-SE 450 • ACADEMIC CONSOLE ]
          </div>
          <h1>Xin chào, {user?.full_name}</h1>
          <p>
            Không gian học tập trợ lý AI bám sát bài giảng và giáo trình khóa học. Vai trò:{' '}
            <span className={`badge-inline role-${user?.role?.name.toLowerCase()}`}>
              [ {user?.role?.name} ]
            </span>
          </p>
        </div>
        <div className="quick-actions">
          {isLecturer || isAdmin ? (
            <button className="btn btn-primary" onClick={() => { setShowCreateModal(true); setActionError(null); }}>
              <PlusCircle size={16} />
              <span>Tạo môn học mới</span>
            </button>
          ) : (
            <button className="btn btn-primary" onClick={() => { setShowEnrollModal(true); setActionError(null); }}>
              <LogIn size={16} />
              <span>Tham gia môn học bằng mã</span>
            </button>
          )}
          <button className="btn btn-secondary" onClick={fetchCourses} title="Làm mới dữ liệu">
            <RefreshCw size={15} className={isLoading ? 'spin' : ''} />
          </button>
        </div>
      </div>

      {/* Courses Section */}
      <div className="section-title-row">
        <h2>Khóa học của bạn ({courses.length})</h2>
      </div>

      {isLoading ? (
        <p style={{ color: 'var(--text-muted)', fontFamily: 'var(--font-mono)', fontSize: '13px' }}>
          Đang tải dữ liệu khóa học...
        </p>
      ) : courses.length === 0 ? (
        <div className="empty-course-container">
          <FileText size={48} color="rgba(255,255,255,0.3)" />
          <h3>Chưa có môn học nào</h3>
          <p>
            {isLecturer
              ? 'Hãy bấm "Tạo môn học mới" để tải lên bài giảng và kích hoạt trợ lý AI.'
              : 'Hãy bấm "Tham gia môn học bằng mã" (hoặc liên hệ giảng viên) để ghi danh.'}
          </p>
        </div>
      ) : (
        <div className="dashboard-grid">
          {courses.map((c) => (
            <div key={c.id} className="course-card" onClick={() => setSelectedCourse(c)}>
              <div className="course-card-header">
                <span className="course-code">[ {c.course_code} ]</span>
                <span className="course-semester">Mã: {c.enrollment_code}</span>
              </div>
              <h3>{c.title}</h3>
              <p className="course-desc">{c.description || 'Chưa có phần mô tả chi tiết.'}</p>
              <div className="course-stats">
                <div className="stat-item">
                  <FileText size={15} />
                  <span>{c.total_documents || 0} Tài liệu PDF</span>
                </div>
                <div className="stat-item">
                  <Users size={15} />
                  <span>{c.total_students || 0} Sinh viên</span>
                </div>
              </div>
              <div className="course-card-footer" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <button
                  className="btn btn-primary"
                  style={{ padding: '8px 12px', fontSize: '12px' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    setChatCourse(c);
                  }}
                >
                  <Sparkles size={14} />
                  <span>Trợ lý AI</span>
                </button>
                <button
                  className="btn btn-secondary"
                  style={{ padding: '8px 12px', fontSize: '12px' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    setQuizCourse(c);
                  }}
                >
                  <HelpCircle size={14} />
                  <span>Ôn tập Quiz</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Create Course Modal */}
      {showCreateModal && (
        <div className="modal-backdrop">
          <div className="dialog-box">
            <div className="dialog-header">
              <h3>Tạo môn học mới</h3>
              <button onClick={() => setShowCreateModal(false)}><X size={18} /></button>
            </div>
            {actionError && <div className="alert alert-error"><AlertCircle size={16} /> {actionError}</div>}
            <form onSubmit={handleCreateCourse} className="auth-form">
              <div className="form-group">
                <label>Mã môn học (Course Code)</label>
                <input
                  type="text"
                  placeholder="CMU-SE 450"
                  value={newCourseCode}
                  onChange={(e) => setNewCourseCode(e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label>Tên môn học</label>
                <input
                  type="text"
                  placeholder="Kỹ thuật phần mềm đồ án 1"
                  value={newTitle}
                  onChange={(e) => setNewTitle(e.target.value)}
                  required
                />
              </div>
              <div className="form-group">
                <label>Mô tả môn học</label>
                <textarea
                  placeholder="Mô tả nội dung môn học..."
                  value={newDesc}
                  onChange={(e) => setNewDesc(e.target.value)}
                  rows={3}
                />
              </div>
              <button type="submit" className="btn btn-primary btn-full">Tạo khóa học</button>
            </form>
          </div>
        </div>
      )}

      {/* Enroll Modal */}
      {showEnrollModal && (
        <div className="modal-backdrop">
          <div className="dialog-box">
            <div className="dialog-header">
              <h3>Tham gia môn học bằng mã</h3>
              <button onClick={() => setShowEnrollModal(false)}><X size={18} /></button>
            </div>
            {actionError && <div className="alert alert-error"><AlertCircle size={16} /> {actionError}</div>}
            <form onSubmit={handleEnrollCourse} className="auth-form">
              <div className="form-group">
                <label>Mã ghi danh 6 ký tự</label>
                <input
                  type="text"
                  placeholder="Nhập mã ví dụ: SS450A"
                  value={enrollCode}
                  onChange={(e) => setEnrollCode(e.target.value)}
                  required
                  maxLength={10}
                />
              </div>
              <button type="submit" className="btn btn-primary btn-full">Ghi danh ngay</button>
            </form>
          </div>
        </div>
      )}

      {/* Course Detail Modal */}
      {selectedCourse && (
        <CourseDetailModal
          course={selectedCourse}
          isLecturer={isLecturer || isAdmin}
          onClose={() => { setSelectedCourse(null); fetchCourses(); }}
          onOpenChat={() => {
            const c = selectedCourse;
            setSelectedCourse(null);
            setChatCourse(c);
          }}
          onOpenQuiz={() => {
            const c = selectedCourse;
            setSelectedCourse(null);
            setQuizCourse(c);
          }}
        />
      )}

      {/* Chat Modal */}
      {chatCourse && (
        <ChatModal
          courseId={chatCourse.id}
          courseTitle={chatCourse.title}
          onClose={() => setChatCourse(null)}
        />
      )}

      {/* Quiz Modal */}
      {quizCourse && (
        <QuizModal
          courseId={quizCourse.id}
          courseTitle={quizCourse.title}
          isLecturer={isLecturer || isAdmin}
          onClose={() => setQuizCourse(null)}
        />
      )}
    </div>
  );
};
