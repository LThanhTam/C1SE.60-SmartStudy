import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ProfileModal } from './ProfileModal';
import { AdminUsersView, type AdminUserItem } from './AdminUsersView';
import { DocumentsView } from './DocumentsView';
import { BenchmarkView } from './BenchmarkView';
import { adminApi, authApi, documentApi, evaluationApi, userApi } from '../services/api';

describe('Account management & PDF upload state verification', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('ProfileModal password tab validates inputs, surfaces wrong password error, and succeeds on valid submit', async () => {
    const user = userEvent.setup();
    const onSuccess = vi.fn();

    vi.spyOn(userApi, 'getMe').mockResolvedValue({
      id: 'u-1',
      email: 'student1@duytan.edu.vn',
      full_name: 'Sinh Viên',
      role_id: 3,
      is_active: true,
      created_at: '2026-09-01T00:00:00Z',
      role: { id: 3, name: 'STUDENT' },
    });
    vi.spyOn(authApi, 'changePassword')
      .mockRejectedValueOnce({ response: { data: { detail: 'Mật khẩu hiện tại không chính xác.' } } })
      .mockResolvedValueOnce({ status: 'success', message: 'Đổi mật khẩu thành công.' });

    render(
      <ProfileModal
        isOpen={true}
        initialTab="password"
        user={{ id: 'u-1', full_name: 'Sinh Viên', email: 'student1@duytan.edu.vn', role: { name: 'STUDENT' } }}
        onClose={vi.fn()}
        onProfileUpdated={vi.fn()}
        onSuccess={onSuccess}
      />
    );

    await user.type(screen.getByLabelText('Mật khẩu hiện tại *'), 'WrongPass1');
    await user.type(screen.getByLabelText('Mật khẩu mới *'), 'NewPass@2026');
    await user.type(screen.getByLabelText('Xác nhận mật khẩu mới *'), 'NewPass@2026');
    await user.click(screen.getByRole('button', { name: 'Cập nhật mật khẩu' }));

    expect(await screen.findByText('Mật khẩu hiện tại không chính xác.')).toBeInTheDocument();

    const curInput = screen.getByLabelText('Mật khẩu hiện tại *');
    await user.clear(curInput);
    await user.type(curInput, 'OldPass@2026');
    await user.click(screen.getByRole('button', { name: 'Cập nhật mật khẩu' }));

    await waitFor(() => {
      expect(onSuccess).toHaveBeenCalledWith('Đổi mật khẩu thành công.');
    });
  });

  it('AdminUsersView opens Create Lecturer modal and submits new lecturer cleanly', async () => {
    const user = userEvent.setup();
    const initialUsers: AdminUserItem[] = [
      {
        id: 'adm-1',
        name: 'System Admin',
        email: 'admin@smartstudy.edu.vn',
        role: 'ADMIN',
        active: true,
        createdAt: '2026-09-01',
      },
    ];
    const onCreateUser = vi.fn().mockResolvedValue({
      id: 'lec-new',
      email: 'gv.moi@duytan.edu.vn',
      full_name: 'TS. Giảng Viên Mới',
      role_id: 2,
      is_active: true,
      created_at: '2026-12-05T00:00:00Z',
      role: { id: 2, name: 'LECTURER' },
      generated_password: null,
    });

    render(
      <AdminUsersView
        users={initialUsers}
        currentUserEmail="admin@smartstudy.edu.vn"
        onToggleStatus={vi.fn()}
        onChangeRole={vi.fn()}
        onCreateUser={onCreateUser}
        onResetPassword={vi.fn()}
      />
    );

    await user.click(screen.getByRole('button', { name: /\+ Tạo tài khoản Giảng viên/i }));
    const dialog = screen.getByRole('dialog');

    await user.type(within(dialog).getByLabelText('Họ và Tên *'), 'TS. Giảng Viên Mới');
    await user.type(within(dialog).getByLabelText('Email Trường *'), 'gv.moi@duytan.edu.vn');
    await user.type(within(dialog).getByLabelText(/Mật Khẩu Ban Đầu/i), 'Lecturer@2026');
    await user.click(within(dialog).getByRole('button', { name: 'Tạo Tài Khoản' }));

    await waitFor(() => {
      expect(onCreateUser).toHaveBeenCalledWith({
        full_name: 'TS. Giảng Viên Mới',
        email: 'gv.moi@duytan.edu.vn',
        password: 'Lecturer@2026',
        role: 'LECTURER',
        is_active: true,
      });
    });

    expect(await screen.findByText(/Đã tạo tài khoản/i)).toBeInTheDocument();
  });

  it('DocumentsView immediately clears uploading queue in finally and displays indexed badge on uploaded PDF', async () => {
    const user = userEvent.setup();
    const onDocumentsMutated = vi.fn();

    const uploadedDoc = {
      id: 99,
      course_id: 1,
      uploader_id: 'lec-1',
      title: 'Lecture 3',
      file_name: 'Lecture_3.pdf',
      file_size: 1024 * 500,
      mime_type: 'application/pdf',
      total_pages: 12,
      total_chunks: 24,
      status: 'INDEXED',
      lifecycle_status: 'indexed',
      created_at: '2026-12-05T10:00:00Z',
    };

    const getDocsSpy = vi
      .spyOn(documentApi, 'getDocuments')
      .mockResolvedValueOnce([])
      .mockResolvedValueOnce([uploadedDoc]);
    vi.spyOn(documentApi, 'uploadDocument').mockResolvedValueOnce(uploadedDoc);

    const { container } = render(
      <DocumentsView
        courseId={1}
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        isLecturerOrAdmin={true}
        onDocumentsMutated={onDocumentsMutated}
      />
    );

    await waitFor(() => expect(getDocsSpy).toHaveBeenCalledTimes(1));

    const fileInput = container.querySelector('input[type="file"]') as HTMLInputElement;
    const pdfFile = new File(['%PDF-1.4 content'], 'Lecture_3.pdf', { type: 'application/pdf' });
    await user.upload(fileInput, pdfFile);

    expect(await screen.findByText('Đã lập chỉ mục (12 trang • 24 chunks)')).toBeInTheDocument();
    expect(screen.queryByText('Đang tải lên...')).not.toBeInTheDocument();
    expect(onDocumentsMutated).toHaveBeenCalled();
  });

  it('BenchmarkView displays anti-hallucination guardrail analytics and filters trap questions', async () => {
    const user = userEvent.setup();

    vi.spyOn(adminApi, 'getRagConfig').mockResolvedValue({
      cosine_threshold: 0.5,
      top_k: 4,
      chunk_size: 600,
      chunk_overlap: 100,
    });
    vi.spyOn(evaluationApi, 'runBenchmark').mockResolvedValue({
      course_id: 1,
      course_code: 'CMU-SE 450',
      course_title: 'Capstone Project 1',
      dataset_name: 'CMU-SE 450 Ground-Truth (58 câu)',
      evaluation_mode: 'mock',
      indexed_documents_count: 3,
      indexed_chunks_count: 85,
      indexed_document_names: ['Doc1.pdf'],
      applied_top_k: 4,
      applied_cosine_threshold: 0.5,
      applied_chunk_size: 600,
      dataset_compatible: true,
      missing_reference_docs: [],
      warning_message: null,
      total_questions: 2,
      answerable_questions: 1,
      unanswerable_questions: 1,
      out_of_domain_traps_total: 0,
      out_of_domain_traps_blocked: 0,
      near_domain_traps_total: 1,
      near_domain_traps_blocked: 1,
      guardrail_true_rejects: 1,
      guardrail_false_answers: 0,
      guardrail_false_refusals: 0,
      ungrounded_citation_count: 0,
      recall_at_k: 100,
      citation_accuracy: 100,
      hallucination_rate: 0,
      unanswerable_detection_rate: 100,
      false_refusal_rate: 0,
      guardrail_precision: 100,
      guardrail_f1_score: 100,
      avg_in_scope_similarity: 0.91,
      min_in_scope_similarity: 0.91,
      max_in_scope_similarity: 0.91,
      avg_trap_similarity: 0.04,
      max_trap_similarity: 0.04,
      cosine_safety_margin: 0.87,
      mean_latency_ms: 25.4,
      median_latency_ms: 25.4,
      p95_latency_ms: 25.4,
      details: [
        {
          question_id: 'Q01',
          question_text: 'Grounded question in PDF?',
          expected_doc: 'Doc1.pdf',
          expected_page: 2,
          retrieved_docs: ['Doc1.pdf'],
          retrieved_pages: [2],
          cited_docs: ['Doc1.pdf'],
          cited_pages: [2],
          top_similarity_score: 0.91,
          raw_top_similarity_score: 0.91,
          recall_hit: true,
          citation_accuracy: true,
          is_unanswerable: false,
          correctly_flagged_unanswerable: false,
          guardrail_triggered: false,
          guardrail_outcome: 'grounded_answer',
          trap_category: null,
          latency_ms: 28,
          answer_preview: 'Answer [1]...',
        },
        {
          question_id: 'Q57_TRAP',
          question_text: 'How does Kubernetes HPA scale pods?',
          expected_doc: '',
          expected_page: 0,
          retrieved_docs: [],
          retrieved_pages: [],
          cited_docs: [],
          cited_pages: [],
          top_similarity_score: 0,
          raw_top_similarity_score: 0.04,
          recall_hit: false,
          citation_accuracy: true,
          is_unanswerable: true,
          correctly_flagged_unanswerable: true,
          guardrail_triggered: true,
          guardrail_outcome: 'true_reject',
          trap_category: 'near_domain',
          latency_ms: 22.8,
          answer_preview: 'Không đủ thông tin...',
        },
      ],
    });

    render(
      <BenchmarkView
        isAdmin={true}
        courseId={1}
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        viewMode="benchmark"
      />
    );

    await user.click(screen.getByRole('button', { name: 'Run Live Review' }));

    expect(await screen.findByText(/Phân Tích Chi Tiết Cơ Chế Chống Ảo Giác/i)).toBeInTheDocument();
    expect(screen.getByText('Guardrail F1: 100%')).toBeInTheDocument();
    expect(screen.getByText('Chặn câu bẫy đúng (True Rejects)')).toBeInTheDocument();
    expect(screen.getByText('Chặn nhầm câu hợp lệ (False Refusal)')).toBeInTheDocument();
    expect(screen.getByText('Biên an toàn ngưỡng (Safety Margin)')).toBeInTheDocument();
    expect(screen.getByText('+0.87')).toBeInTheDocument();

    expect(screen.getByText('Q01')).toBeInTheDocument();
    expect(screen.getByText('Q57_TRAP')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Câu bẫy chống ảo giác \(1\)/i }));

    expect(screen.queryByText('Q01')).not.toBeInTheDocument();
    expect(screen.getByText('Q57_TRAP')).toBeInTheDocument();
    expect(screen.getByText('Bẫy cận miền / chéo môn')).toBeInTheDocument();
    expect(screen.getByText('0.040 < 0.50')).toBeInTheDocument();
  });
});
