import React from 'react';

export function renderHighlightedPageText(fullText: string, snippet?: string): React.ReactNode {
  if (!fullText) return null;
  const rawNeedle = (snippet || '').trim().replace(/\.\.\.$/, '').trim();
  if (rawNeedle.length < 12) {
    return fullText;
  }

  // Try exact substring match first
  const exactIdx = fullText.indexOf(rawNeedle);
  if (exactIdx !== -1) {
    return (
      <>
        {fullText.slice(0, exactIdx)}
        <mark
          style={{
            backgroundColor: 'var(--primary-subtle)',
            color: 'var(--text-main)',
            borderBottom: '2px solid var(--primary)',
            borderRadius: '3px',
            padding: '1px 2px',
          }}
        >
          {fullText.slice(exactIdx, exactIdx + rawNeedle.length)}
        </mark>
        {fullText.slice(exactIdx + rawNeedle.length)}
      </>
    );
  }

  // Whitespace-tolerant prefix match (first ~120 chars of snippet)
  const prefixTokens = rawNeedle.slice(0, 120).split(/\s+/).filter(Boolean);
  if (prefixTokens.length >= 3) {
    try {
      const escaped = prefixTokens.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
      const regex = new RegExp(escaped.join('\\s+'), 'i');
      const match = regex.exec(fullText);
      if (match) {
        return (
          <>
            {fullText.slice(0, match.index)}
            <mark
              style={{
                backgroundColor: 'var(--primary-subtle)',
                color: 'var(--text-main)',
                borderBottom: '2px solid var(--primary)',
                borderRadius: '3px',
                padding: '1px 2px',
              }}
            >
              {match[0]}
            </mark>
            {fullText.slice(match.index + match[0].length)}
          </>
        );
      }
    } catch {
      // Fall back to plain text if regex construction fails
    }
  }

  return fullText;
}
