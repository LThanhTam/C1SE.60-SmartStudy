import React, { useState } from 'react';
import {
  FileText,
  ShieldCheck,
  CheckCircle2,
  ArrowRight,
  BookOpen,
  GraduationCap,
  Sliders,
  Users,
  Sparkles,
  Plus,
  ChevronDown,
  Upload,
  MessageSquareText,
  ClipboardCheck,
  AlertTriangle
} from 'lucide-react';
import { ThemeToggle } from './ThemeToggle';
import { BrandMark } from './BrandMark';

interface LandingViewProps {
  onOpenLogin: () => void;
  onOpenRegister: () => void;
  onOpenEnroll: () => void;
}

interface FlowNode {
  id: string;
  label: string;
  detail: string;
  pathIndex: number;
}

const FLOW_INPUTS: FlowNode[] = [
  {
    id: 'slides',
    label: 'Slide PDF bài giảng',
    detail: 'PyMuPDF bóc tách văn bản giữ nguyên số trang từng slide để đối chiếu chính xác.',
    pathIndex: 0
  },
  {
    id: 'syllabus',
    label: 'Đề cương môn học',
    detail: 'Phân vùng vector độc lập theo từng lớp học phần, không trộn lẫn kiến thức giữa các môn.',
    pathIndex: 1
  },
  {
    id: 'notes',
    label: 'Tài liệu tham khảo',
    detail: 'Recursive Chunker tách đoạn 600 ký tự (overlap 100) và lập chỉ mục tức thì vào ChromaDB.',
    pathIndex: 2
  }
];

const FLOW_OUTPUTS: FlowNode[] = [
  {
    id: 'cited',
    label: 'Trích dẫn số trang',
    detail: 'Mọi nhận định gắn kèm thẻ [1], [2] bấm mở xem ngay nguyên văn đoạn trích và điểm Cosine.',
    pathIndex: 0
  },
  {
    id: 'quiz',
    label: 'Trắc nghiệm ôn tập',
    detail: 'Sinh câu hỏi 4 đáp án bám sát slide bài giảng, chấm điểm tự động và chỉ rõ lỗ hổng kiến thức.',
    pathIndex: 1
  },
  {
    id: 'guardrail',
    label: 'Chống ảo giác AI',
    detail: 'Tự động từ chối suy diễn khi điểm tương đồng Cosine < 0.55 hoặc kiến thức nằm ngoài giáo trình.',
    pathIndex: 2
  }
];

interface DemoScenario {
  id: string;
  chipLabel: string;
  question: string;
  isGuardrail?: boolean;
  answerParts: Array<{ text: string; citationId?: number }>;
  citations: Array<{
    id: number;
    file: string;
    page: number;
    score: string;
    excerpt: string;
  }>;
}

const DEMO_SCENARIOS: DemoScenario[] = [
  {
    id: 'guardrail',
    chipLabel: 'Cơ chế chống ảo giác RAG',
    question: 'Hệ thống xử lý thế nào khi sinh viên hỏi kiến thức không có trong giáo trình?',
    answerParts: [
      {
        text: 'Trước khi tổng hợp câu trả lời, SmartStudy AI truy xuất Top-K = 4 đoạn văn bản có độ tương đồng Cosine ≥ 0.55 từ ChromaDB',
        citationId: 1
      },
      {
        text: '. Nếu không tìm thấy ngữ cảnh đạt ngưỡng trong các tài liệu môn học đang chọn, cơ chế phòng vệ Guardrail sẽ tự động từ chối suy diễn để đảm bảo 0% ảo giác',
        citationId: 2
      },
      { text: '.' }
    ],
    citations: [
      {
        id: 1,
        file: 'Chuong3_RAG_Architecture.pdf',
        page: 14,
        score: '0.89',
        excerpt:
          'Hệ thống Grounded RAG truy xuất Top-K = 4 đoạn văn bản có độ tương đồng Cosine >= 0.55 từ ChromaDB trước khi tổng hợp câu trả lời, buộc mọi nhận định đều gắn kèm trích dẫn số trang.'
      },
      {
        id: 2,
        file: 'DeCuong_CMU_SE450.pdf',
        page: 6,
        score: '0.84',
        excerpt:
          'Cơ chế phòng vệ chống ảo giác (Insufficient-Information Guardrail) sẽ tự động từ chối trả lời khi không tìm thấy ngữ cảnh đạt ngưỡng trong giáo trình môn học đã được giảng viên phê duyệt.'
      }
    ]
  },
  {
    id: 'requirements',
    chipLabel: 'Yêu cầu phần mềm (CMU-SE 450)',
    question: 'Phân loại Yêu cầu chức năng (FR) và Phi chức năng (NFR) trong tài liệu môn học?',
    answerParts: [
      {
        text: 'Theo Chương 1 giáo trình Kỹ thuật phần mềm, Yêu cầu chức năng (FR) định nghĩa các hành vi cụ thể, dịch vụ và tính năng mà hệ thống phải thực hiện',
        citationId: 1
      },
      {
        text: '; trong khi Yêu cầu phi chức năng (NFR) xác định các tiêu chuẩn chất lượng như hiệu năng, bảo mật, độ tin cậy và ràng buộc vận hành',
        citationId: 2
      },
      { text: '.' }
    ],
    citations: [
      {
        id: 1,
        file: 'Software_Engineering_Requirements_CMU.pdf',
        page: 1,
        score: '0.97',
        excerpt:
          'Yêu cầu chức năng (Functional Requirements - FR): Định nghĩa các hành vi cụ thể, dịch vụ và chức năng mà hệ thống phần mềm phải cung cấp cho người dùng.'
      },
      {
        id: 2,
        file: 'Software_Engineering_Requirements_CMU.pdf',
        page: 2,
        score: '0.91',
        excerpt:
          'Yêu cầu phi chức năng (Non-Functional Requirements - NFR): Xác định các tiêu chuẩn chất lượng (hiệu năng, bảo mật, khả năng mở rộng) và ràng buộc hệ thống.'
      }
    ]
  },
  {
    id: 'out_of_scope',
    chipLabel: 'Thử câu hỏi ngoài giáo trình',
    question: 'Giá cổ phiếu công nghệ hôm nay tăng hay giảm bao nhiêu phần trăm?',
    isGuardrail: true,
    answerParts: [
      {
        text: 'Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này. Vui lòng đặt câu hỏi liên quan đến 3 tài liệu bài giảng môn CMU-SE 450 bạn đã chọn hoặc tải thêm giáo trình phù hợp.'
      }
    ],
    citations: []
  }
];

const HOW_STEPS = [
  {
    step: '01',
    icon: Upload,
    title: 'Ghi danh lớp & tải tài liệu PDF',
    desc: 'Giảng viên tải slide bài giảng theo môn học, hoặc sinh viên nhập mã lớp (ví dụ SS450A) để mở ngay kho giáo trình đã lập chỉ mục.'
  },
  {
    step: '02',
    icon: MessageSquareText,
    title: 'Tick chọn nguồn & hỏi đáp RAG',
    desc: 'Chọn đúng tập tài liệu cần tra cứu ở Bảng Nguồn. SmartStudy AI trả lời dạng streaming kèm trích dẫn [1], [2] đối chiếu thẳng số trang gốc.'
  },
  {
    step: '03',
    icon: ClipboardCheck,
    title: 'Sinh Quiz ôn tập & lấp lỗ hổng',
    desc: 'Tạo đề trắc nghiệm tự động từ chính slide vừa học, chấm điểm tức thì, thống kê chủ đề yếu và nối lại khung chat để ôn sâu.'
  }
];

const ROLE_TABS = {
  STUDENT: {
    label: 'Sinh viên',
    icon: GraduationCap,
    heading: 'Hỏi đáp bám sát bài giảng và tự ôn tập trắc nghiệm',
    points: [
      'Hỏi đáp trực tiếp trên giáo trình PDF của từng môn học với trích dẫn [1], [2] bấm mở xem ngay trang gốc.',
      'Tạo bài luyện tập trắc nghiệm từ tài liệu môn học, chấm điểm tự động và giải thích chi tiết từng đáp án.',
      'Theo dõi tiến độ học tập, phát hiện lỗ hổng kiến thức và hỏi lại trợ lý AI ngay từ câu làm sai.'
    ]
  },
  LECTURER: {
    label: 'Giảng viên',
    icon: BookOpen,
    heading: 'Kiểm soát tri thức lớp học và sinh ngân hàng đề thi',
    points: [
      'Tải lên slide, đề cương PDF theo từng phân vùng môn học; hệ thống tự tách đoạn và lập chỉ mục vector.',
      'Sinh bộ đề trắc nghiệm chuẩn hóa từ chính tài liệu giảng dạy, duyệt và phát hành cho sinh viên trong lớp.',
      'Quản lý danh sách sinh viên ghi danh bằng mã lớp và xem thống kê mức độ hiểu bài của cả lớp.'
    ]
  },
  ADMIN: {
    label: 'Quản trị viên',
    icon: Sliders,
    heading: 'Phân quyền RBAC toàn hệ thống và giám sát hiệu năng',
    points: [
      'Quản lý tài khoản, kích hoạt hoặc phân quyền Sinh viên, Giảng viên và Quản trị viên tập trung.',
      'Chạy kiểm thử Benchmark RAG đo lường Recall@4, độ trễ truy vấn vector và tỷ lệ kích hoạt Guardrail.',
      'Giám sát kho giáo trình toàn trường và kiểm định chất lượng hệ thống theo tiêu chuẩn ISO-9126.'
    ]
  }
} as const;

const FAQ_ITEMS = [
  {
    q: 'SmartStudy AI khác gì so với ChatGPT thông thường?',
    a: 'Thay vì trả lời từ tri thức chung dễ bịa thông tin, SmartStudy AI chỉ truy xuất từ chính các file PDF bài giảng bạn tick chọn trong môn học (Grounded RAG), luôn đính kèm số trang gốc và chủ động từ chối trả lời khi vượt ngoài tài liệu.'
  },
  {
    q: 'Tài liệu PDF giữa các môn học có bị lẫn vào nhau không?',
    a: 'Không. Mỗi môn học được cô lập bằng một phân vùng vector (CourseScopedRetriever) riêng trên ChromaDB. Khi bạn đang ở môn CMU-SE 450, trợ lý chỉ tìm kiếm trong tập nguồn bạn chọn của môn đó.'
  },
  {
    q: 'Cơ chế chống ảo giác (Guardrail) hoạt động dựa trên ngưỡng nào?',
    a: 'Hệ thống kiểm tra điểm tương đồng Cosine của Top-K = 4 đoạn văn bản truy xuất được. Nếu không có đoạn nào đạt ngưỡng Cosine ≥ 0.55, Guardrail lập tức kích hoạt và thông báo không đủ dữ kiện trong giáo trình.'
  },
  {
    q: 'Sinh viên tham gia lớp học của giảng viên bằng cách nào?',
    a: 'Sau khi đăng nhập, bạn bấm nút "Ghi danh" và nhập mã lớp do giảng viên cung cấp (ví dụ mã mẫu SS450A cho môn CMU-SE 450) để truy cập ngay toàn bộ tài liệu và đề ôn tập của lớp.'
  },
  {
    q: 'Hệ thống có hỗ trợ dùng thử nhanh mà không cần cấu hình phức tạp không?',
    a: 'Có. Ở màn hình Đăng nhập có sẵn tài khoản thử nghiệm cho cả 3 vai trò Sinh viên, Giảng viên và Quản trị viên, đồng thời hỗ trợ chế độ RAG nội bộ (local embedding) chạy mượt ngay trên máy cá nhân.'
  }
];

export const LandingView: React.FC<LandingViewProps> = ({
  onOpenLogin,
  onOpenRegister,
  onOpenEnroll
}) => {
  const [activeFlowIndex, setActiveFlowIndex] = useState<number>(0);
  const [activeFlowSide, setActiveFlowSide] = useState<'input' | 'output'>('output');
  const [activeScenarioId, setActiveScenarioId] = useState<string>('guardrail');
  const [activeCitationId, setActiveCitationId] = useState<number>(1);
  const [activeRoleTab, setActiveRoleTab] = useState<'STUDENT' | 'LECTURER' | 'ADMIN'>('STUDENT');
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(0);

  const currentFlowNote =
    activeFlowSide === 'input'
      ? FLOW_INPUTS[activeFlowIndex] || FLOW_INPUTS[0]
      : FLOW_OUTPUTS[activeFlowIndex] || FLOW_OUTPUTS[0];

  const currentScenario =
    DEMO_SCENARIOS.find((s) => s.id === activeScenarioId) || DEMO_SCENARIOS[0];
  const currentCitation =
    currentScenario.citations.find((c) => c.id === activeCitationId) ||
    currentScenario.citations[0] ||
    null;

  const currentRole = ROLE_TABS[activeRoleTab];

  const handleSelectScenario = (scenarioId: string) => {
    setActiveScenarioId(scenarioId);
    setActiveCitationId(1);
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--bg-main)',
        color: 'var(--text-main)'
      }}
    >
      <a className="skip-link" href="#main-content">
        Bỏ qua tới nội dung chính
      </a>

      {/* Fixed Opaque Navbar */}
      <header className="ts-nav">
        <div className="ts-wrap ts-nav-inner">
          <a
            href="#top"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '10px',
              textDecoration: 'none',
              color: 'var(--text-main)'
            }}
          >
            <BrandMark size={30} />
            <span
              style={{
                fontFamily: 'var(--font-display)',
                fontSize: '18px',
                fontWeight: 600,
                letterSpacing: '-0.02em'
              }}
            >
              SmartStudy AI
            </span>
          </a>

          <nav className="ts-nav-links" aria-label="Điều hướng chính">
            <a className="ts-nav-link" href="#live-demo">
              Hỏi đáp thử
            </a>
            <a className="ts-nav-link" href="#quy-trinh">
              Quy trình
            </a>
            <a className="ts-nav-link" href="#vai-tro">
              Vai trò
            </a>
            <a className="ts-nav-link" href="#faq">
              FAQ
            </a>
            <button
              type="button"
              onClick={onOpenEnroll}
              style={{
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                fontFamily: 'var(--font-sans)'
              }}
              className="ts-nav-link"
            >
              Ghi danh
            </button>
          </nav>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <ThemeToggle />

            <button
              type="button"
              onClick={onOpenRegister}
              style={{
                background: 'none',
                border: 'none',
                color: 'var(--text-muted)',
                fontSize: '14.5px',
                fontWeight: 500,
                cursor: 'pointer',
                padding: '8px 10px'
              }}
            >
              Đăng ký
            </button>

            <button
              type="button"
              onClick={onOpenLogin}
              className="ts-btn ts-btn-primary"
            >
              <span>Đăng nhập</span>
              <ArrowRight size={15} />
            </button>
          </div>
        </div>
      </header>

      <main id="main-content">
        {/* ═══ SCREEN 1: VEILGUARD-INSPIRED 2-COLUMN HERO + RAG NODE-FLOW DIAGRAM ═══ */}
        <section id="top" className="ts-hero">
          <div className="ts-wrap">
            <div className="ts-hero-grid">
              {/* Left 5 cols: Crisp 3-line headline, value prop, dual CTAs, trust metrics */}
              <div className="ts-hero-enter" style={{ display: 'flex', flexDirection: 'column', gap: '22px' }}>
                <div className="ts-eyebrow">
                  <span className="ts-breathe-dot" />
                  <span>CMU-SE 450 • CAPSTONE PROJECT 1 • ĐẠI HỌC DUY TÂN</span>
                </div>

                <h1 className="ts-h1">
                  Trợ lý RAG
                  <br />
                  bám sát giáo trình
                  <br />
                  cho từng môn học.
                </h1>

                <p className="ts-lead">
                  Biến slide PDF và đề cương bài giảng thành không gian hỏi đáp có trích dẫn số trang chính xác, tự động từ chối suy diễn ngoài nguồn và sinh đề ôn tập tức thì.
                </p>

                <div
                  className="ts-btn-row-mobile"
                  style={{ display: 'flex', flexWrap: 'wrap', gap: '12px', paddingTop: '4px' }}
                >
                  <button
                    type="button"
                    onClick={onOpenLogin}
                    className="ts-btn ts-btn-primary"
                  >
                    <span>Vào không gian học tập</span>
                    <ArrowRight size={16} />
                  </button>

                  <button
                    type="button"
                    onClick={onOpenEnroll}
                    className="ts-btn ts-btn-tonal"
                  >
                    <Users size={15} />
                    <span>Ghi danh bằng mã lớp</span>
                  </button>
                </div>

                <div
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    gap: '20px',
                    paddingTop: '14px',
                    borderTop: '1px solid var(--border-color)',
                    fontSize: '13.5px',
                    color: 'var(--text-muted)'
                  }}
                >
                  <span>
                    <strong style={{ color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>100%</strong> Recall@4
                  </span>
                  <span>
                    <strong style={{ color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>2.2 ms</strong> truy vấn vector
                  </span>
                  <span>
                    <strong style={{ color: 'var(--text-main)', fontFamily: 'var(--font-mono)' }}>0.0%</strong> ảo giác ngoài nguồn
                  </span>
                </div>
              </div>

              {/* Right 6 cols: VeilGuard-inspired Interactive RAG Node-Flow Diagram */}
              <div className="ts-hero-enter-delay">
                <div className="vg-flow-card" aria-label="Sơ đồ luồng xử lý Grounded RAG của SmartStudy AI">
                  <div className="vg-flow-header">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '11.5px',
                          fontWeight: 600,
                          color: 'var(--primary)',
                          backgroundColor: 'var(--primary-subtle)',
                          padding: '3px 8px',
                          borderRadius: '6px'
                        }}
                      >
                        GROUNDED RAG PIPELINE
                      </span>
                    </div>
                    <span
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '6px',
                        fontFamily: 'var(--font-mono)',
                        fontSize: '11.5px',
                        color: 'var(--text-muted)'
                      }}
                    >
                      <span className="ts-breathe-dot" />
                      <span>Cosine ≥ 0.55</span>
                    </span>
                  </div>

                  {/* Interactive 3-column Node Flow */}
                  <div className="vg-flow-stage">
                    {/* Connecting SVG Curves (VeilGuard line-draw animation) */}
                    <svg
                      className="vg-flow-svg"
                      viewBox="0 0 560 224"
                      preserveAspectRatio="none"
                      aria-hidden="true"
                    >
                      {/* Left inputs -> Center hub */}
                      <path
                        d="M 168 38 C 218 38, 224 112, 242 112"
                        className={`vg-flow-path ${activeFlowIndex === 0 ? 'vg-flow-path--active' : ''}`}
                      />
                      <path
                        d="M 168 112 L 242 112"
                        className={`vg-flow-path ${activeFlowIndex === 1 ? 'vg-flow-path--active' : ''}`}
                      />
                      <path
                        d="M 168 186 C 218 186, 224 112, 242 112"
                        className={`vg-flow-path ${activeFlowIndex === 2 ? 'vg-flow-path--active' : ''}`}
                      />
                      {/* Center hub -> Right verified outputs */}
                      <path
                        d="M 318 112 C 336 112, 342 38, 392 38"
                        className={`vg-flow-path ${activeFlowIndex === 0 ? 'vg-flow-path--active' : ''}`}
                      />
                      <path
                        d="M 318 112 L 392 112"
                        className={`vg-flow-path ${activeFlowIndex === 1 ? 'vg-flow-path--active' : ''}`}
                      />
                      <path
                        d="M 318 112 C 336 112, 342 186, 392 186"
                        className={`vg-flow-path ${activeFlowIndex === 2 ? 'vg-flow-path--active' : ''}`}
                      />
                    </svg>

                    {/* Left Column: Input Sources */}
                    <div className="vg-flow-col">
                      {FLOW_INPUTS.map((item, idx) => {
                        const isActive = activeFlowIndex === idx;
                        return (
                          <button
                            key={item.id}
                            type="button"
                            onMouseEnter={() => {
                              setActiveFlowIndex(idx);
                              setActiveFlowSide('input');
                            }}
                            onClick={() => {
                              setActiveFlowIndex(idx);
                              setActiveFlowSide('input');
                            }}
                            className={`vg-node-pill ${isActive ? 'is-active' : ''}`}
                            style={{ animationDelay: `${0.12 + idx * 0.1}s` }}
                          >
                            <FileText size={15} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                            <span>{item.label}</span>
                          </button>
                        );
                      })}
                    </div>

                    {/* Center Column: SmartStudy RAG + Guardrail Hub */}
                    <div className="vg-hub-wrap">
                      <div className="vg-hub" title="SmartStudy Grounded RAG Engine">
                        <ShieldCheck size={28} />
                        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '10px', fontWeight: 700, letterSpacing: '0.04em' }}>
                          RAG HUB
                        </span>
                      </div>
                      <span className="vg-hub-caption">ChromaDB • Top-K=4</span>
                    </div>

                    {/* Right Column: Verified Outputs */}
                    <div className="vg-flow-col">
                      {FLOW_OUTPUTS.map((item, idx) => {
                        const isActive = activeFlowIndex === idx;
                        return (
                          <button
                            key={item.id}
                            type="button"
                            onMouseEnter={() => {
                              setActiveFlowIndex(idx);
                              setActiveFlowSide('output');
                            }}
                            onClick={() => {
                              setActiveFlowIndex(idx);
                              setActiveFlowSide('output');
                            }}
                            className={`vg-node-pill vg-node-pill--output ${isActive ? 'is-active' : ''}`}
                            style={{ animationDelay: `${0.55 + idx * 0.12}s` }}
                          >
                            <CheckCircle2 size={15} style={{ flexShrink: 0 }} />
                            <span>{item.label}</span>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Interactive Flow Inspector Caption */}
                  <div className="vg-flow-footer">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flex: '1 1 240px' }}>
                      <Sparkles size={14} style={{ color: 'var(--primary)', flexShrink: 0 }} />
                      <span>
                        <strong style={{ color: 'var(--text-main)' }}>{currentFlowNote.label}:</strong>{' '}
                        {currentFlowNote.detail}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* ═══ SCREEN 2: DEEPTHINK-INSPIRED LIVE GROUNDED Q&A COMPOSER PREVIEW ═══ */}
        <section id="live-demo" className="ts-section ts-section-surface">
          <div className="ts-wrap">
            <div style={{ maxWidth: '720px', marginBottom: '36px' }}>
              <div className="ts-eyebrow" style={{ marginBottom: '12px' }}>
                <span>TRẢI NGHIỆM TRỰC TIẾP • LIVE GROUNDED REASONING</span>
              </div>
              <h2 className="ts-h2">
                Hỏi từ giáo trình.{' '}
                <span style={{ color: 'var(--text-muted)' }}>Kiểm chứng ngay từng số trang.</span>
              </h2>
            </div>

            <div className="dt-composer-shell">
              {/* Top Bar: Prompt Selector & Source Context Pill (DeepThink style) */}
              <div
                style={{
                  padding: '16px 20px',
                  borderBottom: '1px solid var(--border-color)',
                  backgroundColor: 'var(--bg-surface)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  flexWrap: 'wrap',
                  gap: '12px'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                  <span
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '5px',
                      padding: '5px 10px',
                      borderRadius: '999px',
                      backgroundColor: 'var(--primary-subtle)',
                      color: 'var(--primary)',
                      fontFamily: 'var(--font-mono)',
                      fontSize: '12px',
                      fontWeight: 600
                    }}
                  >
                    <Plus size={13} />
                    <span>3 nguồn PDF (CMU-SE 450)</span>
                  </span>

                  {DEMO_SCENARIOS.map((sc) => {
                    const active = sc.id === activeScenarioId;
                    return (
                      <button
                        key={sc.id}
                        type="button"
                        onClick={() => handleSelectScenario(sc.id)}
                        className={`dt-sample-pill ${active ? 'is-active' : ''}`}
                      >
                        {sc.chipLabel}
                      </button>
                    );
                  })}
                </div>

                <span
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                    fontFamily: 'var(--font-mono)',
                    fontSize: '12px',
                    color: 'var(--text-muted)'
                  }}
                >
                  <span className="ts-breathe-dot" />
                  <span>Grounded RAG Active</span>
                </span>
              </div>

              {/* Body: Multi-turn Q&A + Live Citation Verification */}
              <div style={{ padding: '24px 20px', display: 'flex', flexDirection: 'column', gap: '18px' }}>
                {/* Student Question Bubble */}
                <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                  <div
                    style={{
                      backgroundColor: 'var(--primary)',
                      color: '#ffffff',
                      padding: '11px 16px',
                      borderRadius: '14px',
                      fontSize: '14.5px',
                      lineHeight: 1.5,
                      maxWidth: '82%'
                    }}
                  >
                    {currentScenario.question}
                  </div>
                </div>

                {/* Assistant Grounded Response */}
                <div
                  style={{
                    backgroundColor: currentScenario.isGuardrail ? 'var(--guardrail-bg)' : 'var(--bg-surface)',
                    border: `1px solid ${currentScenario.isGuardrail ? 'var(--guardrail-border)' : 'var(--border-color)'}`,
                    borderRadius: '14px',
                    padding: '18px 20px',
                    fontSize: '14.5px',
                    lineHeight: 1.65,
                    color: currentScenario.isGuardrail ? 'var(--guardrail-text)' : 'var(--text-main)'
                  }}
                >
                  {currentScenario.isGuardrail && (
                    <div
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '6px',
                        fontFamily: 'var(--font-mono)',
                        fontSize: '11.5px',
                        fontWeight: 700,
                        marginBottom: '8px'
                      }}
                    >
                      <AlertTriangle size={14} />
                      <span>ANTI-HALLUCINATION GUARDRAIL KÍCH HOẠT (COSINE &lt; 0.55)</span>
                    </div>
                  )}

                  <p style={{ margin: currentScenario.citations.length > 0 ? '0 0 12px 0' : 0 }}>
                    {currentScenario.answerParts.map((part, idx) => (
                      <React.Fragment key={idx}>
                        {part.text}
                        {part.citationId !== undefined && (
                          <>
                            {' '}
                            <button
                              type="button"
                              onClick={() => setActiveCitationId(part.citationId!)}
                              className="inline-citation-badge"
                              style={{
                                borderColor: activeCitationId === part.citationId ? 'var(--primary)' : undefined,
                                backgroundColor: activeCitationId === part.citationId ? 'var(--citation-hover-bg)' : undefined
                              }}
                              aria-label={`Xem trích dẫn nguồn ${part.citationId}`}
                            >
                              {part.citationId}
                            </button>
                          </>
                        )}
                      </React.Fragment>
                    ))}
                  </p>

                  {currentScenario.citations.length > 0 && (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                      {currentScenario.citations.map((c) => {
                        const isSelected = activeCitationId === c.id;
                        return (
                          <button
                            key={c.id}
                            type="button"
                            onClick={() => setActiveCitationId(c.id)}
                            className="citation-badge"
                            style={{
                              margin: 0,
                              borderColor: isSelected ? 'var(--primary)' : undefined,
                              backgroundColor: isSelected ? 'var(--citation-hover-bg)' : undefined
                            }}
                          >
                            <FileText size={12} />
                            <span>
                              [{c.id}] {c.file} • Trang {c.page}
                            </span>
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>

                {/* Source Excerpt Inspector */}
                {currentCitation && (
                  <div
                    style={{
                      borderRadius: '12px',
                      border: '1px solid var(--border-color)',
                      backgroundColor: 'var(--bg-main)',
                      padding: '15px 18px'
                    }}
                  >
                    <div
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        marginBottom: '8px',
                        gap: '8px',
                        flexWrap: 'wrap'
                      }}
                    >
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '12px',
                          fontWeight: 600,
                          color: 'var(--primary)'
                        }}
                      >
                        Đối chiếu nguồn [{currentCitation.id}] • {currentCitation.file} (Trang {currentCitation.page})
                      </span>
                      <span
                        style={{
                          fontFamily: 'var(--font-mono)',
                          fontSize: '12px',
                          color: 'var(--success-text)',
                          backgroundColor: 'var(--success-bg)',
                          border: '1px solid var(--success-border)',
                          padding: '2px 8px',
                          borderRadius: '6px'
                        }}
                      >
                        Cosine {currentCitation.score}
                      </span>
                    </div>
                    <p style={{ fontSize: '13.5px', lineHeight: 1.6, color: 'var(--text-muted)', margin: 0 }}>
                      “{currentCitation.excerpt}”
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>

        {/* ═══ SCREEN 3A: HOW 3-STEP WORKFLOW (KWEB TOÁN BẬC THANG & LOBRIX INSPIRED) ═══ */}
        <section id="quy-trinh" className="ts-section">
          <div className="ts-wrap">
            <div style={{ maxWidth: '680px', marginBottom: '40px' }}>
              <div className="ts-eyebrow" style={{ marginBottom: '12px' }}>
                <span>QUY TRÌNH 3 BƯỚC ĐƠN GIẢN</span>
              </div>
              <h2 className="ts-h2">
                Từ file PDF bài giảng{' '}
                <span style={{ color: 'var(--text-muted)' }}>đến tri thức có kiểm chứng.</span>
              </h2>
            </div>

            <div className="how-grid">
              {HOW_STEPS.map((item) => {
                const Icon = item.icon;
                return (
                  <article key={item.step} className="how-card">
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <span className="how-step-badge">{item.step}</span>
                      <Icon size={20} style={{ color: 'var(--text-muted)' }} />
                    </div>
                    <h3 style={{ fontSize: '18px', fontWeight: 600, margin: '4px 0 0', color: 'var(--text-main)' }}>
                      {item.title}
                    </h3>
                    <p style={{ fontSize: '14.5px', lineHeight: 1.65, color: 'var(--text-muted)', margin: 0 }}>
                      {item.desc}
                    </p>
                  </article>
                );
              })}
            </div>
          </div>
        </section>

        {/* ═══ SCREEN 3B: DARK BAND — 3 ROLES & STRATA-INSPIRED VERIFIED METRICS ═══ */}
        <section id="vai-tro" className="ts-section ts-section-dark">
          <div className="ts-wrap">
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
                gap: '48px',
                alignItems: 'start'
              }}
            >
              {/* Left: Interactive Role Switcher */}
              <div>
                <h2 className="ts-h2" style={{ color: '#ffffff', marginBottom: '24px' }}>
                  Ba không gian làm việc.{' '}
                  <span style={{ color: '#a3a3a3' }}>Một nền tảng thống nhất.</span>
                </h2>

                <div
                  role="tablist"
                  aria-label="Chọn vai trò trong SmartStudy AI"
                  style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '28px' }}
                >
                  {(['STUDENT', 'LECTURER', 'ADMIN'] as const).map((key) => {
                    const item = ROLE_TABS[key];
                    const Icon = item.icon;
                    const active = activeRoleTab === key;
                    return (
                      <button
                        key={key}
                        type="button"
                        role="tab"
                        aria-selected={active}
                        onClick={() => setActiveRoleTab(key)}
                        style={{
                          display: 'inline-flex',
                          alignItems: 'center',
                          gap: '7px',
                          height: '42px',
                          padding: '0 14px',
                          borderRadius: '10px',
                          border: active ? '1px solid #ffffff' : '1px solid rgba(255,255,255,0.16)',
                          backgroundColor: active ? '#ffffff' : 'transparent',
                          color: active ? '#111111' : '#e5e5e5',
                          fontFamily: 'var(--font-sans)',
                          fontSize: '14px',
                          fontWeight: 500,
                          whiteSpace: 'nowrap',
                          cursor: 'pointer',
                          transition: 'all 0.15s ease'
                        }}
                      >
                        <Icon size={15} />
                        <span>{item.label}</span>
                      </button>
                    );
                  })}
                </div>

                <h3 style={{ fontSize: '20px', fontWeight: 500, color: '#ffffff', marginBottom: '16px' }}>
                  {currentRole.heading}
                </h3>

                <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '14px' }}>
                  {currentRole.points.map((point, idx) => (
                    <li
                      key={idx}
                      style={{
                        display: 'flex',
                        alignItems: 'flex-start',
                        gap: '12px',
                        fontSize: '15.5px',
                        lineHeight: 1.6,
                        color: '#d4d4d4'
                      }}
                    >
                      <CheckCircle2 size={18} style={{ color: '#4d7cfe', flexShrink: 0, marginTop: '4px' }} />
                      <span>{point}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Right: Verified Benchmark Metrics Grid */}
              <div id="hieu-nang" style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: '16px' }}>
                {[
                  { value: '100%', label: 'Độ phủ truy xuất Recall@4 trên bộ kiểm thử' },
                  { value: '2.2 ms', label: 'Độ trễ tìm kiếm vector trung bình trên ChromaDB' },
                  { value: '0.0%', label: 'Tỷ lệ ảo giác khi bật Guardrail ngưỡng 0.55' },
                  { value: '33/33', label: 'Unit & Integration tests tự động vượt qua' }
                ].map((stat) => (
                  <div
                    key={stat.value}
                    style={{
                      backgroundColor: '#1a1a1a',
                      border: '1px solid rgba(255, 255, 255, 0.12)',
                      borderRadius: '14px',
                      padding: '24px 20px',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '10px'
                    }}
                  >
                    <div
                      style={{
                        fontFamily: 'var(--font-mono)',
                        fontSize: 'clamp(24px, 2.6vw, 34px)',
                        fontWeight: 500,
                        letterSpacing: '-0.03em',
                        color: '#ffffff'
                      }}
                    >
                      {stat.value}
                    </div>
                    <p style={{ fontSize: '14px', lineHeight: 1.5, color: '#a3a3a3', margin: 0 }}>
                      {stat.label}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* ═══ SCREEN 4A: FAQ ACCORDION (TOÁN BẬC THANG INSPIRED) ═══ */}
        <section id="faq" className="ts-section ts-section-surface">
          <div className="ts-wrap" style={{ maxWidth: '880px' }}>
            <div style={{ marginBottom: '32px' }}>
              <div className="ts-eyebrow" style={{ marginBottom: '10px' }}>
                <span>CÂU HỎI THƯỜNG GẶP</span>
              </div>
              <h2 className="ts-h2">Giải đáp nhanh về SmartStudy AI</h2>
            </div>

            <div className="faq-list">
              {FAQ_ITEMS.map((item, idx) => {
                const isOpen = openFaqIndex === idx;
                return (
                  <div key={idx} className={`faq-item ${isOpen ? 'is-open' : ''}`}>
                    <button
                      type="button"
                      className="faq-trigger"
                      aria-expanded={isOpen}
                      onClick={() => setOpenFaqIndex(isOpen ? null : idx)}
                    >
                      <span>{item.q}</span>
                      <ChevronDown size={18} className="faq-chevron" />
                    </button>
                    {isOpen && <div className="faq-panel">{item.a}</div>}
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* ═══ SCREEN 4B: CLOSE STATEMENT & FOOTER ═══ */}
        <footer className="ts-section ts-section-sand" style={{ paddingBottom: '48px' }}>
          <div className="ts-wrap">
            <div
              style={{
                maxWidth: '780px',
                marginBottom: '64px',
                display: 'flex',
                flexDirection: 'column',
                gap: '24px'
              }}
            >
              <h2 className="ts-h2" style={{ color: 'var(--text-main)' }}>
                Bắt đầu học tập trên chính giáo trình môn học của bạn.
              </h2>
              <p className="ts-lead">
                Đăng nhập bằng tài khoản Đại học Duy Tân hoặc dùng nhanh vai trò thử nghiệm Sinh viên, Giảng viên và Quản trị viên ngay trong không gian làm việc.
              </p>
              <div className="ts-btn-row-mobile" style={{ display: 'flex', flexWrap: 'wrap', gap: '12px' }}>
                <button
                  type="button"
                  onClick={onOpenLogin}
                  className="ts-btn ts-btn-primary ts-btn-xl"
                >
                  <span>Vào không gian học tập</span>
                  <ArrowRight size={17} />
                </button>
                <button
                  type="button"
                  onClick={onOpenEnroll}
                  className="ts-btn ts-btn-tonal ts-btn-xl"
                >
                  <Users size={16} />
                  <span>Nhập mã ghi danh lớp</span>
                </button>
              </div>
            </div>

            <div
              style={{
                paddingTop: '28px',
                borderTop: '1px solid var(--border-color)',
                display: 'flex',
                flexWrap: 'wrap',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '16px',
                fontSize: '13.5px',
                color: 'var(--text-muted)'
              }}
            >
              <div style={{ display: 'inline-flex', alignItems: 'center', gap: '10px', color: 'var(--text-main)' }}>
                <BrandMark size={24} />
                <span style={{ fontWeight: 600 }}>SmartStudy AI (SS-APLA)</span>
              </div>

              <div>
                Đồ án Tốt nghiệp Capstone 1 (CMU-SE 450) • Nhóm C1SE.60 • Viện IS Đại học Duy Tân • GVHD: TS. Hong Soon Goo
              </div>
            </div>
          </div>
        </footer>
      </main>
    </div>
  );
};
