import React, { useState, useRef, useEffect } from 'react';
import {
  Send,
  Square,
  Copy,
  Check,
  Shield,
  ShieldAlert,
  BookOpen,
  Paperclip,
  PlusCircle,
  AlertTriangle,
  RotateCcw,
  Layers
} from 'lucide-react';
import type { CitationData } from './CitationDrawer';
import { chatApi } from '../services/api';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1';

interface QuickPromptOption {
  label: string;
  query: string;
}

const COURSE_QUICK_PROMPTS: Record<string, [QuickPromptOption, QuickPromptOption]> = {
  'CMU-SE 450': [
    {
      label: 'Tiêu chuẩn Vấn đề Kỹ thuật Phức tạp (CMU-SE 450)',
      query: 'Các tiêu chuẩn bắt buộc của một Vấn đề Kỹ thuật Phức tạp (Complex Engineering Problem) là gì?',
    },
    {
      label: 'Quy trình Grounded RAG & chống ảo giác bằng ngưỡng Cosine',
      query: 'Quy trình Grounded RAG với ChromaDB và ngưỡng Cosine chống ảo giác hoạt động ra sao?',
    },
  ],
  'CMU-SE 403': [
    {
      label: '3 nhóm Architectural Drivers trong thiết kế kiến trúc (CMU-SE 403)',
      query: 'What are the three categories of Architectural Drivers that shape software architecture?',
    },
    {
      label: 'Architectural Alignment và cách cấu trúc hỗ trợ bối cảnh nghiệp vụ',
      query: 'What is Architectural Alignment and how does structure support business context?',
    },
  ],
  'CMU-SE 433': [
    {
      label: 'Định nghĩa Software, Process và Quality trong SPQM (CMU-SE 433)',
      query: 'How are Software, Process, and Quality defined in Software Process and Quality Management?',
    },
    {
      label: 'Tiêu chuẩn nào trong họ ISO 9000 dùng để cấp chứng nhận?',
      query: 'Which standard in the ISO 9000 family is the only one that can be used for certification?',
    },
  ],
};

function getQuickPromptsForCourse(courseCode: string): [QuickPromptOption, QuickPromptOption] {
  const normalized = (courseCode || '').trim().toUpperCase();
  if (COURSE_QUICK_PROMPTS[normalized]) {
    return COURSE_QUICK_PROMPTS[normalized];
  }
  return [
    {
      label: `Tóm tắt khái niệm cốt lõi trong giáo trình (${courseCode})`,
      query: 'Hãy tóm tắt các khái niệm chính và mục tiêu cốt lõi trong tài liệu môn học này.',
    },
    {
      label: 'Liệt kê các nguyên lý và quy trình quan trọng trong tài liệu',
      query: 'Liệt kê các nguyên lý hoặc quy trình quan trọng nhất được trình bày trong tài liệu bài giảng.',
    },
  ];
}

export interface ChatMessage {
  id: string;
  sender: 'user' | 'assistant';
  text: string;
  isStreaming?: boolean;
  isError?: boolean;
  isOutOfScope?: boolean;
  errorMessage?: string;
  failedQuery?: string;
  citations?: CitationData[];
  timestamp?: string;
}

interface ChatViewProps {
  courseCode: string;
  courseTitle: string;
  onOpenCitation: (c: CitationData) => void;
  onOpenMobileSources?: () => void;
  activeSessionTitle?: string;
  selectedDocIds?: Set<string>;
  totalDocsCount?: number;
  onNewSession?: () => void;
  courseId?: number;
  activeSessionId?: string;
  onSessionCreated?: (sessionId: string) => void;
  pendingAssistantPrompt?: string | null;
  onConsumePendingPrompt?: () => void;
}

export const ChatView: React.FC<ChatViewProps> = ({
  courseCode,
  courseTitle,
  onOpenCitation,
  onOpenMobileSources,
  activeSessionTitle,
  selectedDocIds = new Set(),
  totalDocsCount = 0,
  onNewSession,
  courseId,
  activeSessionId,
  onSessionCreated,
  pendingAssistantPrompt,
  onConsumePendingPrompt
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatingStatus, setGeneratingStatus] = useState<'searching' | 'synthesizing' | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const scrollRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const skipNextFetchSessionIdRef = useRef<string | null>(null);

  const selectedCount = selectedDocIds.size;
  const isZeroSources = selectedCount === 0;

  // Load message history when activeSessionId changes
  useEffect(() => {
    if (!activeSessionId) {
      setMessages([]);
      return;
    }
    // Prevent newly auto-created session from wiping the in-flight user message & stream
    if (skipNextFetchSessionIdRef.current === String(activeSessionId)) {
      skipNextFetchSessionIdRef.current = null;
      return;
    }
    let isMounted = true;
    chatApi.getMessages(activeSessionId).then((history) => {
      if (!isMounted) return;
      if (Array.isArray(history)) {
        setMessages(
          history.map((m: any) => ({
            id: String(m.id),
            sender: m.role as 'user' | 'assistant',
            text: m.content,
            isError: false,
            isOutOfScope: Boolean(m.has_insufficient_info),
            citations: (m.citations || []).map((c: any) => ({
              index: c.index,
              documentId: c.document_id,
              doc: c.document_name,
              page: c.page_number,
              chunkId: `c_${c.document_id}_p${c.page_number}`,
              cosine: c.similarity_score,
              snippet: c.snippet
            })),
            timestamp: new Date(m.created_at).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
          }))
        );
      }
    }).catch(() => {
      if (isMounted) setMessages([]);
    });

    return () => {
      isMounted = false;
    };
  }, [activeSessionId]);

  // Auto scroll smoothly to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, generatingStatus]);

  // Clean abort controller on unmount
  useEffect(() => {
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
    };
  }, []);

  // Auto-trigger or prefill study-advisor follow-up question from Quiz Results
  useEffect(() => {
    if (!pendingAssistantPrompt) return;
    const promptText = pendingAssistantPrompt.trim();
    if (onConsumePendingPrompt) onConsumePendingPrompt();
    if (!promptText) return;
    if (!isZeroSources && !isGenerating) {
      handleSendMessage(promptText);
    } else {
      setInput(promptText);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pendingAssistantPrompt, isZeroSources]);

  const handleCopyMessage = (text: string, id: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleStopGenerating = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsGenerating(false);
    setGeneratingStatus(null);
    setMessages((prev) =>
      prev.map((msg) => (msg.isStreaming ? { ...msg, isStreaming: false } : msg))
    );
  };

  const handleSendMessage = async (overrideQuery?: string) => {
    if (isZeroSources) return;

    const query = (overrideQuery || input).trim();
    if (!query || isGenerating) return;

    setInput('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }

    const userMsgId = `usr_${Date.now()}`;
    const userMsg: ChatMessage = {
      id: userMsgId,
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setIsGenerating(true);
    setGeneratingStatus('searching');

    const assistantMsgId = `asst_${Date.now()}`;
    setMessages((prev) => [
      ...prev,
      {
        id: assistantMsgId,
        sender: 'assistant',
        text: '',
        isStreaming: true,
        isError: false,
        isOutOfScope: false,
        failedQuery: query,
        timestamp: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
      }
    ]);

    try {
      let currentSessionId = activeSessionId;
      if (!currentSessionId || currentSessionId.startsWith('s_') || currentSessionId === 's1') {
        const newSession = await chatApi.createSession(courseId || 1, query.slice(0, 30));
        currentSessionId = String(newSession.id);
        skipNextFetchSessionIdRef.current = currentSessionId;
        if (onSessionCreated) onSessionCreated(currentSessionId);
      }

      abortControllerRef.current = new AbortController();
      let token = localStorage.getItem('smartstudy_access_token');
      const numericDocIds = Array.from(selectedDocIds).map(Number).filter((n) => !isNaN(n));

      const doStreamFetch = (bearer: string | null) =>
        fetch(`${API_BASE_URL}/chat-sessions/${currentSessionId}/query/stream`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(bearer ? { Authorization: `Bearer ${bearer}` } : {})
          },
          body: JSON.stringify({
            query,
            selected_document_ids: numericDocIds
          }),
          signal: abortControllerRef.current?.signal
        });

      let response = await doStreamFetch(token);

      // Handle 401 token refresh for native fetch SSE
      if (response.status === 401) {
        const clearSessionAndLogout = () => {
          localStorage.removeItem('smartstudy_access_token');
          localStorage.removeItem('smartstudy_refresh_token');
          localStorage.removeItem('smartstudy_user');
          window.dispatchEvent(new Event('auth-logout'));
        };
        const refreshToken = localStorage.getItem('smartstudy_refresh_token');
        if (refreshToken) {
          try {
            const refreshRes = await fetch(`${API_BASE_URL}/auth/refresh`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ refresh_token: refreshToken })
            });
            if (refreshRes.ok) {
              const refreshJson = await refreshRes.json();
              token = refreshJson.access_token;
              localStorage.setItem('smartstudy_access_token', refreshJson.access_token);
              localStorage.setItem('smartstudy_refresh_token', refreshJson.refresh_token);
              window.dispatchEvent(new Event('auth-updated'));
              response = await doStreamFetch(token);
              if (response.status === 401) {
                clearSessionAndLogout();
              }
            } else {
              clearSessionAndLogout();
            }
          } catch {
            clearSessionAndLogout();
          }
        } else {
          clearSessionAndLogout();
        }
      }

      if (!response.ok) {
        let errData: any = {};
        try {
          errData = await response.json();
        } catch {
          // ignore
        }
        const errorMsg =
          errData.detail?.message ||
          (typeof errData.detail === 'string' ? errData.detail : `Lỗi máy chủ (${response.status})`);
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantMsgId
              ? {
                  ...m,
                  isStreaming: false,
                  isError: true,
                  isOutOfScope: false,
                  text: `Không thể kết nối hoặc yêu cầu thất bại: ${errorMsg}`,
                  errorMessage: errorMsg,
                  failedQuery: query
                }
              : m
          )
        );
        setIsGenerating(false);
        setGeneratingStatus(null);
        return;
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('Không thể khởi tạo luồng dữ liệu SSE từ máy chủ.');
      }

      setGeneratingStatus('synthesizing');
      const decoder = new TextDecoder('utf-8');
      let buffer = '';
      let accumulatedText = '';

      const processSseFrame = (rawFrame: string) => {
        const frameLines = rawFrame.split(/\r?\n/);
        let eventName = 'message';
        const dataLines: string[] = [];

        for (const rawLine of frameLines) {
          if (rawLine.startsWith('event:')) {
            eventName = rawLine.slice(6).trim();
          } else if (rawLine.startsWith('data:')) {
            dataLines.push(rawLine.slice(5).replace(/^ /, ''));
          }
        }

        const dataStr = dataLines.join('\n').trim();
        if (!dataStr) return;

        if (eventName === 'token') {
          try {
            const parsed = JSON.parse(dataStr);
            if (parsed.token) {
              accumulatedText += parsed.token;
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === assistantMsgId ? { ...m, text: accumulatedText } : m
                )
              );
            }
          } catch {
            // ignore partial token parse
          }
        } else if (eventName === 'done') {
          try {
            const parsed = JSON.parse(dataStr);
            const citations: CitationData[] = (parsed.citations || []).map((c: any) => ({
              index: c.index,
              documentId: c.document_id,
              doc: c.document_name,
              page: c.page_number,
              chunkId: `c_${c.document_id}_p${c.page_number}`,
              cosine: c.similarity_score,
              snippet: c.snippet
            }));
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsgId
                  ? {
                      ...m,
                      text: parsed.content || accumulatedText,
                      isStreaming: false,
                      isError: false,
                      isOutOfScope: Boolean(parsed.has_insufficient_info),
                      citations,
                    }
                  : m
              )
            );
          } catch {
            // ignore
          }
        } else if (eventName === 'error') {
          try {
            const parsed = JSON.parse(dataStr);
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsgId
                  ? {
                      ...m,
                      isStreaming: false,
                      isError: true,
                      isOutOfScope: false,
                      text: `Lỗi xử lý AI: ${parsed.message || parsed.error_code || 'Không thể sinh câu trả lời'}`,
                      errorMessage: parsed.message || parsed.error_code,
                      failedQuery: query
                    }
                  : m
              )
            );
          } catch {
            // ignore
          }
        }
      };

      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          buffer += decoder.decode();
          if (buffer.trim()) {
            processSseFrame(buffer);
          }
          break;
        }
        buffer += decoder.decode(value, { stream: true });

        const frames = buffer.split(/\r?\n\r?\n/);
        buffer = frames.pop() || '';
        for (const frame of frames) {
          if (frame.trim()) {
            processSseFrame(frame);
          }
        }
      }

      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantMsgId ? { ...m, isStreaming: false } : m
        )
      );
    } catch (err: any) {
      if (err.name === 'AbortError') {
        return;
      }
      const rawMsg = err.message || 'Không thể kết nối tới máy chủ.';
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantMsgId
            ? {
                ...m,
                isStreaming: false,
                isError: true,
                isOutOfScope: false,
                text: `Lỗi kết nối API: ${rawMsg}`,
                errorMessage: `Không thể kết nối đến máy chủ Backend FastAPI tại ${API_BASE_URL}. Vui lòng kiểm tra lại dịch vụ backend.`,
                failedQuery: query
              }
            : m
        )
      );
    } finally {
      setIsGenerating(false);
      setGeneratingStatus(null);
      abortControllerRef.current = null;
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleInputResize = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value);
    e.target.style.height = 'auto';
    e.target.style.height = `${Math.min(e.target.scrollHeight, 180)}px`;
  };

  // Helper: Render text with clickable numbered citations [1], [2] WITHOUT duplicate digits
  const renderGroundedContent = (text: string, citations?: CitationData[]) => {
    const normalizedText = text
      .replace(/\[Nguồn\s*(\d+)\]/gi, '[$1]')
      .replace(/\[(\d+)\]\s*\1\./g, '[$1]')
      .replace(/\[(\d+)\]\s*\[\1\]/g, '[$1]')
      .replace(/\[(\d+)\]\s*\[[^\n\r[\]]+?[-–,]\s*Trang\s*\d+\]/g, '[$1]');
    // Regex splits by [1], [2] or [Doc - Trang X] - NO inner capturing group to avoid duplicate rendering
    const citationRegex = /(\[\d+\]|\[[^\n\r[\]]+?[-–,]\s*Trang\s*\d+\])/g;

    return (
      <div style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word', lineHeight: 1.65 }}>
        {normalizedText.split('\n').map((paragraph, pIdx) => {
          if (!paragraph) return <div key={pIdx} style={{ height: '8px' }} />;

          // Process inline citations within this paragraph
          const lineParts = paragraph.split(citationRegex);

          return (
            <p key={pIdx} style={{ marginBottom: '8px' }}>
              {lineParts.map((part, idx) => {
                if (/^\[\d+\]$/.test(part)) {
                  const citationIndex = parseInt(part.slice(1, -1), 10);
                  const matchingCitation =
                    citations?.find((c) => c.index === citationIndex) ||
                    citations?.[citationIndex - 1];

                  if (matchingCitation) {
                    return (
                      <button
                        key={idx}
                        type="button"
                        onClick={() => onOpenCitation(matchingCitation)}
                        className="inline-citation-badge"
                        title={`${matchingCitation.doc} • Trang ${matchingCitation.page} (Bấm để xem slide)`}
                      >
                        [{citationIndex}]
                      </button>
                    );
                  }
                  return (
                    <span key={idx} className="font-mono" style={{ fontSize: '11px', color: 'var(--primary)', fontWeight: 600 }}>
                      [{citationIndex}]
                    </span>
                  );
                }

                // Check for [Doc - Trang X] format
                const pageMatch = part.match(/^\[([^\n\r[\]]+?)\s*[-–,]\s*Trang\s*(\d+)\]$/);
                if (pageMatch) {
                  const docName = pageMatch[1].trim();
                  const pageNo = parseInt(pageMatch[2], 10);
                  const matchingCitation =
                    citations?.find(
                      (c) => c.page === pageNo && c.doc.toLowerCase().includes(docName.toLowerCase())
                    ) ||
                    citations?.find((c) => c.page === pageNo) ||
                    citations?.find((c) => c.doc.toLowerCase().includes(docName.toLowerCase()));

                  if (matchingCitation) {
                    return (
                      <button
                        key={idx}
                        type="button"
                        onClick={() => onOpenCitation({ ...matchingCitation, page: pageNo })}
                        className="citation-badge"
                        style={{ margin: '0 4px', padding: '2px 8px', fontSize: '11px', verticalAlign: 'baseline' }}
                        title="Bấm để mở toàn bộ nội dung trang tài liệu gốc"
                      >
                        <Paperclip size={11} />
                        <span>{docName} • Trang {pageNo}</span>
                      </button>
                    );
                  }
                }

                // Bold markdown support
                if (part.includes('**')) {
                  const boldParts = part.split(/(\*\*.*?\*\*)/g);
                  return (
                    <span key={idx}>
                      {boldParts.map((bp, bIdx) => {
                        if (bp.startsWith('**') && bp.endsWith('**')) {
                          return <strong key={bIdx} style={{ color: 'var(--text-main)' }}>{bp.slice(2, -2)}</strong>;
                        }
                        return bp;
                      })}
                    </span>
                  );
                }

                return <span key={idx}>{part}</span>;
              })}
            </p>
          );
        })}
      </div>
    );
  };

  return (
    <div className="grounded-chat-pane">
      {/* Top Header / Context Info */}
      <div className="chat-toolbar">
        <div className="chat-toolbar-left">
          {onOpenMobileSources && (
            <button
              type="button"
              onClick={onOpenMobileSources}
              className="btn-academic btn-outline mobile-sources-btn"
              style={
                isZeroSources
                  ? {
                      borderColor: 'var(--guardrail-border)',
                      backgroundColor: 'var(--guardrail-bg)',
                      color: 'var(--guardrail-text)',
                    }
                  : undefined
              }
              title="Mở danh sách tài liệu nguồn"
              aria-label={`Mở bảng tài liệu nguồn (${selectedCount}/${totalDocsCount})`}
            >
              <Layers size={14} />
              <span>Nguồn ({selectedCount}/{totalDocsCount})</span>
            </button>
          )}
          <span className="chat-session-title">
            {activeSessionTitle || 'Phiên hỏi đáp bài giảng'}
          </span>
          <span
            className="font-mono chat-context-badge"
            style={{
              backgroundColor: isZeroSources ? 'var(--guardrail-bg)' : 'var(--primary-subtle)',
              color: isZeroSources ? 'var(--guardrail-text)' : 'var(--primary)',
              border: `1px solid ${isZeroSources ? 'var(--guardrail-border)' : 'var(--citation-border)'}`
            }}
          >
            {isZeroSources ? '0 tài liệu (Chat bị khóa)' : `Ngữ cảnh: ${selectedCount}/${totalDocsCount} tài liệu`}
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
          {onNewSession && (
            <button
              type="button"
              onClick={onNewSession}
              className="btn-academic btn-outline chat-new-btn"
              style={{ padding: '4px 10px', fontSize: '12px' }}
              title="Bắt đầu phiên trò chuyện mới"
            >
              <PlusCircle size={13} />
              <span>Đoạn chat mới</span>
            </button>
          )}
        </div>
      </div>

      {/* 0-Sources Warning Banner */}
      {isZeroSources && (
        <div style={{
          padding: '12px 20px',
          backgroundColor: 'var(--guardrail-bg)',
          borderBottom: '1px solid var(--guardrail-border)',
          color: 'var(--guardrail-text)',
          fontSize: '13px',
          display: 'flex',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '10px',
          flexShrink: 0
        }}>
          <AlertTriangle size={18} style={{ flexShrink: 0 }} />
          <span style={{ flex: '1 1 220px' }}>
            <strong>Bạn chưa chọn tài liệu nguồn nào.</strong> Vui lòng tick chọn ít nhất 1 tài liệu ở Bảng Nguồn (cột trái) để SmartStudy AI đưa vào ngữ cảnh trả lời câu hỏi.
          </span>
          {onOpenMobileSources && (
            <button
              type="button"
              onClick={onOpenMobileSources}
              className="btn-academic btn-outline mobile-sources-btn"
              style={{
                borderColor: 'var(--guardrail-border)',
                color: 'var(--guardrail-text)',
                backgroundColor: 'transparent',
              }}
            >
              <Layers size={13} />
              <span>Chọn nguồn</span>
            </button>
          )}
        </div>
      )}

      {/* Messages Scroll Area */}
      <div className="chat-viewport" ref={scrollRef}>
        <div className="chat-container-max" style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Empty State / Course Guide */}
          {messages.length === 0 && (
            <div className="ws-empty-hero" style={{ marginTop: '20px' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '10px', marginBottom: '14px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <div style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '10px',
                    backgroundColor: 'var(--primary-subtle)',
                    border: '1px solid var(--citation-border)',
                    color: 'var(--primary)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <BookOpen size={19} />
                  </div>
                  <div>
                    <h3 style={{ fontSize: '15.5px', fontWeight: 600, color: 'var(--text-main)', margin: 0 }}>
                      Không gian hỏi đáp bám sát bài giảng (Grounded Workspace)
                    </h3>
                    <span style={{ fontSize: '12.5px', color: 'var(--text-muted)' }}>
                      Môn học: <strong>{courseCode} - {courseTitle}</strong>
                    </span>
                  </div>
                </div>
                <span className="ws-pill-live">
                  <span className="ts-breathe-dot" />
                  <span>{isZeroSources ? 'Chờ chọn nguồn' : `${selectedCount} nguồn sẵn sàng`}</span>
                </span>
              </div>

              {/* Compact VeilGuard-style Mini RAG Pipeline Strip */}
              <div className="ws-mini-flow" aria-label="Quy trình truy xuất RAG">
                <span className="ws-mini-flow-chip">{selectedCount}/{totalDocsCount} PDF nguồn</span>
                <span>→</span>
                <span className="ws-mini-flow-chip ws-mini-flow-chip--hub">ChromaDB • Cosine ≥ 0.50</span>
                <span>→</span>
                <span className="ws-mini-flow-chip ws-mini-flow-chip--ok">✓ Trích dẫn trang &amp; Guardrail</span>
              </div>

              <p style={{ fontSize: '13.5px', color: 'var(--text-muted)', lineHeight: 1.65, marginBottom: '16px' }}>
                Toàn bộ câu trả lời được <strong>bóc tách và trích dẫn số trang chính xác</strong> từ các tài liệu bài giảng bạn đã chọn ở cột trái. Nếu tài liệu không chứa đủ dữ kiện, Guardrail sẽ chủ động từ chối để chống ảo giác.
              </p>

              {/* Suggestion Chips */}
              <div style={{ borderTop: '1px solid var(--border-color)', paddingTop: '14px' }}>
                <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-muted)', display: 'block', marginBottom: '8px' }}>
                  💡 Gợi ý câu hỏi bắt đầu nhanh:
                </span>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                  {getQuickPromptsForCourse(courseCode).map((prompt, idx) => (
                    <button
                      key={prompt.label}
                      type="button"
                      disabled={isZeroSources}
                      onClick={() => handleSendMessage(prompt.query)}
                      className="btn-academic btn-outline"
                      style={{
                        textAlign: 'left',
                        padding: '8px 12px',
                        fontSize: '12.5px',
                        justifyContent: 'flex-start',
                        borderRadius: '8px',
                        whiteSpace: 'normal',
                        lineHeight: 1.45,
                      }}
                    >
                      {idx === 0 ? (
                        <BookOpen size={14} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                      ) : (
                        <Paperclip size={14} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                      )}
                      <span>{prompt.label}</span>
                    </button>
                  ))}

                  <button
                    type="button"
                    disabled={isZeroSources}
                    onClick={() => handleSendMessage('Giá cổ phiếu của Apple hôm nay là bao nhiêu?')}
                    className="btn-academic btn-outline"
                    style={{
                      textAlign: 'left',
                      padding: '8px 12px',
                      fontSize: '12.5px',
                      justifyContent: 'flex-start',
                      borderRadius: '8px',
                      borderColor: 'var(--guardrail-border)',
                      color: 'var(--guardrail-text)',
                      whiteSpace: 'normal',
                      lineHeight: 1.45,
                    }}
                    title="Thử nghiệm câu hỏi ngoài phạm vi để kiểm tra chốt chặn chống ảo giác"
                  >
                    <ShieldAlert size={14} className="text-amber-500" style={{ flexShrink: 0 }} />
                    <span>⚠️ Giá cổ phiếu Apple (Thử nghiệm chốt chặn từ chối trả lời)</span>
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Message List */}
          {messages.map((msg) => {
            const isUser = msg.sender === 'user';
            return (
              <div
                key={msg.id}
                className={`chat-message-row ${isUser ? 'user-row' : ''}`}
              >
                {!isUser && (
                  <div className="chat-avatar assistant" title="SmartStudy AI Assistant">
                    <Shield size={16} />
                  </div>
                )}

                <div
                  className={`chat-bubble ${isUser ? 'user-bubble' : 'assistant-bubble'}`}
                  style={{ position: 'relative' }}
                >
                  {/* System Error Card (Network Error, HTTP 4xx/5xx, API Error) — NEVER triggers Anti-Hallucination Guardrail */}
                  {msg.isError ? (
                    <div
                      className="error-card"
                      style={{
                        backgroundColor: 'var(--danger-bg)',
                        border: '1px solid var(--danger-border)',
                        borderRadius: '8px',
                        padding: '12px 14px',
                        marginTop: '2px',
                        color: 'var(--text-main)'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px' }}>
                        <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: '2px', color: 'var(--danger-text)' }} />
                        <div style={{ flex: 1 }}>
                          <div style={{ fontWeight: 600, fontSize: '13.5px', marginBottom: '4px', color: 'var(--danger-text)' }}>
                            Thông báo lỗi hệ thống / kết nối API
                          </div>
                          <div style={{ fontSize: '13px', lineHeight: 1.5, color: 'var(--text-main)' }}>
                            {msg.text}
                          </div>
                          {msg.errorMessage && msg.errorMessage !== msg.text && (
                            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>
                              Chi tiết: {msg.errorMessage}
                            </div>
                          )}
                          {msg.failedQuery && !isGenerating && (
                            <div style={{ marginTop: '10px' }}>
                              <button
                                type="button"
                                onClick={() => handleSendMessage(msg.failedQuery)}
                                className="btn-academic btn-outline"
                                style={{
                                  display: 'inline-flex',
                                  alignItems: 'center',
                                  gap: '6px',
                                  padding: '5px 12px',
                                  fontSize: '12px',
                                  borderRadius: '6px',
                                  color: 'var(--danger-text)',
                                  borderColor: 'var(--danger-border)',
                                  cursor: 'pointer'
                                }}
                              >
                                <RotateCcw size={13} />
                                <span>Thử lại câu hỏi này</span>
                              </button>
                            </div>
                          )}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <>
                      {/* Assistant Text with Inline Citations */}
                      {isUser ? (
                        <div style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word', lineHeight: 1.6 }}>
                          {msg.text}
                        </div>
                      ) : (
                        renderGroundedContent(msg.text, msg.citations)
                      )}

                      {/* Anti-Hallucination Guardrail Banner: CHỈ hiển thị khi HTTP 200 và Backend cắm cờ isOutOfScope */}
                      {msg.isOutOfScope && (
                        <div className="guardrail-alert" style={{ marginTop: '12px' }}>
                          <ShieldAlert size={18} style={{ flexShrink: 0, marginTop: '2px', color: 'var(--guardrail-text)' }} />
                          <div>
                            <strong style={{ display: 'block', marginBottom: '2px' }}>
                              Cảnh báo Chống Ảo Giác (Anti-Hallucination Guardrail):
                            </strong>
                            Hệ thống từ chối suy đoán do câu hỏi nằm ngoài phạm vi các tài liệu đang được chọn của môn {courseCode}.
                          </div>
                        </div>
                      )}

                      {/* Citation Quick Strip */}
                      {!isUser && msg.citations && msg.citations.length > 0 && (
                        <div style={{ marginTop: '12px', paddingTop: '10px', borderTop: '1px solid var(--border-subtle)' }}>
                          <div style={{ fontSize: '11px', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px' }}>
                            Căn cứ trích dẫn nguồn (Bấm để xem slide bài giảng):
                          </div>
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                            {msg.citations.map((c, cIdx) => (
                              <button
                                key={cIdx}
                                type="button"
                                onClick={() => onOpenCitation(c)}
                                className="citation-badge"
                                title="Bấm để mở slide bài giảng gốc trong bảng chi tiết bên phải"
                              >
                                <span className="font-mono font-bold">[{c.index || cIdx + 1}]</span>
                                <span>{c.doc} • Trang {c.page}</span>
                                <span style={{ opacity: 0.8 }}>({Math.round(c.cosine * 100)}%)</span>
                              </button>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Copy message button */}
                      {!isUser && !msg.isStreaming && msg.text && (
                        <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '8px' }}>
                          <button
                            type="button"
                            onClick={() => handleCopyMessage(msg.text, msg.id)}
                            className="btn-academic btn-outline"
                            style={{ padding: '3px 8px', fontSize: '11.5px', height: '24px', borderRadius: '4px' }}
                            title="Sao chép câu trả lời"
                          >
                            {copiedId === msg.id ? (
                              <>
                                <Check size={12} style={{ color: 'var(--success-text)' }} />
                                <span style={{ color: 'var(--success-text)' }}>Đã sao chép</span>
                              </>
                            ) : (
                              <>
                                <Copy size={12} />
                                <span>Sao chép</span>
                              </>
                            )}
                          </button>
                        </div>
                      )}
                    </>
                  )}
                </div>
              </div>
            );
          })}

          {/* Real-time Status Indicator */}
          {generatingStatus && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', padding: '6px 12px', color: 'var(--text-muted)', fontSize: '12px' }}>
              <div className="typing-indicator" style={{ display: 'inline-flex', gap: '4px' }}>
                <span className="typing-dot" />
                <span className="typing-dot" />
                <span className="typing-dot" />
              </div>
              <span>
                {generatingStatus === 'searching'
                  ? `Đang truy vấn vector trong ${selectedCount} tài liệu đã chọn...`
                  : 'Đang tổng hợp câu trả lời và gắn trích dẫn số trang...'}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <div className="chat-container-max">
          <div className="chat-composer-shell">
            <textarea
              ref={textareaRef}
              rows={1}
              disabled={isZeroSources || isGenerating}
              value={input}
              onChange={handleInputResize}
              onKeyDown={handleKeyDown}
              placeholder={
                isZeroSources
                  ? 'Vui lòng chọn tài liệu ở Bảng Nguồn (cột trái) để đặt câu hỏi...'
                  : `Đặt câu hỏi cho ${selectedCount} tài liệu bài giảng đã chọn... (Enter để gửi)`
              }
              className="chat-textarea"
              style={{
                opacity: isZeroSources ? 0.6 : 1,
                cursor: isZeroSources ? 'not-allowed' : 'text'
              }}
            />

            <div style={{
              position: 'absolute',
              right: '10px',
              bottom: '10px',
              display: 'flex',
              alignItems: 'center',
              gap: '6px'
            }}>
              {isGenerating ? (
                <button
                  type="button"
                  onClick={handleStopGenerating}
                  className="btn-academic btn-subtle"
                  style={{
                    width: '32px',
                    height: '32px',
                    padding: 0,
                    borderRadius: '8px',
                    color: 'var(--danger-text)'
                  }}
                  title="Dừng sinh câu trả lời"
                >
                  <Square size={14} />
                </button>
              ) : (
                <button
                  type="button"
                  disabled={!input.trim() || isZeroSources}
                  onClick={() => handleSendMessage()}
                  className="btn-academic btn-primary"
                  style={{
                    width: '32px',
                    height: '32px',
                    padding: 0,
                    borderRadius: '8px',
                    opacity: !input.trim() || isZeroSources ? 0.5 : 1
                  }}
                  title="Gửi câu hỏi"
                >
                  <Send size={15} />
                </button>
              )}
            </div>
          </div>

          <div
            className="chat-input-hint"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginTop: '6px',
              fontSize: '11px',
              color: 'var(--text-dim)'
            }}
          >
            <span>Nhấn <strong>Enter</strong> để gửi, <strong>Shift + Enter</strong> để xuống dòng.</span>
            <span>Mô hình RAG: CourseScopedRetriever + ChromaDB (Cosine &gt;= 0.50)</span>
          </div>
        </div>
      </div>
    </div>
  );
};
