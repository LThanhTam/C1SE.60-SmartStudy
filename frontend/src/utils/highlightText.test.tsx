import { describe, it, expect } from 'vitest';
import { render } from '@testing-library/react';
import { renderHighlightedPageText } from './highlightText';

describe('renderHighlightedPageText', () => {
  it('returns null when fullText is empty', () => {
    expect(renderHighlightedPageText('', 'some valid snippet text')).toBeNull();
  });

  it('returns plain fullText without <mark> when snippet is missing or shorter than 12 chars', () => {
    const fullText = 'Software engineering principles cover modularity and testing.';

    const { container: undefinedCase } = render(<>{renderHighlightedPageText(fullText, undefined)}</>);
    expect(undefinedCase.textContent).toBe(fullText);
    expect(undefinedCase.querySelector('mark')).toBeNull();

    const { container: blankCase } = render(<>{renderHighlightedPageText(fullText, '   ')}</>);
    expect(blankCase.textContent).toBe(fullText);
    expect(blankCase.querySelector('mark')).toBeNull();

    // 11 characters -> below threshold
    const { container: shortCase } = render(<>{renderHighlightedPageText(fullText, 'modularity!')}</>);
    expect(shortCase.textContent).toBe(fullText);
    expect(shortCase.querySelector('mark')).toBeNull();

    // 11 characters + trailing '...' -> still 11 chars after stripping '...'
    const { container: shortEllipsisCase } = render(
      <>{renderHighlightedPageText(fullText, 'modularity ...')}</>
    );
    expect(shortEllipsisCase.textContent).toBe(fullText);
    expect(shortEllipsisCase.querySelector('mark')).toBeNull();
  });

  it('highlights an exact substring match of at least 12 characters and preserves surrounding text', () => {
    const fullText = 'Intro paragraph. Vector embeddings enable semantic search. Closing sentence.';
    const snippet = 'Vector embeddings enable semantic search';

    const { container } = render(<>{renderHighlightedPageText(fullText, snippet)}</>);
    const mark = container.querySelector('mark');

    expect(mark).not.toBeNull();
    expect(mark).toHaveTextContent(snippet);
    expect(container.textContent).toBe(fullText);
  });

  it('highlights a 12-character boundary snippet on exact match', () => {
    const fullText = 'Prefix exact12chars suffix.';
    const { container } = render(<>{renderHighlightedPageText(fullText, 'exact12chars')}</>);
    const mark = container.querySelector('mark');

    expect(mark).not.toBeNull();
    expect(mark).toHaveTextContent('exact12chars');
  });

  it('strips trailing "..." (with surrounding whitespace) before matching', () => {
    const fullText = 'Chapter 3 explains Grounded RAG Architecture in detail.';
    const snippet = '  Grounded RAG Architecture ...  ';

    const { container } = render(<>{renderHighlightedPageText(fullText, snippet)}</>);
    const mark = container.querySelector('mark');

    expect(mark).not.toBeNull();
    expect(mark).toHaveTextContent('Grounded RAG Architecture');
    expect(container.textContent).toBe(fullText);
  });

  it('falls back to whitespace-tolerant, case-insensitive prefix matching across newlines and multiple spaces', () => {
    const fullText =
      'Header line.\nCourseScopedRetriever\n   isolates   vectors\tper\ncourse cleanly. End.';
    const snippet = 'coursescopedretriever isolates vectors per course';

    const { container } = render(<>{renderHighlightedPageText(fullText, snippet)}</>);
    const mark = container.querySelector('mark');

    expect(mark).not.toBeNull();
    expect(mark?.textContent).toBe('CourseScopedRetriever\n   isolates   vectors\tper\ncourse');
    expect(container.textContent).toBe(fullText);
  });

  it('matches using only the first 120 characters when a long snippet diverges later', () => {
    // Prefix is >= 120 chars so slice(0, 120) cuts cleanly inside the matching prefix
    const prefix =
      'Retrieval augmented generation combines dense vector search with strict page citation mapping to prevent hallucinations in responses';
    expect(prefix.length).toBeGreaterThan(120);
    const fullText = `Before. ${prefix.slice(0, 120).replace('dense vector', 'dense\n  vector')} and different ending.`;
    const longSnippet = `${prefix} followed by diverging suffix text`;

    const { container } = render(<>{renderHighlightedPageText(fullText, longSnippet)}</>);
    const mark = container.querySelector('mark');

    expect(mark).not.toBeNull();
    expect(mark?.textContent).toContain('dense\n  vector search with strict page citation mapping');
  });

  it('does not trigger regex fallback when fewer than 3 tokens exist and exact match fails', () => {
    const fullText = 'Alpha   SupercalifragilisticBeta';
    const snippet = 'Alpha SupercalifragilisticBeta';

    const { container } = render(<>{renderHighlightedPageText(fullText, snippet)}</>);
    expect(container.querySelector('mark')).toBeNull();
    expect(container.textContent).toBe(fullText);
  });

  it('escapes regex special characters safely in whitespace-tolerant fallback', () => {
    const fullText =
      'Result: C++ [1] (FR/NFR) $100.00 ^score*+?{}|\\   verified\nby tests.';
    const snippet = 'C++ [1] (FR/NFR) $100.00 ^score*+?{}|\\ verified by tests';

    const { container } = render(<>{renderHighlightedPageText(fullText, snippet)}</>);
    const mark = container.querySelector('mark');

    expect(mark).not.toBeNull();
    expect(mark?.textContent).toBe('C++ [1] (FR/NFR) $100.00 ^score*+?{}|\\   verified\nby tests');
  });

  it('returns plain fullText when snippet is not found anywhere', () => {
    const fullText = 'Standard database indexing uses B-trees for fast range queries.';
    const snippet = 'Completely unrelated topic absent from this page';

    const { container } = render(<>{renderHighlightedPageText(fullText, snippet)}</>);
    expect(container.querySelector('mark')).toBeNull();
    expect(container.textContent).toBe(fullText);
  });
});
