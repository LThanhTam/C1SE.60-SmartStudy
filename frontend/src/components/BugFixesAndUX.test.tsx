import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ThemeProvider } from '../context/ThemeContext';
import { AuthProvider } from '../context/AuthContext';
import { StudentsView } from './StudentsView';
import { CreateCourseModal } from './CreateCourseModal';
import { EnrollModal } from './EnrollModal';
import { UnifiedRAGApp } from './UnifiedRAGApp';
import { QuizView } from './QuizView';
import { courseApi, documentApi, quizApi } from '../services/api';

describe('Capstone 1 bug fixes and UX improvements', () => {
  beforeEach(() => {
    localStorage.clear();
    window.history.replaceState(null, '', '/');
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('StudentsView and CreateCourseModal use year + 3-term semester dropdowns (kì 1, kì 2, kì hè)', async () => {
    const user = userEvent.setup();
    const onUpdateCourse = vi.fn().mockResolvedValue(undefined);

    const { rerender } = render(
      <StudentsView
        courseId={1}
        courseCode="CMU-SE 450"
        courseTitle="Capstone 1"
        courseSemester="Học kỳ 2 - 2026"
        enrollmentCode="SS450A"
        students={[]}
        onUpdateCourse={onUpdateCourse}
      />
    );

    await user.click(screen.getByRole('button', { name: /Sửa môn/i }));
    const yearSelect = screen.getByRole('combobox', { name: 'Chọn năm học' }) as HTMLSelectElement;
    const termSelect = screen.getByRole('combobox', { name: 'Chọn học kỳ' }) as HTMLSelectElement;

    expect(yearSelect.value).toBe('2026');
    expect(termSelect.value).toBe('Học kỳ 2');
    expect(Array.from(termSelect.options).map((o) => o.value)).toEqual([
      'Học kỳ 1',
      'Học kỳ 2',
      'Học kỳ hè',
    ]);

    await user.selectOptions(yearSelect, '2027');
    await user.selectOptions(termSelect, 'Học kỳ hè');
    await user.click(screen.getByRole('button', { name: 'Lưu thay đổi' }));

    await waitFor(() => {
      expect(onUpdateCourse).toHaveBeenCalledWith({
        title: 'Capstone 1',
        description: '',
        semester: 'Học kỳ hè - 2027',
      });
    });

    const createSpy = vi.spyOn(courseApi, 'createCourse').mockResolvedValueOnce({
      id: 10,
      course_code: 'CMU-SE 999',
      title: 'Test Semester Course',
      enrollment_code: 'ABC123',
      semester: 'Học kỳ hè - 2028',
    });
    const onCreateSuccess = vi.fn();

    rerender(
      <CreateCourseModal
        isOpen={true}
        onClose={vi.fn()}
        onCreateSuccess={onCreateSuccess}
      />
    );

    const dialog = screen.getByRole('dialog');
    await user.type(within(dialog).getByPlaceholderText('Ví dụ: CMU-SE 450'), 'CMU-SE 999');
    await user.type(
      within(dialog).getByPlaceholderText('Ví dụ: Đồ án Kỹ thuật phần mềm 1 (Capstone 1)'),
      'Test Semester Course'
    );
    await user.selectOptions(within(dialog).getByRole('combobox', { name: 'Chọn năm học' }), '2028');
    await user.selectOptions(within(dialog).getByRole('combobox', { name: 'Chọn học kỳ' }), 'Học kỳ hè');
    await user.click(within(dialog).getByRole('button', { name: /Tạo Môn Học/i }));

    await waitFor(() => {
      expect(createSpy).toHaveBeenCalledWith({
        course_code: 'CMU-SE 999',
        title: 'Test Semester Course',
        description: undefined,
        semester: 'Học kỳ hè - 2028',
      });
      expect(onCreateSuccess).toHaveBeenCalledWith(
        expect.objectContaining({
          semester: 'Học kỳ hè - 2028',
        })
      );
    });
  });

  it('Unauthenticated EnrollModal verifies code without calling /enroll, opens AuthModal pre-filled, and maps 401 cleanly', async () => {
    const user = userEvent.setup();
    const verifySpy = vi.spyOn(courseApi, 'verifyEnrollCode').mockResolvedValueOnce({
      valid: true,
      enrollment_code: 'SS450A',
      course_code: 'CMU-SE 450',
      title: 'Capstone Project 1',
      semester: 'Học kỳ 1 - 2026',
    });
    const enrollSpy = vi.spyOn(courseApi, 'enroll').mockRejectedValueOnce({
      response: { status: 401, data: { detail: 'Not authenticated' } },
    });

    const { unmount } = render(
      <ThemeProvider>
        <AuthProvider>
          <UnifiedRAGApp />
        </AuthProvider>
      </ThemeProvider>
    );

    const enrollNavButtons = await screen.findAllByRole('button', { name: 'Ghi danh' });
    await user.click(enrollNavButtons[0]);

    const enrollDialog = await screen.findByRole('dialog');
    await user.type(within(enrollDialog).getByLabelText('Mã Ghi Danh 6 Ký Tự *'), 'ss450a');
    await user.click(within(enrollDialog).getByRole('button', { name: 'Xác Nhận Tham Gia Môn Học' }));

    await waitFor(() => {
      expect(verifySpy).toHaveBeenCalledWith('SS450A');
      expect(enrollSpy).not.toHaveBeenCalled();
    });

    const authDialog = await screen.findByRole('dialog');
    expect(within(authDialog).getByText('Đăng Nhập SmartStudy AI')).toBeInTheDocument();
    const prefilledCodeInput = within(authDialog).getByPlaceholderText('NHẬP MÃ: SS450A') as HTMLInputElement;
    expect(prefilledCodeInput.value).toBe('SS450A');

    unmount();

    // Authenticated EnrollModal maps 401 "Not authenticated" to friendly Vietnamese message
    render(
      <EnrollModal
        isOpen={true}
        onClose={vi.fn()}
        onEnrollSuccess={vi.fn()}
        isAuthenticated={true}
      />
    );

    const authEnrollDialog = screen.getByRole('dialog');
    await user.type(within(authEnrollDialog).getByLabelText('Mã Ghi Danh 6 Ký Tự *'), 'SS450A');
    await user.click(within(authEnrollDialog).getByRole('button', { name: 'Xác Nhận Tham Gia Môn Học' }));

    expect(
      await screen.findByText(/Phiên đăng nhập đã hết hạn hoặc bạn chưa đăng nhập/i)
    ).toBeInTheDocument();
    expect(screen.queryByText('Not authenticated')).not.toBeInTheDocument();
  });

  it('Lecturer QuizView manages only lecturer-created quizzes, stays on management screen after creation, and supports inline editing', async () => {
    const user = userEvent.setup();

    vi.spyOn(documentApi, 'getDocuments').mockResolvedValue([
      { id: 1, file_name: 'Lecture_01.pdf', total_pages: 10, total_chunks: 15, status: 'INDEXED' },
    ]);

    const initialQuiz = {
      id: 11,
      course_id: 1,
      creator_id: 'lec-1',
      creator_role: 'LECTURER',
      is_assigned: true,
      attempts_count: 1,
      title: 'Kiểm tra Chương 1',
      description: 'Đề cho cả lớp',
      difficulty: 'mixed',
      total_questions: 20,
      created_at: '2026-12-01T10:00:00Z',
    };
    const createdQuiz = {
      id: 12,
      course_id: 1,
      creator_id: 'lec-1',
      creator_role: 'LECTURER',
      is_assigned: true,
      attempts_count: 0,
      title: 'Kiểm tra Giữa kỳ',
      description: 'Bắt buộc làm',
      difficulty: 'mixed',
      total_questions: 20,
      created_at: '2026-12-07T10:00:00Z',
      questions: [],
    };
    const studentAttempt = {
      id: 'att-1',
      quiz_id: 11,
      quiz_title: 'Kiểm tra Chương 1',
      user_id: 'stu-1',
      student_name: 'Lê Thanh Tâm',
      student_email: 'student1@duytan.edu.vn',
      student_mssv: '28211101234',
      score: 18,
      total_questions: 20,
      percentage: 90,
      score_scale_10: 9.0,
      grade_label: 'Xuất sắc',
      duration_seconds: 120,
      completed_at: '2026-12-02T10:00:00Z',
    };

    vi.spyOn(quizApi, 'getQuizzes')
      .mockResolvedValueOnce([initialQuiz])
      .mockResolvedValueOnce([createdQuiz, initialQuiz]);
    vi.spyOn(quizApi, 'getCourseAttempts').mockResolvedValue([studentAttempt]);
    const genSpy = vi.spyOn(quizApi, 'generatePracticeQuiz').mockResolvedValueOnce(createdQuiz);
    const updateSpy = vi.spyOn(quizApi, 'updateQuiz').mockResolvedValueOnce({
      ...initialQuiz,
      title: 'Kiểm tra Chương 1 (Đã sửa)',
      description: 'Mô tả cập nhật',
    });

    render(<QuizView courseId={1} courseCode="CMU-SE 450" isLecturerOrAdmin={true} />);

    expect(
      await screen.findByRole('heading', { name: 'Quản Lý Bài Kiểm Tra Của Giảng Viên (CMU-SE 450)' })
    ).toBeInTheDocument();
    expect(screen.getByText('Danh sách bài kiểm tra do Giảng viên tạo (1)')).toBeInTheDocument();
    expect(screen.getByText('Kết quả làm bài của Sinh viên (1)')).toBeInTheDocument();
    expect(screen.getByText('Lê Thanh Tâm')).toBeInTheDocument();

    // Create new quiz -> stays on Lecturer management screen (does NOT enter quiz-taking mode)
    await user.type(screen.getByLabelText('Tên bài kiểm tra cho lớp'), 'Kiểm tra Giữa kỳ');
    await user.type(screen.getByLabelText('Hướng dẫn / Mô tả cho sinh viên'), 'Bắt buộc làm');
    await user.click(screen.getByRole('button', { name: /Tạo & Phát Hành Bài Kiểm Tra/i }));

    await waitFor(() => {
      expect(genSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          course_id: 1,
          num_questions: 20,
          title: 'Kiểm tra Giữa kỳ',
          description: 'Bắt buộc làm',
        })
      );
    });

    expect(
      await screen.findByText(/Đã tạo và phát hành bài kiểm tra "Kiểm tra Giữa kỳ"/i)
    ).toBeInTheDocument();
    expect(screen.queryByText(/CÂU 1 \//i)).not.toBeInTheDocument();
    expect(screen.getByText('Danh sách bài kiểm tra do Giảng viên tạo (2)')).toBeInTheDocument();

    // Inline edit quiz title
    const editButtons = screen.getAllByRole('button', { name: 'Sửa' });
    await user.click(editButtons[1]);
    const titleEditInput = screen.getByDisplayValue('Kiểm tra Chương 1');
    await user.clear(titleEditInput);
    await user.type(titleEditInput, 'Kiểm tra Chương 1 (Đã sửa)');
    await user.click(screen.getByRole('button', { name: 'Lưu' }));

    await waitFor(() => {
      expect(updateSpy).toHaveBeenCalledWith(11, {
        title: 'Kiểm tra Chương 1 (Đã sửa)',
        description: 'Đề cho cả lớp',
      });
    });
    const updatedTitleNodes = await screen.findAllByText('Kiểm tra Chương 1 (Đã sửa)');
    expect(updatedTitleNodes.length).toBeGreaterThanOrEqual(1);
  });
});
