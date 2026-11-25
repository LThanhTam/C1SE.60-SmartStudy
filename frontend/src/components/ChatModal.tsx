import React, { useState, useEffect, useRef } from 'react';
import type { ChatMessage, Citation, ChatSession } from '../types/auth';
import { chatApi } from '../services/api';
import {
  X,
  Send,
  Bot,
  User,
  BookOpen,
  AlertTriangle,
  FileText,
  Plus,
  Trash2,
  MessageSquare,
  Copy,
  Check,
  Sparkles,
} from 'lucide-react';

interface ChatModalProps {
  courseId: number;
  courseTitle: string;
  onClose: () => void;
}

// Markdown & Math Formatter Component (Task 5.7: Le Thi Diem Trinh & Kieu Minh Thu)
const FormattedContent: React.FC<{ content: string; isUser: boolean }> = ({ content, isUser }) => {
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

  const handleCopy = (codeText: string, idx: number) => {
    navigator.clipboard.writeText(codeText);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 2000);
  };

  if (isUser) {
    return <div className="msg-text">{content}</div>;
  }

  // Split code blocks
  const parts = content.split(/(```[\s\S]*?```)/g);

  return (
    <div className="markdown-formatted-text">
      {parts.map((part, pIdx) => {
        if (part.startsWith('```') && part.endsWith('```')) {
          const lines = part.slice(3, -3).trim().split('\n');
          const lang = lines[0].match(/^[a-zA-Z0-9_-]+$/) ? lines[0] : 'code';
          const codeText = lang === lines[0] ? lines.slice(1).join('\n') : lines.join('\n');

          return (
            <div key={pIdx} className="code-block-wrapper">
              <div className="code-block-header">
                <span>{lang}</span>
                <button
                  type="button"
                  className="code-copy-btn"
                  onClick={() => handleCopy(codeText, pIdx)}
                >
                  {copiedIdx === pIdx ? <Check size={12} /> : <Copy size={12} />}
                  <span>{copiedIdx === pIdx ? 'Đã sao chép' : 'Sao chép'}</span>
                </button>
              </div>
              <pre className="code-block-content">
                <code>{codeText}</code>
              </pre>
            </div>
          );
        }

        // Parse paragraphs, bold, inline code, and math ($...$)
        const paragraphs = part.split('\n\n').filter((p) => p.trim());
        return paragraphs.map((para, paraIdx) => {
          const lines = para.split('\n');
          return (
            <p key={`${pIdx}-${paraIdx}`}>
              {lines.map((line, lIdx) => {
                const tokens = line.split(/(`[^`]+`|\$[^$]+\$)/g);

                return (
                  <React.Fragment key={lIdx}>
                    {tokens.map((token, tIdx) => {
                      if (token.startsWith('`') && token.endsWith('`') && token.length > 2) {
                        return (
                          <code key={tIdx} className="inline-code-snippet">
                            {token.slice(1, -1)}
                          </code>
                        );
                      }
                      if (token.startsWith('$') && token.endsWith('$') && token.length > 2) {
                        return (
                          <span key={tIdx} className="math-formula-badge">
                            {token.slice(1, -1)}
                          </span>
                        );
                      }
                      // Handle **bold** text
                      const boldParts = token.split(/(\*\*[^*]+\*\*)/g);
                      return boldParts.map((bp, bIdx) => {
                        if (bp.startsWith('**') && bp.endsWith('**')) {
                          return <strong key={bIdx}>{bp.slice(2, -2)}</strong>;
                        }
                        return bp;
                      });
                    })}
                    {lIdx < lines.length - 1 && <br />}
                  </React.Fragment>
                );
              })}
            </p>
          );
        });
      })}
    </div>
  );
};

export const ChatModal: React.FC<ChatModalProps> = ({ courseId, courseTitle, onClose }) => {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputQuery, setInputQuery] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [streamingText, setStreamingText] = useState<string | null>(null);
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingText]);

  // Load Sessions for current course
  const loadSessions = async () => {
    try {
      const data = await chatApi.getSessions(courseId);
      setSessions(data);
      if (data.length > 0 && !activeSessionId) {
        selectSession(data[0].id);
      } else if (data.length === 0) {
        createNewSession();
      }
    } catch (err) {
      console.error('Failed to load sessions', err);
    }
  };

  useEffect(() => {
    loadSessions();
  }, [courseId]);

  const selectSession = async (sId: string) => {
    setActiveSessionId(sId);
    setStreamingText(null);
    try {
      const msgs = await chatApi.getMessages(sId);
      setMessages(msgs);
    } catch (err) {
      console.error('Failed to get session messages', err);
    }
  };

  const createNewSession = async () => {
    try {
      const newSession = await chatApi.createSession(courseId, 'Cuộc trò chuyện mới');
      setSessions((prev) => [newSession, ...prev]);
      setActiveSessionId(newSession.id);
      setMessages([]);
      setStreamingText(null);
    } catch (err) {
      console.error('Failed to create session', err);
    }
  };

  const handleDeleteSession = async (e: React.MouseEvent, sId: string) => {
    e.stopPropagation();
    if (!confirm('Bạn có chắc muốn xóa phiên trò chuyện này?')) return;
    try {
      await chatApi.deleteSession(sId);
      const remaining = sessions.filter((s) => s.id !== sId);
      setSessions(remaining);
      if (activeSessionId === sId) {
        if (remaining.length > 0) {
          selectSession(remaining[0].id);
        } else {
          createNewSession();
        }
      }
    } catch (err) {
      console.error('Failed to delete session', err);
    }
  };

  // Send Message with SSE streaming & fallback (Task 5.3 & Task 5.9: Le Thanh Tam & Le Thi Thanh Nguyet)
  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputQuery.trim() || !activeSessionId || isSending) return;

    const userText = inputQuery.trim();
    setInputQuery('');

    // Optimistic UI for user message
    const tempUserMsg: ChatMessage = {
      id: `temp-${Date.now()}`,
      session_id: activeSessionId,
      role: 'user',
      content: userText,
      citations: [],
      has_insufficient_info: false,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setIsSending(true);
    setStreamingText('');

    try {
      const token = localStorage.getItem('smartstudy_token');
      const response = await fetch(`http://127.0.0.1:8000/api/v1/chat-sessions/${activeSessionId}/query/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ query: userText, top_k: 4 }),
      });

      if (!response.ok || !response.body) {
        const fallbackMsg = await chatApi.sendQuery(activeSessionId, userText);
        setMessages((prev) => [...prev, fallbackMsg]);
        setStreamingText(null);
        setIsSending(false);
        loadSessions();
        return;
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let accumulated = '';
      let doneMessage: ChatMessage | null = null;

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n');

        for (let i = 0; i < lines.length; i++) {
          const line = lines[i].trim();
          if (line.startsWith('data:')) {
            const dataStr = line.replace('data:', '').trim();
            if (!dataStr) continue;

            try {
              const parsed = JSON.parse(dataStr);
              if (parsed.token) {
                accumulated += parsed.token;
                setStreamingText(accumulated);
              } else if (parsed.content && parsed.id) {
                doneMessage = parsed;
              }
            } catch (pErr) {
              // ignore partial chunk json errors
            }
          }
        }
      }

      if (doneMessage) {
        setMessages((prev) => [...prev, doneMessage!]);
      } else if (accumulated) {
        setMessages((prev) => [
          ...prev,
          {
            id: `stream-${Date.now()}`,
            session_id: activeSessionId,
            role: 'assistant',
            content: accumulated,
            citations: [],
            has_insufficient_info: false,
            created_at: new Date().toISOString(),
          },
        ]);
      }

      loadSessions();
    } catch (err) {
      console.warn('Streaming failed, fallback to standard query', err);
      try {
        const fallbackMsg = await chatApi.sendQuery(activeSessionId, userText);
        setMessages((prev) => [...prev, fallbackMsg]);
      } catch (fErr) {
        console.error('Failed to send query fallback', fErr);
      }
    } finally {
      setIsSending(false);
      setStreamingText(null);
    }
  };

  return (
    <div className="modal-backdrop">
      <div className="chat-modal-window">
        {/* Header */}
        <div className="chat-modal-header">
          <div className="chat-header-info">
            <div className="chat-bot-avatar">
              <Bot size={20} color="#ffffff" />
            </div>
            <div>
              <h3>Trợ lý SmartStudy AI</h3>
              <p>{courseTitle} (Môn học được phân vùng cách ly dữ liệu)</p>
            </div>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        {/* Chat Body: Sidebar + Messages Stream + Citation Drawer */}
        <div className="chat-modal-body">
          {/* History Sessions Sidebar (Task 5.6: Le Thi Diem Trinh) */}
          <div className="chat-sessions-sidebar">
            <div className="chat-sidebar-header">
              <span>Lịch sử chat</span>
              <button className="btn-new-chat" onClick={createNewSession}>
                <Plus size={12} />
                <span>Mới</span>
              </button>
            </div>
            <div className="chat-sessions-list">
              {sessions.map((s) => (
                <div
                  key={s.id}
                  className={`session-item ${s.id === activeSessionId ? 'active' : ''}`}
                  onClick={() => selectSession(s.id)}
                >
                  <MessageSquare size={13} style={{ marginRight: 6, flexShrink: 0 }} />
                  <span className="session-title-text" title={s.title}>
                    {s.title}
                  </span>
                  <button
                    className="session-delete-btn"
                    title="Xóa phiên"
                    onClick={(e) => handleDeleteSession(e, s.id)}
                  >
                    <Trash2 size={12} />
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Main Messages Stream */}
          <div className="messages-stream">
            {messages.length === 0 && !streamingText ? (
              <div className="chat-empty-state">
                <BookOpen size={36} color="#818cf8" />
                <p>Hãy đặt bất kỳ câu hỏi nào về nội dung tài liệu bài giảng của môn học này!</p>
                <div className="quick-prompt-chips">
                  <button onClick={() => setInputQuery('Yêu cầu chức năng và phi chức năng khác nhau như thế nào?')}>
                    Yêu cầu chức năng vs phi chức năng?
                  </button>
                  <button onClick={() => setInputQuery('Các vai trò cốt lõi trong Scrum là gì?')}>
                    Các vai trò trong Scrum?
                  </button>
                  <button onClick={() => setInputQuery('Thời gian Sprint thường kéo dài bao lâu?')}>
                    Thời gian Sprint trong Agile?
                  </button>
                </div>
              </div>
            ) : (
              messages.map((m) => (
                <div key={m.id} className={`message-row ${m.role}`}>
                  <div className="msg-avatar">
                    {m.role === 'user' ? <User size={16} /> : <Bot size={16} />}
                  </div>
                  <div className="msg-bubble">
                    <FormattedContent content={m.content} isUser={m.role === 'user'} />

                    {/* Insufficient Info Warning (Task 5.5: Le Thanh Tam) */}
                    {m.has_insufficient_info && (
                      <div className="insufficient-badge">
                        <AlertTriangle size={14} />
                        <span>Ranh giới tri thức: Không tìm thấy dữ liệu trong bài giảng</span>
                      </div>
                    )}

                    {/* Citations List (Task 5.8: Le Thi Diem Trinh) */}
                    {m.citations && m.citations.length > 0 && (
                      <div className="citations-container">
                        <span className="cit-label">Nguồn trích dẫn:</span>
                        <div className="cit-badges-list">
                          {m.citations.map((c, idx) => (
                            <button
                              key={idx}
                              className="citation-badge"
                              onClick={() => setSelectedCitation(c)}
                            >
                              <FileText size={12} />
                              <span>
                                {c.document_name} - Trang {c.page_number}
                              </span>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}

            {/* Live Streaming Assistant Message (Task 5.3 & Task 5.9) */}
            {streamingText !== null && (
              <div className="message-row assistant">
                <div className="msg-avatar">
                  <Bot size={16} />
                </div>
                <div className="msg-bubble">
                  {streamingText ? (
                    <FormattedContent content={streamingText} isUser={false} />
                  ) : (
                    <div className="typing">
                      <Sparkles size={14} style={{ display: 'inline', marginRight: 6 }} />
                      <span>Trợ lý AI đang tra cứu giáo trình và đối soát trích dẫn...</span>
                    </div>
                  )}
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Citation Preview Drawer (Task 5.8: Le Thi Diem Trinh) */}
          {selectedCitation && (
            <div className="citation-preview-drawer">
              <div className="drawer-header">
                <h4>Trích đoạn tài liệu gốc</h4>
                <button onClick={() => setSelectedCitation(null)}>
                  <X size={16} />
                </button>
              </div>
              <div className="drawer-content">
                <div className="drawer-meta">
                  <strong>Tài liệu:</strong> {selectedCitation.document_name}
                </div>
                <div className="drawer-meta">
                  <strong>Trang bài giảng:</strong> Trang {selectedCitation.page_number}
                </div>
                {selectedCitation.similarity_score && (
                  <div className="drawer-meta">
                    <strong>Độ tương đồng:</strong> {(selectedCitation.similarity_score * 100).toFixed(1)}%
                  </div>
                )}
                <div className="drawer-snippet-box">
                  <p>{selectedCitation.snippet}</p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <form onSubmit={handleSendMessage} className="chat-input-bar">
          <input
            type="text"
            placeholder="Nhập câu hỏi cần trợ lý giải đáp..."
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            disabled={isSending}
          />
          <button type="submit" className="btn btn-primary" disabled={isSending || !inputQuery.trim()}>
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
};
