import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { NotebookWorkspace } from './NotebookWorkspace';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { ThemeProvider } from '../context/ThemeContext';
import { chatApi, documentApi } from '../services/api';

describe('Mobile & tablet responsive drawers, header, and sidebar', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  afterEach(() => {
    vi.restoreAllMocks();
    localStorage.clear();
  });

  it('keeps SourcesPanel closed initially on mobile, toggles drawer via ChatView button/backdrop/close, and closes SourcesPanel when opening inspector', async () => {
    const user = userEvent.setup();

    vi.spyOn(documentApi, 'getDocuments').mockResolvedValueOnce([
      {
        id: 10,
        file_name: 'Lecture_01.pdf',
        total_pages: 12,
        total_chunks: 20,
        file_size: 1024 * 1024,
        status: 'INDEXED',
        lifecycle_status: 'indexed',
        created_at: '2026-12-01T00:00:00Z',
      },
    ]);
    vi.spyOn(chatApi, 'getMessages').mockResolvedValue([]);

    const { container } = render(
      <NotebookWorkspace
        courseCode="CMU-SE 450"
        courseTitle="Capstone Project 1"
        isLecturerOrAdmin={true}
        courseId={1}
      />
    );

    const sourcesToggleBtn = await screen.findByRole('button', {
      name: 'Mở bảng tài liệu nguồn (1/1)',
    });
    expect(sourcesToggleBtn).toBeInTheDocument();

    const sourcesAside = container.querySelector('aside.sources-panel') as HTMLElement;
    const sourcesBackdrop = container.querySelector('.sources-mobile-backdrop') as HTMLElement;
    expect(sourcesAside).not.toHaveClass('mobile-open');
    expect(sourcesBackdrop).not.toHaveClass('open');

    // Open mobile Sources drawer from ChatView toolbar
    await user.click(sourcesToggleBtn);
    expect(sourcesAside).toHaveClass('mobile-open');
    expect(sourcesBackdrop).toHaveClass('open');

    // Close by clicking backdrop
    await user.click(sourcesBackdrop);
    expect(sourcesAside).not.toHaveClass('mobile-open');
    expect(sourcesBackdrop).not.toHaveClass('open');

    // Open again and close via header close button
    await user.click(sourcesToggleBtn);
    expect(sourcesAside).toHaveClass('mobile-open');
    await user.click(screen.getByRole('button', { name: 'Đóng bảng nguồn' }));
    expect(sourcesAside).not.toHaveClass('mobile-open');

    // Open again and click document details -> closes Sources drawer and opens ContextualInspector + backdrop
    await user.click(sourcesToggleBtn);
    expect(sourcesAside).toHaveClass('mobile-open');
    await user.click(screen.getByTitle('Xem chi tiết tài liệu'));

    await waitFor(() => {
      expect(sourcesAside).not.toHaveClass('mobile-open');
      expect(container.querySelector('aside.contextual-inspector-pane')).toBeInTheDocument();
      expect(container.querySelector('.inspector-mobile-backdrop')).toBeInTheDocument();
    });
  });

  it('expands full Sidebar navigation when mobileOpen=true even if collapsed=true and closes on header close or session select', async () => {
    const user = userEvent.setup();
    const onCloseMobile = vi.fn();
    const onSelectSession = vi.fn();

    render(
      <Sidebar
        collapsed={true}
        onToggleCollapse={vi.fn()}
        mobileOpen={true}
        onCloseMobile={onCloseMobile}
        activeModule="chat"
        onSelectModule={vi.fn()}
        user={{ name: 'Quản trị viên Hệ thống', email: 'admin@duytan.edu.vn', role: 'ADMIN' }}
        onLogout={vi.fn()}
        courses={[
          { id: 1, code: 'CMU-SE 450', title: 'Capstone Project 1', count: 3, collection: 'course_1' },
        ]}
        selectedCourse={{
          id: 1,
          code: 'CMU-SE 450',
          title: 'Capstone Project 1',
          count: 3,
          collection: 'course_1',
        }}
        onSelectCourse={vi.fn()}
        onOpenEnrollModal={vi.fn()}
        onOpenCreateCourseModal={vi.fn()}
        chatSessions={[
          { id: 's1', title: 'Hỏi đáp Scrum Sprint 1' },
          { id: 's2', title: 'Guardrail RAG' },
        ]}
        activeSessionId="s1"
        onSelectSession={onSelectSession}
        onNewSession={vi.fn()}
        onDeleteSession={vi.fn()}
      />
    );

    const aside = document.querySelector('aside.app-sidebar') as HTMLElement;
    expect(aside).toHaveClass('mobile-open');
    expect(aside).not.toHaveClass('collapsed');
    expect(screen.getByText('Chức năng theo vai trò')).toBeInTheDocument();
    expect(screen.getByText('Hỏi đáp Scrum Sprint 1')).toBeInTheDocument();

    await user.click(screen.getByText('Guardrail RAG'));
    expect(onSelectSession).toHaveBeenCalledWith('s2');
    expect(onCloseMobile).toHaveBeenCalledTimes(1);

    await user.click(screen.getByRole('button', { name: 'Đóng thanh điều hướng' }));
    expect(onCloseMobile).toHaveBeenCalledTimes(2);
  });

  it('renders Header with responsive semantic layout classes without dropping accessible labels', () => {
    const { container } = render(
      <ThemeProvider>
        <Header
          selectedCourse={{
            id: 1,
            code: 'CMU-SE 450',
            title: 'Capstone Project 1 - Kỹ thuật phần mềm',
            count: 3,
            collection: 'course_1',
          }}
          role="ADMIN"
          activeModule="chat"
          userName="Quản trị viên Hệ thống"
          onOpenProfile={vi.fn()}
          onToggleMobileSidebar={vi.fn()}
        />
      </ThemeProvider>
    );

    expect(container.querySelector('.header-left')).toBeInTheDocument();
    expect(container.querySelector('.header-course-group')).toBeInTheDocument();
    expect(container.querySelector('.header-course-code')).toHaveTextContent('CMU-SE 450');
    expect(container.querySelector('.header-course-title')).toHaveTextContent(
      'Capstone Project 1 - Kỹ thuật phần mềm'
    );
    expect(container.querySelector('.header-right')).toBeInTheDocument();
    expect(container.querySelector('.header-user-name')).toHaveTextContent('Quản trị viên Hệ thống');
    expect(container.querySelector('.header-role-badge')).toHaveTextContent('Quản trị viên');
    expect(screen.getByRole('button', { name: 'Mở thanh điều hướng' })).toBeInTheDocument();
  });
});
