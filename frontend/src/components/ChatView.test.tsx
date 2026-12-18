import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ChatView } from './ChatView';
import { chatApi } from '../services/api';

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

describe('ChatView citation parsing, SSE streaming, guardrails, and error states', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('locks chat input and disables quick prompts when zero source documents are selected', () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch');

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set()}
        totalDocsCount={3}
      />
    );

    expect(screen.getByText('0 tài liệu (Chat bị khóa)')).toBeInTheDocument();
    expect(screen.getByText('Bạn chưa chọn tài liệu nguồn nào.')).toBeInTheDocument();

    const textarea = screen.getByPlaceholderText(
      'Vui lòng chọn tài liệu ở Bảng Nguồn (cột trái) để đặt câu hỏi...'
    );
    expect(textarea).toBeDisabled();
    expect(screen.getByTitle('Gửi câu hỏi')).toBeDisabled();
    expect(
      screen.getByRole('button', { name: /Tiêu chuẩn Vấn đề Kỹ thuật Phức tạp/ })
    ).toBeDisabled();
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it('loads session history and parses/normalizes [N], [Nguồn N], and [Doc - Trang X] citation badges cleanly', async () => {
    const user = userEvent.setup();
    const onOpenCitation = vi.fn();

    vi.spyOn(chatApi, 'getMessages').mockResolvedValueOnce([
      {
        id: 'm1',
        role: 'user',
        content: 'Hãy phân biệt FR và NFR.',
        created_at: '2026-12-04T10:00:00Z',
        citations: [],
      },
      {
        id: 'm2',
        role: 'assistant',
        content:
          '**Yêu cầu chức năng** được mô tả tại [Nguồn 1] 1. và [1][1], còn **NFR** xem ở [Requirements.pdf - Trang 2] và mục chưa ánh xạ [9].',
        has_insufficient_info: false,
        created_at: '2026-12-04T10:00:05Z',
        citations: [
          {
            index: 1,
            document_id: 10,
            document_name: 'Requirements.pdf',
            page_number: 1,
            similarity_score: 0.94,
            snippet: 'Functional requirements specify system behaviors.',
          },
          {
            index: 2,
            document_id: 10,
            document_name: 'Requirements.pdf',
            page_number: 2,
            similarity_score: 0.88,
            snippet: 'Non-functional requirements specify quality attributes.',
          },
        ],
      },
    ]);

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={onOpenCitation}
        selectedDocIds={new Set(['10'])}
        totalDocsCount={1}
        activeSessionId="session-42"
      />
    );

    expect(await screen.findByText('Hãy phân biệt FR và NFR.')).toBeInTheDocument();

    // Normalized [Nguồn 1] 1. and [1][1] become clickable [1] inline buttons
    const inlineOneButtons = screen.getAllByRole('button', { name: '[1]' });
    expect(inlineOneButtons).toHaveLength(2);

    await user.click(inlineOneButtons[0]);
    expect(onOpenCitation).toHaveBeenCalledWith({
      index: 1,
      documentId: 10,
      doc: 'Requirements.pdf',
      page: 1,
      chunkId: 'c_10_p1',
      cosine: 0.94,
      snippet: 'Functional requirements specify system behaviors.',
    });

    // [Requirements.pdf - Trang 2] renders clickable citation badge matched to citation 2
    const pageBadge = screen.getByRole('button', { name: 'Requirements.pdf • Trang 2' });
    await user.click(pageBadge);
    expect(onOpenCitation).toHaveBeenLastCalledWith({
      index: 2,
      documentId: 10,
      doc: 'Requirements.pdf',
      page: 2,
      chunkId: 'c_10_p2',
      cosine: 0.88,
      snippet: 'Non-functional requirements specify quality attributes.',
    });

    // Unmatched [9] stays plain text (not a button)
    expect(screen.getByText('[9]')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: '[9]' })).not.toBeInTheDocument();

    // Quick citation strip at the bottom of the assistant message
    const stripBtn = screen.getByRole('button', { name: /\[1\]\s*Requirements\.pdf • Trang 1/ });
    await user.click(stripBtn);
    expect(onOpenCitation).toHaveBeenCalledTimes(3);
  });

  it('deduplicates adjacent [1] [Doc - Trang X] patterns and auto-sends pendingAssistantPrompt when sources are selected', async () => {
    const user = userEvent.setup();
    const onOpenCitation = vi.fn();
    const onConsumePendingPrompt = vi.fn();

    vi.spyOn(chatApi, 'getMessages').mockResolvedValueOnce([]);
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      createSseResponse([
        'event: done\ndata: ' +
          JSON.stringify({
            content: 'Theo [1] [Architecture.pdf - Trang 4], hệ thống tách module rõ ràng.',
            has_insufficient_info: false,
            citations: [
              {
                index: 1,
                document_id: 12,
                document_name: 'Architecture.pdf',
                page_number: 4,
                similarity_score: 0.91,
                snippet: 'Modular decomposition separates concerns.',
              },
            ],
          }) +
          '\n\n',
      ])
    );

    const { rerender } = render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={onOpenCitation}
        selectedDocIds={new Set(['12'])}
        totalDocsCount={1}
        activeSessionId="session-88"
      />
    );

    // Wait for initial session history load to settle before triggering follow-up prompt
    await waitFor(() => {
      expect(chatApi.getMessages).toHaveBeenCalledWith('session-88');
    });

    rerender(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={onOpenCitation}
        selectedDocIds={new Set(['12'])}
        totalDocsCount={1}
        activeSessionId="session-88"
        pendingAssistantPrompt="Giải thích phân tách module"
        onConsumePendingPrompt={onConsumePendingPrompt}
      />
    );

    expect(onConsumePendingPrompt).toHaveBeenCalledTimes(1);
    expect(await screen.findByText('Giải thích phân tách module')).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByRole('button', { name: '[1]' })).toBeInTheDocument();
    });
    expect(screen.queryByRole('button', { name: 'Architecture.pdf • Trang 4' })).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: '[1]' }));
    expect(onOpenCitation).toHaveBeenCalledWith(
      expect.objectContaining({ documentId: 12, doc: 'Architecture.pdf', page: 4 })
    );
  });

  it('prefills input with pendingAssistantPrompt when zero sources are selected and handles network errors', async () => {
    const user = userEvent.setup();
    const onConsumePendingPrompt = vi.fn();

    vi.spyOn(chatApi, 'getMessages').mockRejectedValueOnce(new Error('History load failed'));
    vi.spyOn(globalThis, 'fetch').mockRejectedValueOnce(new Error('Network offline'));

    const { rerender } = render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set()}
        totalDocsCount={1}
        activeSessionId="session-89"
        pendingAssistantPrompt="Ôn lại chương 2"
        onConsumePendingPrompt={onConsumePendingPrompt}
      />
    );

    expect(onConsumePendingPrompt).toHaveBeenCalledTimes(1);
    const lockedInput = screen.getByPlaceholderText(
      'Vui lòng chọn tài liệu ở Bảng Nguồn (cột trái) để đặt câu hỏi...'
    ) as HTMLTextAreaElement;
    expect(lockedInput.value).toBe('Ôn lại chương 2');

    // Once user selects a source document and submits, network rejection renders system error card (not guardrail)
    rerender(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set(['5'])}
        totalDocsCount={1}
        activeSessionId="session-89"
      />
    );

    await user.click(screen.getByTitle('Gửi câu hỏi'));
    expect(await screen.findByText('Lỗi kết nối API: Network offline')).toBeInTheDocument();
    expect(
      screen.queryByText('Cảnh báo Chống Ảo Giác (Anti-Hallucination Guardrail):')
    ).not.toBeInTheDocument();
  });

  it('creates a session when needed, streams SSE tokens, finalizes citations, and renders guardrail banner only when insufficient', async () => {
    const user = userEvent.setup();
    localStorage.setItem('smartstudy_access_token', 'jwt-student');
    const onSessionCreated = vi.fn();
    const onOpenCitation = vi.fn();

    const createSessionSpy = vi
      .spyOn(chatApi, 'createSession')
      .mockResolvedValueOnce({ id: 77, title: 'Giá cổ phiếu' });

    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      createSseResponse([
        'event: token\ndata: {"token":"Không có thông tin "}\n\n',
        'event: done\ndata: ' +
          JSON.stringify({
            content: 'Tài liệu môn học không chứa thông tin giá cổ phiếu [1].',
            has_insufficient_info: true,
            citations: [
              {
                index: 1,
                document_id: 5,
                document_name: 'DeCuong.pdf',
                page_number: 1,
                similarity_score: 0.31,
                snippet: 'Course syllabus covers software engineering topics only.',
              },
            ],
          }) +
          '\n\n',
      ])
    );

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={onOpenCitation}
        selectedDocIds={new Set(['5'])}
        totalDocsCount={1}
        courseId={1}
        onSessionCreated={onSessionCreated}
      />
    );

    const textarea = screen.getByPlaceholderText(
      'Đặt câu hỏi cho 1 tài liệu bài giảng đã chọn... (Enter để gửi)'
    );
    await user.type(textarea, 'Giá cổ phiếu Apple hôm nay?{Enter}');

    await waitFor(() => {
      expect(createSessionSpy).toHaveBeenCalledWith(1, 'Giá cổ phiếu Apple hôm nay?');
    });
    expect(onSessionCreated).toHaveBeenCalledWith('77');

    expect(
      await screen.findByText(/Tài liệu môn học không chứa thông tin giá cổ phiếu/)
    ).toBeInTheDocument();
    expect(
      screen.getByText('Cảnh báo Chống Ảo Giác (Anti-Hallucination Guardrail):')
    ).toBeInTheDocument();
    expect(screen.queryByText('Thông báo lỗi hệ thống / kết nối API')).not.toBeInTheDocument();

    const [, requestInit] = fetchSpy.mock.calls[0];
    expect(JSON.parse(String(requestInit?.body))).toEqual({
      query: 'Giá cổ phiếu Apple hôm nay?',
      selected_document_ids: [5],
    });

    await user.click(screen.getByRole('button', { name: '[1]' }));
    expect(onOpenCitation).toHaveBeenCalledWith(
      expect.objectContaining({ documentId: 5, doc: 'DeCuong.pdf', page: 1 })
    );
  });

  it('refreshes expired token on 401 SSE response and retries stream', async () => {
    const user = userEvent.setup();
    localStorage.setItem('smartstudy_access_token', 'expired-jwt');
    localStorage.setItem('smartstudy_refresh_token', 'valid-refresh');

    vi.spyOn(chatApi, 'getMessages').mockResolvedValueOnce([]);

    const fetchSpy = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(new Response(JSON.stringify({ detail: 'Expired' }), { status: 401 }))
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({ access_token: 'fresh-jwt', refresh_token: 'fresh-refresh' }),
          { status: 200 }
        )
      )
      .mockResolvedValueOnce(
        createSseResponse([
          'event: done\ndata: {"content":"Đã xác thực lại thành công.","has_insufficient_info":false,"citations":[]}\n\n',
        ])
      );

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set(['5'])}
        totalDocsCount={1}
        activeSessionId="99"
      />
    );

    const textarea = screen.getByPlaceholderText(
      'Đặt câu hỏi cho 1 tài liệu bài giảng đã chọn... (Enter để gửi)'
    );
    await user.type(textarea, 'RAG hoạt động thế nào?');
    await user.click(screen.getByTitle('Gửi câu hỏi'));

    expect(await screen.findByText('Đã xác thực lại thành công.')).toBeInTheDocument();
    expect(localStorage.getItem('smartstudy_access_token')).toBe('fresh-jwt');
    expect(localStorage.getItem('smartstudy_refresh_token')).toBe('fresh-refresh');
    expect(fetchSpy).toHaveBeenCalledTimes(3);
  });

  it('shows system error card without guardrail on HTTP 500 and retries failed query cleanly', async () => {
    const user = userEvent.setup();
    localStorage.setItem('smartstudy_access_token', 'jwt-student');
    vi.spyOn(chatApi, 'getMessages').mockResolvedValueOnce([]);

    const fetchSpy = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ detail: 'ChromaDB unavailable' }), { status: 500 })
      )
      .mockResolvedValueOnce(
        createSseResponse([
          'event: done\ndata: {"content":"Phản hồi thành công sau khi thử lại.","has_insufficient_info":false,"citations":[]}\n\n',
        ])
      );

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set(['5'])}
        totalDocsCount={1}
        activeSessionId="105"
      />
    );

    const textarea = screen.getByPlaceholderText(
      'Đặt câu hỏi cho 1 tài liệu bài giảng đã chọn... (Enter để gửi)'
    );
    await user.type(textarea, 'Giải thích Kiến trúc RAG{Enter}');

    expect(await screen.findByText('Thông báo lỗi hệ thống / kết nối API')).toBeInTheDocument();
    expect(
      screen.getByText('Không thể kết nối hoặc yêu cầu thất bại: ChromaDB unavailable')
    ).toBeInTheDocument();
    expect(
      screen.queryByText('Cảnh báo Chống Ảo Giác (Anti-Hallucination Guardrail):')
    ).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Thử lại câu hỏi này' }));

    expect(await screen.findByText('Phản hồi thành công sau khi thử lại.')).toBeInTheDocument();
    expect(fetchSpy).toHaveBeenCalledTimes(2);
  });

  it('handles SSE event: error and allows stopping an in-flight stream', async () => {
    const user = userEvent.setup();
    vi.spyOn(chatApi, 'getMessages').mockResolvedValueOnce([]);

    let streamResolve!: (res: Response) => void;
    const pendingFetch = new Promise<Response>((resolve) => {
      streamResolve = resolve;
    });

    vi.spyOn(globalThis, 'fetch')
      .mockReturnValueOnce(pendingFetch)
      .mockResolvedValueOnce(
        createSseResponse([
          'event: error\ndata: {"message":"LLM timeout","error_code":"LLM_TIMEOUT"}\n\n',
        ])
      );

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set(['5'])}
        totalDocsCount={1}
        activeSessionId="106"
      />
    );

    const textarea = screen.getByPlaceholderText(
      'Đặt câu hỏi cho 1 tài liệu bài giảng đã chọn... (Enter để gửi)'
    );
    await user.type(textarea, 'Câu hỏi 1{Enter}');

    const stopBtn = await screen.findByTitle('Dừng sinh câu trả lời');
    await user.click(stopBtn);

    // Resolving after abort should leave UI unlocked and without error card
    streamResolve(createSseResponse([]));
    await waitFor(() => {
      expect(screen.getByTitle('Gửi câu hỏi')).toBeInTheDocument();
    });
    expect(screen.queryByText('Thông báo lỗi hệ thống / kết nối API')).not.toBeInTheDocument();

    await user.type(textarea, 'Câu hỏi 2{Enter}');
    expect(await screen.findByText('Lỗi xử lý AI: LLM timeout')).toBeInTheDocument();
  });

  it('preserves citations when SSE chunks split right between event and data lines', async () => {
    const user = userEvent.setup();
    vi.spyOn(chatApi, 'getMessages').mockResolvedValueOnce([]);
    const onOpenCitation = vi.fn();

    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      createSseResponse([
        'event: token\n',
        'data: {"token":"Scrum có "}\n\nevent: done\n',
        'data: {"content":"Scrum có Product Owner [1].","has_insufficient_info":false,"citations":[{"index":1,"document_id":5,"document_name":"DeCuong.pdf","page_number":3,"similarity_score":0.91,"snippet":"Product Owner"}]}\n\n',
      ])
    );

    render(
      <ChatView
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        onOpenCitation={onOpenCitation}
        selectedDocIds={new Set(['5'])}
        totalDocsCount={1}
        activeSessionId="208"
      />
    );

    const textarea = screen.getByPlaceholderText(
      'Đặt câu hỏi cho 1 tài liệu bài giảng đã chọn... (Enter để gửi)'
    );
    await user.type(textarea, 'Scrum có gì?{Enter}');

    expect(await screen.findByText(/Scrum có Product Owner/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: '[1]' }));
    expect(onOpenCitation).toHaveBeenCalledWith(
      expect.objectContaining({ documentId: 5, doc: 'DeCuong.pdf', page: 3 })
    );
  });

  it('displays course-scoped quick suggestion prompts tailored to CMU-SE 403', () => {
    render(
      <ChatView
        courseCode="CMU-SE 403"
        courseTitle="Software Architecture & Design"
        onOpenCitation={vi.fn()}
        selectedDocIds={new Set(['1', '2'])}
        totalDocsCount={2}
      />
    );

    expect(
      screen.getByRole('button', { name: /3 nhóm Architectural Drivers.*CMU-SE 403/i })
    ).toBeInTheDocument();
    expect(
      screen.getByRole('button', { name: /Architectural Alignment/i })
    ).toBeInTheDocument();
    expect(
      screen.queryByRole('button', { name: /Tiêu chuẩn Vấn đề Kỹ thuật Phức tạp/i })
    ).not.toBeInTheDocument();
  });
});
