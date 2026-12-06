import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { CitationDrawer, type CitationData } from './CitationDrawer';
import { documentApi, type DocumentPageContent } from '../services/api';

const makeCitation = (overrides: Partial<CitationData> = {}): CitationData => ({
  index: 1,
  documentId: 42,
  doc: 'Software_Engineering_Requirements_CMU.pdf',
  page: 3,
  chunkId: 'c_42_p3',
  cosine: 0.924,
  snippet: 'Functional Requirements define specific behaviors and services of the system.',
  ...overrides,
});

describe('CitationDrawer full-page content, PDF preview, and fallback states', () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders nothing when citation is null', () => {
    const { container } = render(<CitationDrawer citation={null} onClose={vi.fn()} />);
    expect(container.firstChild).toBeNull();
  });

  it('fetches full untruncated page text and inline PDF blob, highlights snippet, and toggles PDF preview', async () => {
    const user = userEvent.setup();
    const citation = makeCitation();
    const longPrefix = 'Chapter 1: Requirements Engineering overview. '.repeat(10);
    const longSuffix = ' Non-functional requirements govern performance and security.'.repeat(8);
    const fullText = `${longPrefix}${citation.snippet}${longSuffix}`;

    const pagePayload: DocumentPageContent = {
      document_id: 42,
      document_name: citation.doc,
      page_number: 3,
      total_pages: 14,
      full_text: fullText,
      char_count: fullText.length,
      source: 'pdf_file',
    };

    const pageSpy = vi
      .spyOn(documentApi, 'getDocumentPageContent')
      .mockResolvedValueOnce(pagePayload);
    const pdfSpy = vi
      .spyOn(documentApi, 'fetchDocumentBlobUrl')
      .mockResolvedValueOnce('blob:http://localhost/doc-42');
    const revokeSpy = vi.spyOn(window.URL, 'revokeObjectURL').mockImplementation(() => {});

    const { container, unmount } = render(
      <CitationDrawer citation={citation} onClose={vi.fn()} />
    );

    const dialog = screen.getByRole('dialog', { name: 'Căn cứ và trích dẫn bài giảng' });
    expect(dialog).toBeInTheDocument();
    expect(screen.getByText(citation.doc)).toBeInTheDocument();
    expect(screen.getByText('92% (0.924)')).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText('Toàn bộ nội dung Trang 3')).toBeInTheDocument();
    });

    expect(pageSpy).toHaveBeenCalledWith(42, 3);
    expect(pdfSpy).toHaveBeenCalledWith(42);
    expect(screen.getByText('Trang 3 / 14')).toBeInTheDocument();
    expect(container.textContent).toContain(longPrefix.trim());
    expect(container.textContent).toContain(longSuffix.trim());

    const mark = container.querySelector('mark');
    expect(mark).not.toBeNull();
    expect(mark).toHaveTextContent(citation.snippet);

    const iframe = screen.getByTitle(`${citation.doc} - Trang 3`) as HTMLIFrameElement;
    expect(iframe.src).toContain('blob:http://localhost/doc-42#page=3');

    const newTabLink = screen.getByTitle('Mở PDF ở tab mới') as HTMLAnchorElement;
    expect(newTabLink.href).toContain('blob:http://localhost/doc-42#page=3');

    // Toggle PDF preview off and back on without re-fetching blob URL
    await user.click(screen.getByRole('button', { name: 'Ẩn trình xem PDF' }));
    expect(screen.queryByTitle(`${citation.doc} - Trang 3`)).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Xem trang PDF gốc (Trang 3)' }));
    expect(screen.getByTitle(`${citation.doc} - Trang 3`)).toBeInTheDocument();
    expect(pdfSpy).toHaveBeenCalledTimes(1);

    unmount();
    expect(revokeSpy).toHaveBeenCalledWith('blob:http://localhost/doc-42');
  });

  it('falls back to saved snippet when page fetch fails and displays PDF error when blob fetch fails', async () => {
    const citation = makeCitation();

    vi.spyOn(documentApi, 'getDocumentPageContent').mockRejectedValueOnce(
      new Error('Page extraction failed')
    );
    vi.spyOn(documentApi, 'fetchDocumentBlobUrl').mockRejectedValueOnce(
      new Error('PDF missing')
    );

    const { container } = render(<CitationDrawer citation={citation} onClose={vi.fn()} />);

    expect(
      await screen.findByText('Không thể tải file PDF gốc từ máy chủ.')
    ).toBeInTheDocument();

    expect(screen.getByText('Nội dung trích dẫn nguyên văn')).toBeInTheDocument();
    const mark = container.querySelector('mark');
    expect(mark).not.toBeNull();
    expect(mark).toHaveTextContent(citation.snippet);
  });

  it('skips API calls when documentId is absent and supports copy, close buttons, backdrop, and ESC', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    const writeTextMock = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: writeTextMock },
      configurable: true,
    });

    const pageSpy = vi.spyOn(documentApi, 'getDocumentPageContent');
    const pdfSpy = vi.spyOn(documentApi, 'fetchDocumentBlobUrl');
    const citation = makeCitation({ documentId: undefined });

    render(<CitationDrawer citation={citation} onClose={onClose} />);

    expect(pageSpy).not.toHaveBeenCalled();
    expect(pdfSpy).not.toHaveBeenCalled();
    expect(screen.getByText('Nội dung trích dẫn nguyên văn')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Xem trang PDF gốc/ })).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Sao chép' }));
    expect(writeTextMock).toHaveBeenCalledWith(citation.snippet);
    expect(screen.getByText('Đã chép')).toBeInTheDocument();

    await user.keyboard('{Escape}');
    expect(onClose).toHaveBeenCalledTimes(1);

    await user.click(screen.getByRole('button', { name: 'Đóng' }));
    expect(onClose).toHaveBeenCalledTimes(2);

    await user.click(screen.getByRole('button', { name: 'Đã hiểu' }));
    expect(onClose).toHaveBeenCalledTimes(3);

    const backdrop = screen.getByRole('dialog', { name: 'Căn cứ và trích dẫn bài giảng' });
    await user.click(backdrop);
    expect(onClose).toHaveBeenCalledTimes(4);
  });
});
