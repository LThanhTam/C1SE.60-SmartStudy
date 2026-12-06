import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Header } from './Header';
import { ThemeProvider } from '../context/ThemeContext';
import type { Course } from './Sidebar';

const COURSE: Course = {
  id: 1,
  code: 'CMU-SE 450',
  title: 'Capstone Project 1 - Kỹ thuật phần mềm',
  count: 3,
  collection: 'course_1',
};

describe('Header and ThemeToggle', () => {
  beforeEach(() => {
    localStorage.clear();
    document.documentElement.classList.remove('dark');
    document.documentElement.style.colorScheme = '';
  });

  afterEach(() => {
    localStorage.clear();
    document.documentElement.classList.remove('dark');
    document.documentElement.style.colorScheme = '';
  });

  it('renders clean SYSTEM header for ADMIN on admin_users instead of course info', () => {
    render(
      <ThemeProvider>
        <Header selectedCourse={COURSE} role="ADMIN" activeModule="admin_users" />
      </ThemeProvider>
    );

    expect(screen.getByText('SYSTEM')).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: 'Quản trị Người dùng & Phân quyền RBAC' })
    ).toBeInTheDocument();
    expect(screen.getByText('Quản trị viên')).toBeInTheDocument();
    expect(screen.queryByText(COURSE.code)).not.toBeInTheDocument();
    expect(screen.queryByText(COURSE.title)).not.toBeInTheDocument();
  });

  it('renders clean SYSTEM header for ADMIN on rag_config', () => {
    render(
      <ThemeProvider>
        <Header selectedCourse={COURSE} role="ADMIN" activeModule="rag_config" />
      </ThemeProvider>
    );

    expect(screen.getByText('SYSTEM')).toBeInTheDocument();
    expect(
      screen.getByRole('heading', { name: 'Cấu hình Siêu tham số RAG Engine' })
    ).toBeInTheDocument();
  });

  it('renders course code and title for ADMIN when viewing course-scoped modules', () => {
    render(
      <ThemeProvider>
        <Header selectedCourse={COURSE} role="ADMIN" activeModule="ingestion" />
      </ThemeProvider>
    );

    expect(screen.getByText(COURSE.code)).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: COURSE.title })).toBeInTheDocument();
    expect(screen.queryByText('SYSTEM')).not.toBeInTheDocument();
  });

  it('renders appropriate role badges for STUDENT and LECTURER', () => {
    const { rerender } = render(
      <ThemeProvider>
        <Header selectedCourse={COURSE} role="STUDENT" activeModule="chat" />
      </ThemeProvider>
    );
    expect(screen.getByText('Sinh viên')).toBeInTheDocument();

    rerender(
      <ThemeProvider>
        <Header selectedCourse={COURSE} role="LECTURER" activeModule="ingestion" />
      </ThemeProvider>
    );
    expect(screen.getByText('Giảng viên')).toBeInTheDocument();
  });

  it('includes a functional ThemeToggle that switches light/dark mode and persists preference', async () => {
    const user = userEvent.setup();
    render(
      <ThemeProvider>
        <Header selectedCourse={COURSE} role="STUDENT" activeModule="chat" />
      </ThemeProvider>
    );

    const toggleBtn = screen.getByRole('button', { name: 'Chuyển đổi giao diện Sáng / Tối' });
    expect(toggleBtn).toHaveAttribute('title', 'Chuyển sang Giao diện Sáng (Light Mode)');
    expect(document.documentElement.classList.contains('dark')).toBe(true);

    await user.click(toggleBtn);
    expect(document.documentElement.classList.contains('dark')).toBe(false);
    expect(localStorage.getItem('smartstudy-theme')).toBe('light');
    expect(toggleBtn).toHaveAttribute('title', 'Chuyển sang Giao diện Tối (Dark Mode)');

    await user.click(toggleBtn);
    expect(document.documentElement.classList.contains('dark')).toBe(true);
    expect(localStorage.getItem('smartstudy-theme')).toBe('dark');
    expect(toggleBtn).toHaveAttribute('title', 'Chuyển sang Giao diện Sáng (Light Mode)');
  });
});
