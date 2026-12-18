import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ThemeProvider } from '../context/ThemeContext';
import { AuthProvider } from '../context/AuthContext';
import { UnifiedRAGApp } from './UnifiedRAGApp';
import { ChatView } from './ChatView';
import { QuizView } from './QuizView';
import { AdminUsersView, type AdminUserItem } from './AdminUsersView';
import { adminApi, apiClient, authApi, chatApi, courseApi, documentApi, quizApi } from '../services/api';
import type { RoleName, User } from '../types/auth';

const buildUser = (role: RoleName, overrides: Partial<User> = {}): User => ({
  id: `${role.toLowerCase()}-1`,
  email: `${role.toLowerCase()}@duytan.edu.vn`,
  full_name: role === 'ADMIN' ? 'Quản trị viên Hệ thống' : 'Sinh viên Test',
  role_id: role === 'ADMIN' ? 1 : 3,
  is_active: true,
  created_at: '2026-09-01T00:00:00Z',
  role: { id: role === 'ADMIN' ? 1 : 3, name: role },
  ...overrides,
});

const createSseResponse = (chunks: string[], status = 200): Response => {
  const encoder = new TextEncoder();
  const stream = new ReadableStream<Uint8Array>({
    start(controller) {
      for (const chunk of chunks) {
        controller.enqueue(encoder.encode(chunk));
      }
      controller.close();
    },
  });
  return new Response(stream, {
    status,
    headers: { 'Content-Type': 'text/event-stream' },
  });
};

describe('Audit fixes frontend regressions (Findings 4, 11, 12)', () => {
  const originalAdapter = apiClient.defaults.adapter;

  beforeEach(() => {
    localStorage.clear();
    window.history.replaceState(null, '', '/');
    apiClient.defaults.adapter = async (config) => {
      throw new Error(`Unexpected unmocked API call: ${config.method} ${config.url}`);
    };
  });

  afterEach(() => {
    apiClient.defaults.adapter = originalAdapter;
    vi.restoreAllMocks();
    localStorage.clear();
    window.history.replaceState(null, '', '/');
  });

  it('Finding 4a: returns to LandingView without hanging spinner when expired session triggers auth-logout', async () => {
    const expiredUser = buildUser('STUDENT');
    localStorage.setItem('smartstudy_access_token', 'expired-token');
    localStorage.setItem('smartstudy_refresh_token', 'expired-refresh');
    localStorage.setItem('smartstudy_user', JSON.stringify(expiredUser));

    vi.spyOn(authApi, 'getMe').mockRejectedValueOnce({ response: { status: 401 } });
    vi.spyOn(courseApi, 'getCourses').mockRejectedValue({ response: { status: 401 } });

    render(
      <ThemeProvider>
        <AuthProvider>
          <UnifiedRAGApp />
        </AuthProvider>
      </ThemeProvider>
    );

    const startButtons = await screen.findAllByRole('button', { name: 'Bắt đầu ngay' });
    expect(startButtons.length).toBeGreaterThan(0);
    expect(
      screen.queryByText('Đang xác thực phiên học tập và tải tài liệu môn học...')
    ).not.toBeInTheDocument();
  });

  it('Finding 4b: ChatView dispatches auth-updated on SSE refresh success and auth-logout on refresh failure', async () => {
    const user = userEvent.setup();
    vi.spyOn(chatApi, 'getMessages').mockResolvedValue([]);

    localStorage.setItem('smartstudy_access_token', 'acc-old');
    localStorage.setItem('smartstudy_refresh_token', 'ref-old');
    localStorage.setItem('smartstudy_user', JSON.stringify(buildUser('STUDENT')));

    let updatedEvents = 0;
    let logoutEvents = 0;
    const onUpdated = () => { updatedEvents += 1; };
    const onLogout = () => { logoutEvents += 1; };
    window.addEventListener('auth-updated', onUpdated);
    window.addEventListener('auth-logout', onLogout);

    const fetchSpy = vi
      .spyOn(globalThis, 'fetch')
      // Query 1: initial 401 -> refresh succeeds -> retry succeeds
      .mockResolvedValueOnce(new Response(null, { status: 401 }))
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ access_token: 'acc-new', refresh_token: 'ref-new' }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      )
      .mockResolvedValueOnce(
        createSseResponse([
          'event: done\ndata: {"content":"OK sau refresh [1].","has_insufficient_info":false,"citations":[{"index":1,"document_id":1,"document_name":"Doc.pdf","page_number":1,"similarity_score":0.9,"snippet":"ok"}]}\n\n',
        ])
      )
      // Query 2: initial 401 -> refresh fails (401)
      .mockResolvedValueOnce(new Response(null, { status: 401 }))
      .mockResolvedValueOnce(new Response(null, { status: 401 }));

    try {
      render(
        <ChatView
          courseCode="CMU-SE 450"
          courseTitle="Capstone Project 1"
          onOpenCitation={vi.fn()}
          selectedDocIds={new Set(['1'])}
          totalDocsCount={1}
          activeSessionId="301"
        />
      );

      const textarea = screen.getByPlaceholderText(
        'Đặt câu hỏi cho 1 tài liệu bài giảng đã chọn... (Enter để gửi)'
      );
      await user.type(textarea, 'Câu hỏi 1{Enter}');
      expect(await screen.findByText(/OK sau refresh/)).toBeInTheDocument();
      expect(updatedEvents).toBe(1);
      expect(localStorage.getItem('smartstudy_access_token')).toBe('acc-new');
      expect(localStorage.getItem('smartstudy_refresh_token')).toBe('ref-new');

      await user.type(textarea, 'Câu hỏi 2{Enter}');
      await waitFor(() => {
        expect(logoutEvents).toBe(1);
      });
      expect(localStorage.getItem('smartstudy_access_token')).toBeNull();
      expect(localStorage.getItem('smartstudy_refresh_token')).toBeNull();
      expect(localStorage.getItem('smartstudy_user')).toBeNull();
      expect(fetchSpy).toHaveBeenCalledTimes(5);
    } finally {
      window.removeEventListener('auth-updated', onUpdated);
      window.removeEventListener('auth-logout', onLogout);
    }
  });

  it('Finding 11: QuizView prevents double-submission while submitQuiz is pending', async () => {
    const user = userEvent.setup();

    vi.spyOn(documentApi, 'getDocuments').mockResolvedValue([
      { id: 1, file_name: 'Lecture_01.pdf', total_pages: 5, total_chunks: 8, status: 'INDEXED' },
    ]);
    vi.spyOn(quizApi, 'getQuizzes').mockResolvedValue([]);
    vi.spyOn(quizApi, 'getCourseAttempts').mockResolvedValue([]);
    vi.spyOn(quizApi, 'generatePracticeQuiz').mockResolvedValueOnce({
      id: 99,
      title: 'Đề kiểm tra double submit',
      difficulty: 'mixed',
      total_questions: 2,
      questions: [
        {
          id: 1001,
          question_index: 1,
          question_text: 'Câu 1 là gì?',
          options: ['Opt A', 'Opt B', 'Opt C', 'Opt D'],
          topic: 'Topic 1',
          source_doc_name: 'Lecture_01.pdf',
          source_document_id: 1,
          source_page_number: 1,
        },
        {
          id: 1002,
          question_index: 2,
          question_text: 'Câu 2 là gì?',
          options: ['Opt 1', 'Opt 2', 'Opt 3', 'Opt 4'],
          topic: 'Topic 2',
          source_doc_name: 'Lecture_01.pdf',
          source_document_id: 1,
          source_page_number: 2,
        },
      ],
    });

    let resolveSubmit!: (value: any) => void;
    const submitSpy = vi.spyOn(quizApi, 'submitQuiz').mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveSubmit = resolve;
        })
    );

    render(<QuizView courseId={1} courseCode="CMU-SE 450" isLecturerOrAdmin={false} />);

    await user.click(await screen.findByRole('button', { name: /Bắt Đầu Biên Soạn & Làm Đề 20 Câu/i }));
    expect(await screen.findByText('Câu 1 là gì?')).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Opt A/i }));
    await user.click(screen.getByRole('button', { name: /Câu tiếp theo/i }));
    await user.click(screen.getByRole('button', { name: /Opt 1/i }));

    const finishBtn = screen.getByRole('button', { name: /Hoàn thành & Nộp bài/i });
    await user.click(finishBtn);

    await waitFor(() => {
      expect(submitSpy).toHaveBeenCalledTimes(1);
      expect(screen.getByRole('button', { name: /Đang chấm điểm/i })).toBeDisabled();
      expect(screen.getByRole('button', { name: /Hoàn thành & Nộp bài/i })).toBeDisabled();
    });

    await user.click(screen.getByRole('button', { name: /Hoàn thành & Nộp bài/i }));
    expect(submitSpy).toHaveBeenCalledTimes(1);

    resolveSubmit({
      attempt_id: 'att-99',
      quiz_id: 99,
      quiz_title: 'Đề kiểm tra double submit',
      score: 2,
      correct_count: 2,
      wrong_count: 0,
      unanswered_count: 0,
      total_questions: 2,
      percentage: 100,
      score_scale_10: 10,
      grade_label: 'Xuất sắc',
      duration_seconds: 15,
      study_advice: {
        is_perfect_score: true,
        overall_summary: 'Xuất sắc!',
        mastered_topics: ['Topic 1', 'Topic 2'],
        weak_topics: [],
        next_steps: ['Tiếp tục phát huy'],
      },
      results: [],
    });

    expect(await screen.findByText('10.0 / 10')).toBeInTheDocument();
  });

  it('Finding 12a: AdminUsersView calls onFilterChange immediately for role and debounces search without firing on mount', async () => {
    const user = userEvent.setup();
    const filterSpy = vi.fn();
    const sampleUsers: AdminUserItem[] = [
      { id: '1', name: 'Server User One', email: 'one@duytan.edu.vn', role: 'LECTURER', active: true, createdAt: '2026-09-01' },
    ];

    render(
      <AdminUsersView
        users={sampleUsers}
        onToggleStatus={vi.fn()}
        onChangeRole={vi.fn()}
        onFilterChange={filterSpy}
      />
    );

    // Not called on initial mount
    expect(filterSpy).not.toHaveBeenCalled();

    // Role select triggers immediately
    const roleFilterSelect = screen.getByDisplayValue('Tất cả vai trò');
    await user.selectOptions(roleFilterSelect, 'LECTURER');
    expect(filterSpy).toHaveBeenCalledTimes(1);
    expect(filterSpy).toHaveBeenLastCalledWith({ role: 'LECTURER', search: '' });

    // Search debounces by ~250ms
    const searchInput = screen.getByPlaceholderText('Tìm tài khoản theo email hoặc họ tên...');
    await user.type(searchInput, 'tam');
    await waitFor(
      () => {
        expect(filterSpy).toHaveBeenCalledWith({ role: 'LECTURER', search: 'tam' });
      },
      { timeout: 1000 }
    );
  });

  it('Finding 12b: UnifiedRAGApp triggers server-side adminApi.getUsers calls on role and search filter changes', async () => {
    const user = userEvent.setup();
    const adminUser = buildUser('ADMIN');
    window.history.replaceState(null, '', '/admin/users');
    localStorage.setItem('smartstudy_access_token', 'token-admin');
    localStorage.setItem('smartstudy_refresh_token', 'refresh-admin');
    localStorage.setItem('smartstudy_user', JSON.stringify(adminUser));

    vi.spyOn(authApi, 'getMe').mockResolvedValue(adminUser);
    vi.spyOn(courseApi, 'getCourses').mockResolvedValue([]);
    vi.spyOn(chatApi, 'getSessions').mockResolvedValue([]);
    vi.spyOn(documentApi, 'getDocuments').mockResolvedValue([]);
    vi.spyOn(adminApi, 'getRagConfig').mockResolvedValue({
      cosine_threshold: 0.5,
      top_k: 4,
      chunk_size: 600,
      chunk_overlap: 100,
    });
    const getUsersSpy = vi.spyOn(adminApi, 'getUsers').mockResolvedValue([adminUser]);

    render(
      <ThemeProvider>
        <AuthProvider>
          <UnifiedRAGApp />
        </AuthProvider>
      </ThemeProvider>
    );

    const appRoleSelect = await screen.findByDisplayValue('Tất cả vai trò');
    await user.selectOptions(appRoleSelect, 'LECTURER');
    await waitFor(() => {
      expect(getUsersSpy).toHaveBeenCalledWith('LECTURER', undefined, 0, 50);
    });

    const appSearchInput = screen.getByPlaceholderText('Tìm tài khoản theo email hoặc họ tên...');
    await user.type(appSearchInput, 'duytan');
    await waitFor(
      () => {
        expect(getUsersSpy).toHaveBeenCalledWith('LECTURER', 'duytan', 0, 50);
      },
      { timeout: 1000 }
    );
  });
});
