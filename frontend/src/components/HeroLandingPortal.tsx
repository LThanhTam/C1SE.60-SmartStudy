import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { X } from 'lucide-react';

interface HeroLandingPortalProps {
  onSwitchToRegister?: () => void;
}

export const HeroLandingPortal: React.FC<HeroLandingPortalProps> = ({ onSwitchToRegister }) => {
  const { login } = useAuth();
  
  // Form State
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  
  // Mobile Menu State
  const [menuOpen, setMenuOpen] = useState(false);
  const hamburgerRef = useRef<HTMLButtonElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const [mouseOffset, setMouseOffset] = useState({ x: 0, y: 0 });

  // Ensure 3D Video Autoplay
  useEffect(() => {
    const video = videoRef.current;
    if (video) {
      video.defaultMuted = true;
      video.muted = true;
      const playPromise = video.play();
      if (playPromise !== undefined) {
        playPromise.catch(() => {
          // Fallback on first user interaction if browser policy blocked silent autoplay
          const resumeOnInteraction = () => {
            video.play().catch(() => {});
            window.removeEventListener('click', resumeOnInteraction);
            window.removeEventListener('touchstart', resumeOnInteraction);
            window.removeEventListener('mousemove', resumeOnInteraction);
          };
          window.addEventListener('click', resumeOnInteraction, { once: true });
          window.addEventListener('touchstart', resumeOnInteraction, { once: true });
          window.addEventListener('mousemove', resumeOnInteraction, { once: true });
        });
      }
    }
  }, []);

  // Subtle 3D parallax response to mouse cursor
  const handleMouseMove = (e: React.MouseEvent) => {
    if (window.innerWidth <= 720) return;
    const xRatio = (e.clientX / window.innerWidth - 0.5) * 16;
    const yRatio = (e.clientY / window.innerHeight - 0.5) * 16;
    setMouseOffset({ x: -xRatio, y: -yRatio });
  };
  
  // Modals
  const [activeModal, setActiveModal] = useState<
    'integrity' | 'ai-disclosure' | 'courses' | 'rag-pipeline' | 'citations' | 'quizzes' | 'enrollment' | null
  >(null);
  const [enrollmentCode, setEnrollmentCode] = useState('');

  // Apply body classes
  useEffect(() => {
    document.body.classList.add('portal-active');
    return () => {
      document.body.classList.remove('portal-active');
      document.body.classList.remove('menu-open');
    };
  }, []);

  // Sync menu-open class with body
  useEffect(() => {
    if (menuOpen) {
      document.body.classList.add('menu-open');
    } else {
      document.body.classList.remove('menu-open');
    }
  }, [menuOpen]);

  // Close mobile menu on resize >= 901px
  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth >= 901 && menuOpen) {
        setMenuOpen(false);
        hamburgerRef.current?.focus();
      }
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [menuOpen]);

  // Handle ESC key for menu & modals
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        if (activeModal) {
          setActiveModal(null);
        } else if (menuOpen) {
          setMenuOpen(false);
          hamburgerRef.current?.focus();
        }
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [menuOpen, activeModal]);

  // Authentication Submission
  const handleAuthSubmit = async (targetEmail?: string, targetPass?: string) => {
    setErrorMessage('');
    const finalEmail = (targetEmail !== undefined ? targetEmail : email).trim();
    
    // Default to student if field is empty
    const effectiveEmail = finalEmail || 'student1@duytan.edu.vn';
    
    let effectivePassword = (targetPass !== undefined ? targetPass : password).trim();
    if (!effectivePassword) {
      if (effectiveEmail.toLowerCase().includes('admin')) {
        effectivePassword = 'Admin@123456';
      } else {
        effectivePassword = 'Password@123';
      }
    }

    setIsLoading(true);
    try {
      await login({ email: effectiveEmail, password: effectivePassword });
    } catch (err: any) {
      console.error('Authentication failed:', err);
      setErrorMessage(
        err.response?.data?.detail ||
        'Authentication rejected. Verify institutional email or select demo identity.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    handleAuthSubmit();
  };

  const handleRoleQuickSelect = (role: 'student' | 'lecturer' | 'admin') => {
    if (role === 'student') {
      setEmail('student1@duytan.edu.vn');
      setPassword('Password@123');
    } else if (role === 'lecturer') {
      setEmail('lecturer1@duytan.edu.vn');
      setPassword('Password@123');
    } else if (role === 'admin') {
      setEmail('admin@smartstudy.edu.vn');
      setPassword('Admin@123456');
    }
  };

  const handleEnrollmentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!enrollmentCode.trim()) return;
    // Authenticate demo student and enter workspace
    await handleAuthSubmit('student1@duytan.edu.vn', 'Password@123');
    setActiveModal(null);
  };

  return (
    <section className="hero" onMouseMove={handleMouseMove}>
      {/* ═══════════════════════════════════════
          BACKGROUND MEDIA & SCRIM
          ═══════════════════════════════════════ */}
      <div className="hero__media">
        <video
          ref={videoRef}
          className="hero__video"
          poster="/assets/hero-poster.png"
          autoPlay
          muted
          loop
          playsInline
          preload="auto"
          style={{
            transform: `scale(1.04) translate3d(${mouseOffset.x}px, ${mouseOffset.y}px, 0)`,
            transition: 'transform 0.35s cubic-bezier(0.16, 1, 0.3, 1)'
          }}
        >
          <source src="/assets/hero-bg.mp4" type="video/mp4" />
          <source src="https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260806_133255_956f653f-5d80-4b06-abd5-0f46c98b60fa.mp4" type="video/mp4" />
        </video>
        <div className="hero__scrim" />
      </div>

      {/* ═══════════════════════════════════════
          ROW 1: NAVBAR
          ═══════════════════════════════════════ */}
      <header className="hero__nav">
        <a href="#portal" className="hero__logo" aria-label="SmartStudy Homepage">
          SMARTSTUDY
        </a>

        <div className="hero__nav-cluster">
          {/* Desktop Nav Links (>=901px) */}
          <nav aria-label="Main Navigation">
            <ul className="hero__nav-links">
              <li>
                <button
                  type="button"
                  className="hero__nav-link"
                  onClick={() => setActiveModal('courses')}
                >
                  Courses
                </button>
              </li>
              <li>
                <button
                  type="button"
                  className="hero__nav-link"
                  onClick={() => setActiveModal('rag-pipeline')}
                >
                  RAG Pipeline
                </button>
              </li>
              <li>
                <button
                  type="button"
                  className="hero__nav-link"
                  onClick={() => setActiveModal('citations')}
                >
                  Citations
                </button>
              </li>
              <li>
                <button
                  type="button"
                  className="hero__nav-link"
                  onClick={() => setActiveModal('quizzes')}
                >
                  Quizzes
                </button>
              </li>
            </ul>
          </nav>

          {/* Desktop Workspace CTA */}
          <button
            type="button"
            className="hero__nav-cta"
            onClick={() => handleAuthSubmit('student1@duytan.edu.vn', 'Password@123')}
          >
            Workspace
          </button>

          {/* Mobile Hamburger (<=900px) */}
          <button
            ref={hamburgerRef}
            type="button"
            className={`hero__hamburger ${menuOpen ? 'is-active' : ''}`}
            onClick={() => setMenuOpen(!menuOpen)}
            aria-expanded={menuOpen}
            aria-controls="mobileMenu"
            aria-label={menuOpen ? 'Close menu' : 'Open menu'}
          >
            <span className="hero__hamburger-bar hero__hamburger-bar--1" />
            <span className="hero__hamburger-bar hero__hamburger-bar--2" />
            <span className="hero__hamburger-bar hero__hamburger-bar--3" />
          </button>
        </div>
      </header>

      {/* ═══════════════════════════════════════
          MOBILE MENU OVERLAY
          ═══════════════════════════════════════ */}
      <div
        id="mobileMenu"
        className={`hero__mobile-menu ${menuOpen ? 'is-open' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-label="Site menu"
        aria-hidden={!menuOpen}
        inert={!menuOpen ? true : undefined}
        onClick={(e) => {
          if (e.target === e.currentTarget) setMenuOpen(false);
        }}
      >
        <div className="hero__mobile-item" style={{ '--i': 0 } as React.CSSProperties}>
          <button
            type="button"
            className="hero__mobile-link"
            onClick={() => {
              setMenuOpen(false);
              setActiveModal('courses');
            }}
          >
            Courses
          </button>
        </div>
        <div className="hero__mobile-item" style={{ '--i': 1 } as React.CSSProperties}>
          <button
            type="button"
            className="hero__mobile-link"
            onClick={() => {
              setMenuOpen(false);
              setActiveModal('rag-pipeline');
            }}
          >
            RAG Pipeline
          </button>
        </div>
        <div className="hero__mobile-item" style={{ '--i': 2 } as React.CSSProperties}>
          <button
            type="button"
            className="hero__mobile-link"
            onClick={() => {
              setMenuOpen(false);
              setActiveModal('citations');
            }}
          >
            Citations
          </button>
        </div>
        <div className="hero__mobile-item" style={{ '--i': 3 } as React.CSSProperties}>
          <button
            type="button"
            className="hero__mobile-link"
            onClick={() => {
              setMenuOpen(false);
              setActiveModal('quizzes');
            }}
          >
            Quizzes
          </button>
        </div>
        <div className="hero__mobile-item" style={{ '--i': 4 } as React.CSSProperties}>
          <button
            type="button"
            className="hero__mobile-cta"
            onClick={() => {
              setMenuOpen(false);
              handleAuthSubmit('student1@duytan.edu.vn', 'Password@123');
            }}
          >
            Workspace
          </button>
        </div>
      </div>

      {/* ═══════════════════════════════════════
          ROW 2: HERO BODY & PORTAL PANEL
          ═══════════════════════════════════════ */}
      <main className="hero__body">
        <div className="portal__panel">
          {/* 1) Chip */}
          <div className="portal__chip">
            [ CMU-SE 450 • RAG PORTAL ]
          </div>

          {/* 2) H1 */}
          <h1 className="portal__h1">
            SMARTSTUDY
          </h1>

          {/* 3) Tagline */}
          <p className="portal__tagline">
            GROUNDED RAG ASSISTANT FOR COURSE MATERIALS.
          </p>

          {/* 4) Form */}
          <form className="portal__form" noValidate onSubmit={handleFormSubmit}>
            {/* Academic Email input */}
            <div>
              <label htmlFor="academic-email" className="visually-hidden">
                University Email
              </label>
              <input
                id="academic-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Student or Lecturer Email (@dtu.edu.vn)"
                className="portal__input"
                disabled={isLoading}
              />
            </div>

            {/* Optional Password field (styled identically) */}
            <div>
              <label htmlFor="portal-password" className="visually-hidden">
                Password
              </label>
              <input
                id="portal-password"
                type="password"
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password (leave blank for quick demo entry)"
                className="portal__input"
                disabled={isLoading}
              />
            </div>

            {/* Quick Role Selector */}
            <div className="portal__quick-roles" aria-label="Demo role selector">
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '10px', color: 'var(--text-dimmer)' }}>
                PREFILL:
              </span>
              <button
                type="button"
                className={`portal__role-btn ${email.includes('student') ? 'active' : ''}`}
                onClick={() => handleRoleQuickSelect('student')}
              >
                STUDENT
              </button>
              <button
                type="button"
                className={`portal__role-btn ${email.includes('lecturer') ? 'active' : ''}`}
                onClick={() => handleRoleQuickSelect('lecturer')}
              >
                LECTURER
              </button>
              <button
                type="button"
                className={`portal__role-btn ${email.includes('admin') ? 'active' : ''}`}
                onClick={() => handleRoleQuickSelect('admin')}
              >
                ADMIN
              </button>
            </div>

            {/* Error Feedback */}
            {errorMessage && (
              <div className="portal__error" role="alert">
                [AUTH_ERROR]: {errorMessage}
              </div>
            )}

            {/* b) Button: Proceed with university email */}
            <button
              type="button"
              className="btn--ghost"
              disabled={isLoading}
              onClick={() => handleAuthSubmit()}
            >
              {isLoading ? 'VERIFYING CREDENTIALS...' : 'PROCEED WITH UNIVERSITY EMAIL'}
            </button>

            {/* c) Button: Enter Workspace */}
            <button
              type="submit"
              className="btn--solid"
              disabled={isLoading}
            >
              {isLoading ? 'INITIALIZING RAG...' : 'ENTER WORKSPACE'}
            </button>
          </form>

          {/* 5) Enrollment link */}
          <button
            type="button"
            className="portal__enrollment-link"
            onClick={() => setActiveModal('enrollment')}
          >
            I'VE GOT A COURSE ENROLLMENT CODE
          </button>

          {onSwitchToRegister && (
            <button
              type="button"
              className="portal__enrollment-link"
              style={{ marginTop: '10px', fontSize: '10.5px', color: 'var(--text-dimmer)' }}
              onClick={onSwitchToRegister}
            >
              CREATE NEW INSTITUTIONAL ACCOUNT
            </button>
          )}
        </div>
      </main>

      {/* ═══════════════════════════════════════
          ROW 3: ACADEMIC LEGAL FOOTER
          ═══════════════════════════════════════ */}
      <footer className="hero__footer">
        <p className="hero__footer-text">
          Accessing SmartStudy AI (SS-APLA) signals that you accept our{' '}
          <button
            type="button"
            className="hero__footer-link"
            onClick={() => setActiveModal('integrity')}
          >
            Academic Integrity Policy
          </button>{' '}
          and{' '}
          <button
            type="button"
            className="hero__footer-link"
            onClick={() => setActiveModal('ai-disclosure')}
          >
            AI Usage Disclosure
          </button>
          .
        </p>
      </footer>

      {/* ═══════════════════════════════════════
          PORTAL OVERLAY MODALS
          ═══════════════════════════════════════ */}
      {activeModal && (
        <div
          className="portal-modal-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) setActiveModal(null);
          }}
        >
          <div className="portal-modal-window" role="dialog" aria-modal="true">
            <div className="portal-modal-header">
              <h2 className="portal-modal-title">
                {activeModal === 'integrity' && '[ POLICY: ACADEMIC INTEGRITY ]'}
                {activeModal === 'ai-disclosure' && '[ DISCLOSURE: AI & RAG USAGE ]'}
                {activeModal === 'courses' && '[ CURRICULUM: CMU-SE 450 ]'}
                {activeModal === 'rag-pipeline' && '[ ARCHITECTURE: VERIFIABLE RAG ]'}
                {activeModal === 'citations' && '[ VERIFICATION: CITATION ENGINE ]'}
                {activeModal === 'quizzes' && '[ ASSESSMENT: AI PRACTICE QUIZZES ]'}
                {activeModal === 'enrollment' && '[ ACCESS: COURSE ENROLLMENT CODE ]'}
              </h2>
              <button
                type="button"
                className="portal-modal-close"
                onClick={() => setActiveModal(null)}
                aria-label="Close modal"
              >
                <X size={18} />
              </button>
            </div>

            <div className="portal-modal-content">
              {activeModal === 'integrity' && (
                <div>
                  <p>
                    <strong>Carnegie Mellon University Software Engineering (CMU-SE) Code of Conduct</strong>:
                  </p>
                  <p>
                    SmartStudy AI is engineered as an authoritative pedagogical study aid grounded strictly in
                    approved syllabus lecture slides and course textbooks.
                  </p>
                  <h3>Student Obligation:</h3>
                  <p>
                    Students are strictly prohibited from submitting AI-synthesized responses directly as exam or
                    homework deliverables without proper attribution and verification against primary source materials.
                  </p>
                  <h3>Anti-Hallucination Enforcement:</h3>
                  <p>
                    System responses carry deterministic citations. Fabricated claims outside course slides are
                    actively pruned and rejected by our verification pipeline.
                  </p>
                </div>
              )}

              {activeModal === 'ai-disclosure' && (
                <div>
                  <p>
                    <strong>Technical Ownership & AI Disclosure Statement (SS-APLA)</strong>:
                  </p>
                  <p>
                    Capstone Team C1SE.60 developed an in-house RAG processing pipeline maintaining 80% direct code
                    ownership, comprising:
                  </p>
                  <p>
                    • Page-accurate PyMuPDF ingestion and localized recursive chunking (400 chars, 50 chars overlap).<br />
                    • Cosine similarity search isolated by Course ID inside ChromaDB partitions.<br />
                    • Strict grounding prompts refusing out-of-scope inquiries with verifiable error boundaries.<br />
                    • Server-Sent Events (SSE) streaming with sub-2.5ms vector retrieval latency.
                  </p>
                </div>
              )}

              {activeModal === 'courses' && (
                <div>
                  <h3>CMU-SE 450: Capstone Project 1 - Software Engineering</h3>
                  <p>
                    Instructor: Eng. Hong Soon Goo (Ph.D).<br />
                    Team: C1SE.60 (Lê Thanh Tâm, Lê Văn Nghĩa, Lê Thị Diễm Trinh, Lê Thị Thanh Nguyệt, Kiều Minh Thư).
                  </p>
                  <p>
                    Curriculum focus: Agile Scrum methodology, Software Requirements Engineering (SRS), System
                    Architecture, RAG Engineering, and Production Full-Stack Development.
                  </p>
                  <button
                    type="button"
                    className="btn--solid"
                    style={{ marginTop: '16px' }}
                    onClick={() => {
                      setActiveModal(null);
                      handleAuthSubmit('student1@duytan.edu.vn', 'Password@123');
                    }}
                  >
                    ENTER CMU-SE 450 WORKSPACE
                  </button>
                </div>
              )}

              {activeModal === 'rag-pipeline' && (
                <div>
                  <h3>Verifiable RAG Subsystem Specifications</h3>
                  <p>
                    • <strong>Vector DB</strong>: ChromaDB with course-partitioned collections.<br />
                    • <strong>Threshold Filter</strong>: Cosine Similarity &ge; 0.55; Top-K = 4 chunks.<br />
                    • <strong>Ground-Truth Benchmark</strong>: Recall@4 = 100%, Hallucination Rate = 0.0%,
                    Insufficient Information Handling = 100% across 25 curated test cases.
                  </p>
                </div>
              )}

              {activeModal === 'citations' && (
                <div>
                  <h3>Interactive Page-Tracked Citations</h3>
                  <p>
                    Every synthesized assertion is bound to explicit PDF metadata in the format:
                    <code> [FileName.pdf - Page X]</code>.
                  </p>
                  <p>
                    Clicking any Citation Badge in the AI Chat Assistant opens the dedicated side drawer, displaying
                    the raw extracted paragraph along with its mathematical similarity score.
                  </p>
                </div>
              )}

              {activeModal === 'quizzes' && (
                <div>
                  <h3>AI Practice Quizzes & Formative Assessment</h3>
                  <p>
                    Synthesize customized multiple-choice practice quizzes from course slides on demand.
                    Instant automated grading provides direct slide references for each option.
                  </p>
                </div>
              )}

              {activeModal === 'enrollment' && (
                <div>
                  <p>
                    Enter your 6-character course enrollment code provided by your lecturer (e.g. <code>SS450A</code>):
                  </p>
                  <form onSubmit={handleEnrollmentSubmit} style={{ marginTop: '16px' }}>
                    <input
                      type="text"
                      className="portal__input"
                      value={enrollmentCode}
                      onChange={(e) => setEnrollmentCode(e.target.value.toUpperCase())}
                      placeholder="ENTER CODE: e.g. SS450A"
                      maxLength={10}
                      autoFocus
                    />
                    <div style={{ display: 'flex', gap: '12px', marginTop: '20px' }}>
                      <button
                        type="button"
                        className="btn--ghost"
                        onClick={() => setActiveModal(null)}
                      >
                        CANCEL
                      </button>
                      <button
                        type="submit"
                        className="btn--solid"
                      >
                        ENROLL & ENTER WORKSPACE
                      </button>
                    </div>
                  </form>
                </div>
              )}
            </div>

            <div className="portal-modal-footer">
              <button
                type="button"
                className="btn--ghost"
                style={{ width: 'auto', padding: '10px 20px' }}
                onClick={() => setActiveModal(null)}
              >
                CLOSE
              </button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
};
