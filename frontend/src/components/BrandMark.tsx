import React from 'react';

interface BrandMarkProps {
  size?: number;
}

/**
 * Geometric ring mark dealt by tasteskill 2.5.1 (mark: ring).
 * Crisp concentric academic ring in high-contrast monochrome/accent.
 */
export const BrandMark: React.FC<BrandMarkProps> = ({ size = 28 }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 32 32"
    fill="none"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
    style={{ flexShrink: 0 }}
  >
    <rect width="32" height="32" rx="8" fill="currentColor" />
    <circle cx="16" cy="16" r="8.5" stroke="var(--bg-main)" strokeWidth="2.4" />
    <circle cx="16" cy="16" r="3" fill="var(--primary)" />
  </svg>
);
