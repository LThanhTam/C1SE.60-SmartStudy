import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ContextualInspector } from './ContextualInspector';
import type { CitationData } from './CitationDrawer';
import type { SourceDocumentItem } from './SourcesPanel';
import { documentApi, type DocumentPageContent } from '../services/api';

const makeCitation = (overrides: Partial<CitationData> = {}): CitationData => ({
  index: 1,
  documentId: 101,
  doc: 'Chuong3_RAG_Architecture.pdf',
  page: 2,
  chunkId: 'c_101_p2',
  cosine: 0.894,
  snippet: 'CourseScopedRetriever isolates vector embeddings per course namespace.',
  ...overrides,
});

const makePageContent = (
  pageNumber: number,
  fullText: string,
  totalPages = 5
): DocumentPageContent => ({
  document_id: 101,
  document_name: 'Chuong3_RAG_Architecture.pdf',
  page_number: pageNumber,
  total_pages: totalPages,
  full_text: fullText,
  char_count: fullText.length,
  source: 'pdf_file',
});

describe('ContextualInspector full-page citation inspection and navigation', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders nothing when closed and shows empty guidance state when open without selection', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();

    const { container, rerender } = render(
      <ContextualInspector
        isOpen={false}
        onClose={onClose}
        activeCitation={null}
        selectedDocForDetails={null}
        courseCode="CMU-SE 450"
      />
    );
    expect(container.firstChild).toBeNull();

    rerender(
      <ContextualInspector
        isOpen={true}
        onClose={onClose}
        activeCitation={null}
        selectedDocForDetails={null}
        courseCode="CMU-SE 450"
      />
    );

    expect(screen.getByText('Chưa chọn trích dẫn nào')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Đóng bảng chi tiết' }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('renders selected document metadata when selectedDocForDetails is active', () => {
    const doc: SourceDocumentItem = {
      id: '12',
      filename: 'DeCuong_CMU_SE450.pdf',
      pages: 18,
      chunks: 74,
      size: '1.40 MB',
      uploadedAt: '01/12/2026',
      status: 'indexed',
    };

    render(
      <ContextualInspector
        isOpen={true}
        onClose={vi.fn()}
        activeCitation={null}
        selectedDocForDetails={doc}
        courseCode="CMU-SE 450"
      />
    );

    expect(screen.getByText('DeCuong_CMU_SE450.pdf')).toBeInTheDocument();
    expect(screen.getByText('18 trang')).toBeInTheDocument();
    expect(screen.getByText('74 chunks')).toBeInTheDocument();
    expect(screen.getByText(/CMU-SE 450/)).toBeInTheDocument();
  });

  it('fetches and displays full untruncated page text with highlighted citation snippet', async () => {
    const citation = makeCitation();
    const longPrefix = 'Introduction to Retrieval-Augmented Generation. '.repeat(12);
    const longSuffix = ' Additional architectural details follow in later paragraphs.'.repeat(10);
    const fullText = `${longPrefix}${citation.snippet}${longSuffix}`;

    let resolvePage!: (val: DocumentPageContent) => void;
    const pendingPromise = new Promise<DocumentPageContent>((resolve) => {
      resolvePage = resolve;
    });

    const pageSpy = vi
      .spyOn(documentApi, 'getDocumentPageContent')
      .mockReturnValueOnce(pendingPromise);

    const { container } = render(
      <ContextualInspector
        isOpen={true}
        onClose={vi.fn()}
        activeCitation={citation}
        selectedDocForDetails={null}
        courseCode="CMU-SE 450"
      />
    );

    expect(screen.getByText('Đang tải đầy đủ nội dung Trang 2...')).toBeInTheDocument();

    resolvePage(makePageContent(2, fullText, 5));

    await waitFor(() => {
      expect(
        screen.getByText(`Toàn bộ nội dung Trang 2 (${fullText.length} ký tự):`)
      ).toBeInTheDocument();
    });

    expect(pageSpy).toHaveBeenCalledWith(101, 2);
    expect(screen.getByText('Trang 2/5')).toBeInTheDocument();
    expect(screen.getByText('Trang trích dẫn: 2')).toBeInTheDocument();
    expect(screen.getByText('Cosine: 89%')).toBeInTheDocument();
    expect(container.textContent).toContain(longPrefix.trim());
    expect(container.textContent).toContain(longSuffix.trim());

    const mark = container.querySelector('mark');
    expect(mark).not.toBeNull();
    expect(mark).toHaveTextContent(citation.snippet);
  });

  it('navigates previous/next pages, removes highlight off-page, enforces bounds, and passes viewed page to PDF modal', async () => {
    const user = userEvent.setup();
    const onOpenFullCitation = vi.fn();
    const citation = makeCitation({ page: 2 });

    const page2Text = `Page two header. ${citation.snippet} Page two footer.`;
    const page3Text = 'Page three discusses Cosine similarity thresholds and citation mapping.';
    const page1Text = 'Page one covers course objectives and system overview.';

    const pageSpy = vi
      .spyOn(documentApi, 'getDocumentPageContent')
      .mockImplementation(async (_docId, pageNum) => {
        if (pageNum === 1) return makePageContent(1, page1Text, 3);
        if (pageNum === 2) return makePageContent(2, page2Text, 3);
        return makePageContent(3, page3Text, 3);
      });

    const { container } = render(
      <ContextualInspector
        isOpen={true}
        onClose={vi.fn()}
        activeCitation={citation}
        selectedDocForDetails={null}
        onOpenFullCitation={onOpenFullCitation}
        courseCode="CMU-SE 450"
      />
    );

    await waitFor(() => {
      expect(container.querySelector('mark')).toHaveTextContent(citation.snippet);
    });

    const prevBtn = () => screen.getByRole('button', { name: 'Trang trước' });
    const nextBtn = () => screen.getByRole('button', { name: 'Trang sau' });

    expect(prevBtn()).toBeEnabled();
    expect(nextBtn()).toBeEnabled();

    // Navigate forward to page 3 (last page)
    await user.click(nextBtn());

    await waitFor(() => {
      expect(screen.getByText('Trang 3/3')).toBeInTheDocument();
    });
    expect(screen.getByText(page3Text)).toBeInTheDocument();
    expect(container.querySelector('mark')).toBeNull();
    expect(nextBtn()).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Về trang 2' })).toBeInTheDocument();

    // Opening PDF viewer from page 3 passes page: 3
    await user.click(screen.getByRole('button', { name: 'Mở trình xem trang PDF gốc (Trang 3)' }));
    expect(onOpenFullCitation).toHaveBeenCalledWith({ ...citation, page: 3 });

    // Jump back to cited page 2 via shortcut button
    await user.click(screen.getByRole('button', { name: 'Về trang 2' }));
    await waitFor(() => {
      expect(screen.getByText('Trang 2/3')).toBeInTheDocument();
    });
    expect(container.querySelector('mark')).toHaveTextContent(citation.snippet);
    expect(screen.queryByRole('button', { name: 'Về trang 2' })).not.toBeInTheDocument();

    // Navigate back to page 1 (first page)
    await user.click(prevBtn());
    await waitFor(() => {
      expect(screen.getByText('Trang 1/3')).toBeInTheDocument();
    });
    expect(screen.getByText(page1Text)).toBeInTheDocument();
    expect(prevBtn()).toBeDisabled();
    expect(pageSpy).toHaveBeenCalledTimes(4);
  });

  it('falls back to saved citation snippet on API error on cited page and shows empty message off-page', async () => {
    const user = userEvent.setup();
    const citation = makeCitation({ page: 2 });

    vi.spyOn(documentApi, 'getDocumentPageContent')
      .mockRejectedValueOnce({
        response: { data: { detail: 'Không tìm thấy file PDF gốc trên máy chủ' } },
      })
      .mockRejectedValueOnce(new Error('Network error'));

    const { container } = render(
      <ContextualInspector
        isOpen={true}
        onClose={vi.fn()}
        activeCitation={citation}
        selectedDocForDetails={null}
        courseCode="CMU-SE 450"
      />
    );

    expect(
      await screen.findByText(
        'Không tìm thấy file PDF gốc trên máy chủ (Đang hiển thị đoạn trích lưu sẵn)'
      )
    ).toBeInTheDocument();
    expect(container.querySelector('mark')).toHaveTextContent(citation.snippet);

    // Move to page 3 where API also fails -> must NOT show page 2's snippet
    await user.click(screen.getByRole('button', { name: 'Trang sau' }));

    expect(
      await screen.findByText(
        'Không thể tải đầy đủ nội dung trang tài liệu. (Đang hiển thị đoạn trích lưu sẵn)'
      )
    ).toBeInTheDocument();
    expect(screen.getByText('Trang này không có văn bản trích xuất.')).toBeInTheDocument();
    expect(screen.queryByText(citation.snippet)).not.toBeInTheDocument();
  });

  it('renders snippet directly without API call when documentId is absent, copies text, and switches allCitations', async () => {
    const user = userEvent.setup();
    const writeTextMock = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: writeTextMock },
      configurable: true,
    });

    const pageSpy = vi.spyOn(documentApi, 'getDocumentPageContent');
    const c1 = makeCitation({ index: 1, documentId: undefined, doc: 'Lecture1.pdf', page: 1 });
    const c2 = makeCitation({
      index: 2,
      documentId: 202,
      doc: 'Lecture2.pdf',
      page: 5,
      snippet: 'Second citation snippet text for selection.',
    });
    const onSelectCitation = vi.fn();

    render(
      <ContextualInspector
        isOpen={true}
        onClose={vi.fn()}
        activeCitation={c1}
        selectedDocForDetails={null}
        allCitations={[c1, c2]}
        onSelectCitation={onSelectCitation}
        courseCode="CMU-SE 450"
      />
    );

    expect(pageSpy).not.toHaveBeenCalled();
    expect(screen.queryByRole('button', { name: 'Trang trước' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Mở trình xem trang PDF gốc/ })).not.toBeInTheDocument();
    expect(screen.getByText(c1.snippet)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Sao chép' }));
    expect(writeTextMock).toHaveBeenCalledWith(c1.snippet);
    expect(screen.getByText('Đã sao chép')).toBeInTheDocument();

    expect(screen.getByText('Tất cả nguồn tham chiếu trong câu trả lời (2):')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /\[2\] Lecture2\.pdf/ }));
    expect(onSelectCitation).toHaveBeenCalledWith(c2);
  });
});
