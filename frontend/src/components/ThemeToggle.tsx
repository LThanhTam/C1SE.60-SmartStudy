import React from 'react';
import { Sun, Moon } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export const ThemeToggle: React.FC<{ className?: string }> = ({ className = '' }) => {
  const { resolvedTheme, toggleTheme } = useTheme();

  return (
    <button
      type="button"
      onClick={toggleTheme}
      className={`theme-toggle-btn ${className}`}
      title={resolvedTheme === 'dark' ? 'Chuyển sang Giao diện Sáng (Light Mode)' : 'Chuyển sang Giao diện Tối (Dark Mode)'}
      aria-label="Chuyển đổi giao diện Sáng / Tối"
    >
      {resolvedTheme === 'dark' ? (
        <Sun size={17} className="text-amber-400 transition-transform duration-200 hover:rotate-45" />
      ) : (
        <Moon size={17} className="text-slate-600 transition-transform duration-200 hover:-rotate-12" />
      )}
    </button>
  );
};
