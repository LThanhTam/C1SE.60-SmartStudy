import React, { useState, useEffect } from 'react';
import type { ChatMessage, Citation } from '../types/auth';
import { chatApi } from '../services/api';
import { X, Send, Bot, User, BookOpen, AlertTriangle, FileText } from 'lucide-react';

interface ChatModalProps {
  courseId: number;
  courseTitle: string;
  onClose: () => void;
}

export const ChatModal: React.FC<ChatModalProps> = ({ courseId, courseTitle, onClose }) => {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputQuery, setInputQuery] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);

  useEffect(() => {
    const initSession = async () => {
      try {
        const sessions = await chatApi.getSessions(courseId);
        if (sessions.length > 0) {
          const current = sessions[0];
          setSessionId(current.id);
          const history = await chatApi.getMessages(current.id);
          setMessages(history);
        } else {
          const newSession = await chatApi.createSession(courseId, 'Trợ lý học tập AI');
          setSessionId(newSession.id);
        }
      } catch (err) {
        console.error('Failed to init chat session', err);
      }
    };
    initSession();
  }, [courseId]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputQuery.trim() || !sessionId || isSending) return;

    const userText = inputQuery.trim();
    setInputQuery('');
    
    // Optimistic UI for user message
    const tempUserMsg: ChatMessage = {
      id: `temp-${Date.now()}`,
      session_id: sessionId,
      role: 'user',
      content: userText,
      citations: [],
      has_insufficient_info: false,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setIsSending(true);

    try {
      const assistantMsg = await chatApi.sendQuery(sessionId, userText);
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      console.error('Failed to send query', err);
    } finally {
      setIsSending(false);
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

        {/* Chat Body & Citation Drawer */}
        <div className="chat-modal-body">
          <div className="messages-stream">
            {messages.length === 0 ? (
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
                </div>
              </div>
            ) : (
              messages.map((m) => (
                <div key={m.id} className={`message-row ${m.role}`}>
                  <div className="msg-avatar">
                    {m.role === 'user' ? <User size={16} /> : <Bot size={16} />}
                  </div>
                  <div className="msg-bubble">
                    <div className="msg-text">{m.content}</div>

                    {/* Insufficient Info Warning */}
                    {m.has_insufficient_info && (
                      <div className="insufficient-badge">
                        <AlertTriangle size={14} />
                        <span>Ranh giới tri thức: Không tìm thấy dữ liệu trong bài giảng</span>
                      </div>
                    )}

                    {/* Citations List */}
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
            {isSending && (
              <div className="message-row assistant">
                <div className="msg-avatar">
                  <Bot size={16} />
                </div>
                <div className="msg-bubble typing">
                  <span>Trợ lý AI đang tra cứu bài giảng và suy luận...</span>
                </div>
              </div>
            )}
          </div>

          {/* Citation Preview Drawer */}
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
                    <strong>Độ tương đồng (Cosine):</strong> {(selectedCitation.similarity_score * 100).toFixed(1)}%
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
