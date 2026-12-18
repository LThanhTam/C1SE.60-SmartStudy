import React, { useEffect, useId, useState } from 'react';
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ClipboardCheck,
  FileText,
  GraduationCap,
  MessageSquareText,
  Sliders,
  Upload,
  Users,
  X,
} from 'lucide-react';
import { BrandMark } from './BrandMark';
import '../styles/landing.css';

interface LandingViewProps {
  onOpenLogin: () => void;
  onOpenRegister: () => void;
  onOpenEnroll: () => void;
}

type InfoTabKey = 'about' | 'architecture' | 'features' | 'faq';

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

const CLOUDFRONT_HERO_VIDEO =
  'https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260808_112712_da9d53df-6d27-4b12-bdf6-aa9dc2622bdf.mp4';

const DEMO_SCENARIOS: DemoScenario[] = [
  {
    id: 'guardrail',
    chipLabel: 'Chống ảo giác RAG',
    question: 'Hệ thống xử lý thế nào khi sinh viên hỏi kiến thức không có trong giáo trình?',
    answerParts: [
      {
        text: 'Trước khi tổng hợp câu trả lời, SmartStudy AI truy xuất Top-K = 4 đoạn văn bản có độ tương đồng Cosine ≥ 0.55 từ ChromaDB',
        citationId: 1,
      },
      {
        text: '. Nếu không tìm thấy ngữ cảnh đạt ngưỡng trong các tài liệu môn học đang chọn, cơ chế phòng vệ Guardrail sẽ tự động từ chối suy diễn để đảm bảo 0% ảo giác',
        citationId: 2,
      },
      { text: '.' },
    ],
    citations: [
      {
        id: 1,
        file: 'Chuong3_RAG_Architecture.pdf',
        page: 14,
        score: '0.89',
        excerpt:
          'Hệ thống Grounded RAG truy xuất Top-K = 4 đoạn văn bản có độ tương đồng Cosine >= 0.55 từ ChromaDB trước khi tổng hợp câu trả lời, buộc mọi nhận định đều gắn kèm trích dẫn số trang.',
      },
      {
        id: 2,
        file: 'DeCuong_CMU_SE450.pdf',
        page: 6,
        score: '0.84',
        excerpt:
          'Cơ chế phòng vệ chống ảo giác (Insufficient-Information Guardrail) sẽ tự động từ chối trả lời khi không tìm thấy ngữ cảnh đạt ngưỡng trong giáo trình môn học đã được giảng viên phê duyệt.',
      },
    ],
  },
  {
    id: 'requirements',
    chipLabel: 'Yêu cầu CMU-SE 450',
    question: 'Phân loại Yêu cầu chức năng (FR) và Phi chức năng (NFR) trong tài liệu môn học?',
    answerParts: [
      {
        text: 'Theo Chương 1 giáo trình Kỹ thuật phần mềm, Yêu cầu chức năng (FR) định nghĩa các hành vi cụ thể, dịch vụ và tính năng mà hệ thống phải thực hiện',
        citationId: 1,
      },
      {
        text: '; trong khi Yêu cầu phi chức năng (NFR) xác định các tiêu chuẩn chất lượng như hiệu năng, bảo mật, độ tin cậy và ràng buộc vận hành',
        citationId: 2,
      },
      { text: '.' },
    ],
    citations: [
      {
        id: 1,
        file: 'Software_Engineering_Requirements_CMU.pdf',
        page: 1,
        score: '0.97',
        excerpt:
          'Yêu cầu chức năng (Functional Requirements - FR): Định nghĩa các hành vi cụ thể, dịch vụ và chức năng mà hệ thống phần mềm phải cung cấp cho người dùng.',
      },
      {
        id: 2,
        file: 'Software_Engineering_Requirements_CMU.pdf',
        page: 2,
        score: '0.91',
        excerpt:
          'Yêu cầu phi chức năng (Non-Functional Requirements - NFR): Xác định các tiêu chuẩn chất lượng (hiệu năng, bảo mật, khả năng mở rộng) và ràng buộc hệ thống.',
      },
    ],
  },
  {
    id: 'out_of_scope',
    chipLabel: 'Câu hỏi ngoài giáo trình',
    question: 'Giá cổ phiếu công nghệ hôm nay tăng hay giảm bao nhiêu phần trăm?',
    isGuardrail: true,
    answerParts: [
      {
        text: 'Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này. Vui lòng đặt câu hỏi liên quan đến 3 tài liệu bài giảng môn CMU-SE 450 bạn đã chọn hoặc tải thêm giáo trình phù hợp.',
      },
    ],
    citations: [],
  },
];

const HOW_STEPS = [
  {
    step: '01',
    icon: Upload,
    title: 'Ghi danh lớp & tải tài liệu PDF',
    desc: 'Giảng viên tải slide bài giảng theo môn học, hoặc sinh viên nhập mã lớp (ví dụ SS450A) để mở ngay kho giáo trình đã lập chỉ mục.',
  },
  {
    step: '02',
    icon: MessageSquareText,
    title: 'Tick chọn nguồn & hỏi đáp RAG',
    desc: 'Chọn đúng tập tài liệu cần tra cứu ở Bảng Nguồn. SmartStudy AI trả lời dạng streaming kèm trích dẫn [1], [2] đối chiếu thẳng số trang gốc.',
  },
  {
    step: '03',
    icon: ClipboardCheck,
    title: 'Sinh Quiz ôn tập & lấp lỗ hổng',
    desc: 'Tạo đề trắc nghiệm tự động từ chính slide vừa học, chấm điểm tức thì, thống kê chủ đề yếu và nối lại khung chat để ôn sâu.',
  },
];

const ROLE_TABS = {
  STUDENT: {
    label: 'Sinh viên',
    icon: GraduationCap,
    heading: 'Hỏi đáp bám sát bài giảng và tự ôn tập trắc nghiệm',
    points: [
      'Hỏi đáp trực tiếp trên giáo trình PDF của từng môn học với trích dẫn [1], [2] bấm mở xem ngay trang gốc.',
      'Tạo bài luyện tập trắc nghiệm từ tài liệu môn học, chấm điểm tự động và giải thích chi tiết từng đáp án.',
      'Theo dõi tiến độ học tập, phát hiện lỗ hổng kiến thức và hỏi lại trợ lý AI ngay từ câu làm sai.',
    ],
  },
  LECTURER: {
    label: 'Giảng viên',
    icon: BookOpen,
    heading: 'Kiểm soát tri thức lớp học và sinh ngân hàng đề thi',
    points: [
      'Tải lên slide, đề cương PDF theo từng phân vùng môn học; hệ thống tự tách đoạn và lập chỉ mục vector.',
      'Sinh bộ đề trắc nghiệm chuẩn hóa từ chính tài liệu giảng dạy, duyệt và phát hành cho sinh viên trong lớp.',
      'Quản lý danh sách sinh viên ghi danh bằng mã lớp và xem thống kê mức độ hiểu bài của cả lớp.',
    ],
  },
  ADMIN: {
    label: 'Quản trị viên',
    icon: Sliders,
    heading: 'Phân quyền RBAC toàn hệ thống và giám sát hiệu năng',
    points: [
      'Quản lý tài khoản, kích hoạt hoặc phân quyền Sinh viên, Giảng viên và Quản trị viên tập trung.',
      'Chạy kiểm thử Benchmark RAG đo lường Recall@4, độ trễ truy vấn vector và tỷ lệ kích hoạt Guardrail.',
      'Giám sát kho giáo trình toàn trường và kiểm định chất lượng hệ thống theo tiêu chuẩn ISO-9126.',
    ],
  },
} as const;

const FAQ_ITEMS = [
  {
    q: 'SmartStudy AI khác gì so với ChatGPT thông thường?',
    a: 'Thay vì trả lời từ tri thức chung dễ bịa thông tin, SmartStudy AI chỉ truy xuất từ chính các file PDF bài giảng bạn tick chọn trong môn học (Grounded RAG), luôn đính kèm số trang gốc và chủ động từ chối trả lời khi vượt ngoài tài liệu.',
  },
  {
    q: 'Tài liệu PDF giữa các môn học có bị lẫn vào nhau không?',
    a: 'Không. Mỗi môn học được cô lập bằng một phân vùng vector (CourseScopedRetriever) riêng trên ChromaDB. Khi bạn đang ở môn CMU-SE 450, trợ lý chỉ tìm kiếm trong tập nguồn bạn chọn của môn đó.',
  },
  {
    q: 'Cơ chế chống ảo giác (Guardrail) hoạt động dựa trên ngưỡng nào?',
    a: 'Hệ thống kiểm tra điểm tương đồng Cosine của Top-K = 4 đoạn văn bản truy xuất được. Nếu không có đoạn nào đạt ngưỡng Cosine ≥ 0.55, Guardrail lập tức kích hoạt và thông báo không đủ dữ kiện trong giáo trình.',
  },
  {
    q: 'Sinh viên tham gia lớp học của giảng viên bằng cách nào?',
    a: 'Sau khi đăng nhập, bạn bấm nút "Ghi danh" và nhập mã lớp do giảng viên cung cấp (ví dụ mã mẫu SS450A cho môn CMU-SE 450) để truy cập ngay toàn bộ tài liệu và đề ôn tập của lớp.',
  },
  {
    q: 'Hệ thống có hỗ trợ chạy nội bộ mà không phụ thuộc LLM bên ngoài không?',
    a: 'Có. Hệ thống hỗ trợ embedding cục bộ (Sentence-Transformers) kết hợp ChromaDB phân vùng theo lớp học và đầy đủ các màn hình đánh giá Benchmark hiệu năng.',
  },
];

export const LandingView: React.FC<LandingViewProps> = ({
  onOpenLogin,
  onOpenRegister,
  onOpenEnroll,
}) => {
  const [menuOpen, setMenuOpen] = useState(false);
  const [activeInfoTab, setActiveInfoTab] = useState<InfoTabKey | null>(null);
  const [activeScenarioId, setActiveScenarioId] = useState<string>('guardrail');
  const [activeCitationId, setActiveCitationId] = useState<number>(1);
  const [activeRoleTab, setActiveRoleTab] = useState<'STUDENT' | 'LECTURER' | 'ADMIN'>('STUDENT');
  const [openFaqIndex, setOpenFaqIndex] = useState<number | null>(0);

  const rawMaskId = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const lg1MaskId = `ss-lg1-mask-${rawMaskId}`;
  const lg2MaskId = `ss-lg2-mask-${rawMaskId}`;

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setMenuOpen(false);
        setActiveInfoTab(null);
      }
    };

    const handleResize = () => {
      if (window.innerHeight > 0 && window.innerWidth / window.innerHeight > 1.1) {
        setMenuOpen(false);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    window.addEventListener('resize', handleResize);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      window.removeEventListener('resize', handleResize);
    };
  }, []);

  const openInfoModal = (tab: InfoTabKey) => {
    setMenuOpen(false);
    setActiveInfoTab(tab);
  };

  const handleMenuEnroll = () => {
    setMenuOpen(false);
    onOpenEnroll();
  };

  const handleMenuLogin = () => {
    setMenuOpen(false);
    onOpenLogin();
  };

  const currentScenario =
    DEMO_SCENARIOS.find((s) => s.id === activeScenarioId) || DEMO_SCENARIOS[0];
  const currentCitation =
    currentScenario.citations.find((c) => c.id === activeCitationId) ||
    currentScenario.citations[0] ||
    null;
  const currentRole = ROLE_TABS[activeRoleTab];

  return (
    <>
      <div className={`ss-stage ${menuOpen ? 'is-open' : ''}`}>
        {/* Full-bleed Looping Video Plate + Measured Edge/Bottom Fades */}
        <div className="plate" aria-hidden="true">
          <video
            className="plate-video"
            autoPlay
            muted
            loop
            playsInline
            preload="auto"
            aria-hidden="true"
          >
            <source src={CLOUDFRONT_HERO_VIDEO} type="video/mp4" />
          </video>
        </div>

        {/* Single-Viewport Header Bar */}
        <header className="topbar">
          <a href="#top" className="brand" aria-label="SmartStudy AI Trang chủ">
            <BrandMark className="brand-svg" />
            <span className="brand-word">SmartStudy</span>
          </a>

          <nav className="links" aria-label="Điều hướng chính">
            <button type="button" onClick={() => openInfoModal('about')}>
              Giới thiệu
            </button>
            <button type="button" onClick={() => openInfoModal('features')}>
              Tính năng
            </button>
            <button type="button" onClick={() => openInfoModal('faq')}>
              FAQ
            </button>
            <button type="button" onClick={onOpenEnroll}>
              Ghi danh
            </button>
          </nav>

          <button type="button" className="pill pill-nav" onClick={onOpenLogin}>
            <span>Đăng nhập</span>
          </button>

          <button
            type="button"
            id="burger"
            className="burger"
            aria-expanded={menuOpen}
            aria-controls="menu"
            aria-label={menuOpen ? 'Đóng menu' : 'Mở menu'}
            onClick={() => setMenuOpen((prev) => !prev)}
          >
            <i />
            <i />
          </button>
        </header>

        {/* Mobile Portrait Overlay Menu */}
        <nav id="menu" className="menu" aria-hidden={!menuOpen}>
          <div className="menu-inner">
            <p className="menu-eyebrow">Menu</p>
            <ul className="menu-list">
              <li>
                <button type="button" className="menu-link" onClick={() => openInfoModal('about')}>
                  Giới thiệu
                </button>
              </li>
              <li>
                <button type="button" className="menu-link" onClick={() => openInfoModal('features')}>
                  Tính năng
                </button>
              </li>
              <li>
                <button type="button" className="menu-link" onClick={() => openInfoModal('faq')}>
                  FAQ
                </button>
              </li>
              <li>
                <button type="button" className="menu-link" onClick={handleMenuEnroll}>
                  Ghi danh
                </button>
              </li>
            </ul>
            <div className="menu-foot">
              <button type="button" className="pill" onClick={handleMenuLogin}>
                <span>Bắt đầu ngay</span>
              </button>
              <button
                type="button"
                className="menu-ghost"
                onClick={() => openInfoModal('architecture')}
              >
                Xem kiến trúc RAG
              </button>
            </div>
          </div>
        </nav>

        {/* Left Hero Typography Column */}
        <main className="hero">
          <h1 className="headline">
            <span>Tầng Tri Thức</span> <span>Chuẩn Giáo Trình</span>
          </h1>
          <p className="sub">
            <span>Nền tảng Grounded RAG giúp bạn học tập từ giáo trình,</span>{' '}
            <span>trích dẫn số trang PDF và ôn tập không ảo giác.</span>
          </p>
          <div className="actions">
            <button type="button" className="pill pill-cta" onClick={onOpenLogin}>
              <span>Bắt đầu ngay</span>
            </button>
            <button
              type="button"
              className="ghost"
              onClick={() => openInfoModal('architecture')}
            >
              Xem kiến trúc RAG
            </button>
          </div>
        </main>

        {/* Bottom Technology & Academic Strip */}
        <div className="logos" aria-label="Nền tảng công nghệ và học thuật">
          <div className="lg lg1">
            <svg viewBox="0 0 30 31" fill="none" aria-hidden="true">
              <defs>
                <mask id={lg1MaskId}>
                  <rect width="30" height="31" fill="#ffffff" />
                  <circle cx="19.5" cy="10.5" r="5.1" fill="#000000" />
                </mask>
              </defs>
              <rect
                x="2"
                y="2.5"
                width="26"
                height="26"
                rx="5.5"
                fill="currentColor"
                mask={`url(#${lg1MaskId})`}
              />
              <circle cx="19.5" cy="10.5" r="2.7" fill="currentColor" />
            </svg>
            <span className="word">cmu-se 450</span>
          </div>

          <div className="lg lg2">
            <svg viewBox="0 0 25 30" fill="none" aria-hidden="true">
              <defs>
                <mask id={lg2MaskId}>
                  <rect width="25" height="30" fill="#000000" />
                  <circle cx="13.5" cy="15" r="10.5" fill="#ffffff" />
                  <path
                    d="M13.5 4.5 A5.25 5.25 0 0 1 13.5 15 A5.25 5.25 0 0 0 13.5 25.5 L25 25.5 L25 4.5 Z"
                    fill="#000000"
                  />
                  <circle cx="13.5" cy="20.25" r="2.1" fill="#ffffff" />
                </mask>
              </defs>
              <rect x="0.5" y="2.5" width="4.5" height="25" rx="2.25" fill="currentColor" />
              <circle cx="13.5" cy="15" r="10.5" fill="currentColor" mask={`url(#${lg2MaskId})`} />
              <circle cx="13.5" cy="9.75" r="2.1" fill="currentColor" />
            </svg>
            <span className="word">
              chromadb
              <span className="dot" />
            </span>
          </div>

          <div className="lg lg3">
            <svg viewBox="0 0 28 28" fill="none" aria-hidden="true">
              <circle cx="14" cy="14" r="12.35" stroke="currentColor" strokeWidth="3.1" />
              <path
                d="M5.5 17.5 C9.5 10.5, 16.5 10.5, 22.5 16.5"
                stroke="currentColor"
                strokeWidth="2.8"
                strokeLinecap="round"
              />
              <path
                d="M8 22 C11.5 16.5, 17 16.5, 20.5 21"
                stroke="currentColor"
                strokeWidth="2.6"
                strokeLinecap="round"
              />
            </svg>
            <span className="word">grounded</span>
          </div>

          <div className="lg lg4">
            <svg viewBox="0 0 28 25.5" fill="none" aria-hidden="true">
              <path
                d="M2 12 C5.5 4.5, 10.5 4.5, 14 10.5 C17.5 16.5, 22.5 16.5, 26 9.5 L26 14 C22.5 19.5, 17.5 19.5, 14 14 C10.5 8.5, 5.5 8.5, 2 14.5 Z"
                fill="currentColor"
              />
              <path
                d="M2 17.5 C6 13.5, 10.5 13.5, 14 17.5 C17.5 21.5, 22 21.5, 26 17.5"
                stroke="currentColor"
                strokeWidth="3.05"
                strokeLinecap="round"
              />
              <path
                d="M3.5 23 C7.2 19.8, 10.8 19.8, 14 22.6 C17.2 25.4, 21 25.2, 24.5 22.4"
                stroke="currentColor"
                strokeWidth="3.05"
                strokeLinecap="round"
              />
            </svg>
            <span className="word">duytan.edu</span>
          </div>
        </div>
      </div>

      {/* Minimal #050505 Info Overlay Modal (Nav & View Architecture) */}
      {activeInfoTab && (
        <div
          className="ss-info-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) setActiveInfoTab(null);
          }}
          role="dialog"
          aria-modal="true"
          aria-label="Thông tin hệ thống SmartStudy AI"
        >
          <div className="ss-info-modal">
            <div className="ss-info-header">
              <div className="ss-info-tabs" role="tablist" aria-label="Danh mục thông tin">
                {(
                  [
                    { id: 'about', label: 'Giới thiệu' },
                    { id: 'architecture', label: 'Kiến trúc RAG' },
                    { id: 'features', label: 'Tính năng' },
                    { id: 'faq', label: 'FAQ' },
                  ] as const
                ).map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    role="tab"
                    aria-selected={activeInfoTab === tab.id}
                    className={`ss-info-tab ${activeInfoTab === tab.id ? 'is-active' : ''}`}
                    onClick={() => setActiveInfoTab(tab.id)}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              <button
                type="button"
                className="ss-info-close"
                onClick={() => setActiveInfoTab(null)}
                aria-label="Đóng cửa sổ thông tin"
              >
                <X size={16} />
              </button>
            </div>

            <div className="ss-info-body">
              {activeInfoTab === 'about' && (
                <>
                  <div>
                    <p
                      style={{
                        fontFamily: 'var(--font-mono)',
                        fontSize: '12px',
                        color: '#a7a6a6',
                        marginBottom: '6px',
                      }}
                    >
                      CMU-SE 450 • CAPSTONE PROJECT 1 • NHÓM C1SE.60 • ĐẠI HỌC DUY TÂN
                    </p>
                    <h2 style={{ fontSize: '24px', fontWeight: 500, margin: '0 0 10px 0' }}>
                      SmartStudy AI — Trợ lý Học tập Grounded RAG
                    </h2>
                    <p style={{ fontSize: '14.5px', lineHeight: 1.65, color: '#a7a6a6', margin: 0 }}>
                      Hệ thống biến giáo trình và slide PDF bài giảng thành không gian hỏi đáp có
                      kiểm chứng theo từng phân vùng môn học. Mọi câu trả lời đều gắn trích dẫn số
                      trang PDF và kích hoạt lớp phòng vệ Guardrail khi dữ kiện nằm ngoài tài liệu.
                    </p>
                  </div>

                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))',
                      gap: '12px',
                    }}
                  >
                    {[
                      { value: '100%', label: 'Độ phủ truy xuất Recall@4' },
                      { value: '2.2 ms', label: 'Độ trễ tìm kiếm ChromaDB' },
                      { value: '0.0%', label: 'Tỷ lệ ảo giác ngoài nguồn' },
                      { value: '62+', label: 'Kiểm thử Frontend tự động' },
                    ].map((stat) => (
                      <div key={stat.value} className="ss-info-panel">
                        <div
                          style={{
                            fontFamily: 'var(--font-mono)',
                            fontSize: '24px',
                            fontWeight: 600,
                            color: '#fafafa',
                            marginBottom: '6px',
                          }}
                        >
                          {stat.value}
                        </div>
                        <div style={{ fontSize: '12.5px', lineHeight: 1.45, color: '#a7a6a6' }}>
                          {stat.label}
                        </div>
                      </div>
                    ))}
                  </div>
                </>
              )}

              {activeInfoTab === 'architecture' && (
                <>
                  <div>
                    <h2 style={{ fontSize: '20px', fontWeight: 500, margin: '0 0 8px 0' }}>
                      Luồng xử lý Grounded RAG & Kiểm chứng trích dẫn
                    </h2>
                    <p style={{ fontSize: '14px', color: '#a7a6a6', margin: 0 }}>
                      Chọn một kịch bản mẫu bên dưới để quan sát cách SmartStudy AI truy xuất Top-K =
                      4 đoạn văn bản (Cosine ≥ 0.55) hoặc từ chối suy diễn ngoài giáo trình.
                    </p>
                  </div>

                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                    {DEMO_SCENARIOS.map((sc) => (
                      <button
                        key={sc.id}
                        type="button"
                        className={`ss-info-tab ${activeScenarioId === sc.id ? 'is-active' : ''}`}
                        onClick={() => {
                          setActiveScenarioId(sc.id);
                          setActiveCitationId(1);
                        }}
                      >
                        {sc.chipLabel}
                      </button>
                    ))}
                  </div>

                  <div className="ss-info-panel" style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
                    <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                      <div
                        style={{
                          background: '#ffffff',
                          color: '#050505',
                          padding: '10px 14px',
                          borderRadius: '14px',
                          fontSize: '13.5px',
                          fontWeight: 500,
                          maxWidth: '85%',
                        }}
                      >
                        {currentScenario.question}
                      </div>
                    </div>

                    <div
                      style={{
                        borderRadius: '12px',
                        padding: '14px 16px',
                        border: `1px solid ${
                          currentScenario.isGuardrail
                            ? 'rgba(245, 158, 11, 0.35)'
                            : 'rgba(255, 255, 255, 0.12)'
                        }`,
                        background: currentScenario.isGuardrail
                          ? 'rgba(245, 158, 11, 0.09)'
                          : '#080808',
                        color: currentScenario.isGuardrail ? '#fcd34d' : '#fafafa',
                        fontSize: '14px',
                        lineHeight: 1.65,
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
                            fontWeight: 600,
                            marginBottom: '6px',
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
                                  style={{
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    minWidth: '22px',
                                    height: '20px',
                                    padding: '0 6px',
                                    borderRadius: '999px',
                                    border:
                                      activeCitationId === part.citationId
                                        ? '1px solid #ffffff'
                                        : '1px solid rgba(255,255,255,0.24)',
                                    background:
                                      activeCitationId === part.citationId
                                        ? '#ffffff'
                                        : 'rgba(255,255,255,0.08)',
                                    color:
                                      activeCitationId === part.citationId ? '#050505' : '#fafafa',
                                    fontFamily: 'var(--font-mono)',
                                    fontSize: '11px',
                                    fontWeight: 600,
                                    cursor: 'pointer',
                                  }}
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
                          {currentScenario.citations.map((c) => (
                            <button
                              key={c.id}
                              type="button"
                              onClick={() => setActiveCitationId(c.id)}
                              className="ss-info-tab"
                              style={{
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: '6px',
                                fontFamily: 'var(--font-mono)',
                                fontSize: '11.5px',
                                background:
                                  activeCitationId === c.id ? '#ffffff' : 'rgba(255,255,255,0.05)',
                                color: activeCitationId === c.id ? '#050505' : '#fafafa',
                              }}
                            >
                              <FileText size={12} />
                              <span>
                                [{c.id}] {c.file} • Trang {c.page}
                              </span>
                            </button>
                          ))}
                        </div>
                      )}
                    </div>

                    {currentCitation && (
                      <div
                        style={{
                          borderRadius: '10px',
                          border: '1px solid rgba(255,255,255,0.1)',
                          background: '#050505',
                          padding: '12px 14px',
                        }}
                      >
                        <div
                          style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            gap: '8px',
                            marginBottom: '6px',
                            fontFamily: 'var(--font-mono)',
                            fontSize: '12px',
                          }}
                        >
                          <span style={{ color: '#fafafa' }}>
                            Nguồn [{currentCitation.id}] • {currentCitation.file} (Trang{' '}
                            {currentCitation.page})
                          </span>
                          <span style={{ color: '#6ee7b7' }}>Cosine {currentCitation.score}</span>
                        </div>
                        <p style={{ margin: 0, fontSize: '13px', lineHeight: 1.55, color: '#a7a6a6' }}>
                          “{currentCitation.excerpt}”
                        </p>
                      </div>
                    )}
                  </div>
                </>
              )}

              {activeInfoTab === 'features' && (
                <>
                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
                      gap: '12px',
                    }}
                  >
                    {HOW_STEPS.map((item) => {
                      const Icon = item.icon;
                      return (
                        <div key={item.step} className="ss-info-panel">
                          <div
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'space-between',
                              marginBottom: '10px',
                            }}
                          >
                            <span
                              style={{
                                fontFamily: 'var(--font-mono)',
                                fontSize: '12px',
                                fontWeight: 700,
                                color: '#fafafa',
                                padding: '3px 8px',
                                borderRadius: '6px',
                                background: 'rgba(255,255,255,0.08)',
                              }}
                            >
                              {item.step}
                            </span>
                            <Icon size={17} style={{ color: '#a7a6a6' }} />
                          </div>
                          <h3 style={{ fontSize: '15px', fontWeight: 600, margin: '0 0 6px 0' }}>
                            {item.title}
                          </h3>
                          <p style={{ fontSize: '13px', lineHeight: 1.55, color: '#a7a6a6', margin: 0 }}>
                            {item.desc}
                          </p>
                        </div>
                      );
                    })}
                  </div>

                  <div className="ss-info-panel">
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '14px' }}>
                      {(['STUDENT', 'LECTURER', 'ADMIN'] as const).map((key) => {
                        const roleInfo = ROLE_TABS[key];
                        const RoleIcon = roleInfo.icon;
                        const active = activeRoleTab === key;
                        return (
                          <button
                            key={key}
                            type="button"
                            className={`ss-info-tab ${active ? 'is-active' : ''}`}
                            style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}
                            onClick={() => setActiveRoleTab(key)}
                          >
                            <RoleIcon size={14} />
                            <span>{roleInfo.label}</span>
                          </button>
                        );
                      })}
                    </div>

                    <h3 style={{ fontSize: '16px', fontWeight: 600, margin: '0 0 10px 0' }}>
                      {currentRole.heading}
                    </h3>
                    <ul
                      style={{
                        listStyle: 'none',
                        padding: 0,
                        margin: 0,
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '8px',
                      }}
                    >
                      {currentRole.points.map((pt, i) => (
                        <li
                          key={i}
                          style={{
                            display: 'flex',
                            alignItems: 'flex-start',
                            gap: '10px',
                            fontSize: '13.5px',
                            lineHeight: 1.55,
                            color: '#a7a6a6',
                          }}
                        >
                          <CheckCircle2
                            size={15}
                            style={{ color: '#fafafa', flexShrink: 0, marginTop: '3px' }}
                          />
                          <span>{pt}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </>
              )}

              {activeInfoTab === 'faq' && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                  {FAQ_ITEMS.map((item, idx) => {
                    const isOpen = openFaqIndex === idx;
                    return (
                      <div key={idx} className="ss-info-panel" style={{ padding: '0' }}>
                        <button
                          type="button"
                          onClick={() => setOpenFaqIndex(isOpen ? null : idx)}
                          aria-expanded={isOpen}
                          style={{
                            width: '100%',
                            padding: '15px 18px',
                            background: 'none',
                            border: 'none',
                            color: '#fafafa',
                            fontFamily: 'inherit',
                            fontSize: '14.5px',
                            fontWeight: 500,
                            textAlign: 'left',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            gap: '12px',
                            cursor: 'pointer',
                          }}
                        >
                          <span>{item.q}</span>
                          <ChevronDown
                            size={16}
                            style={{
                              flexShrink: 0,
                              color: '#a7a6a6',
                              transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)',
                              transition: 'transform 0.2s ease',
                            }}
                          />
                        </button>
                        {isOpen && (
                          <div
                            style={{
                              padding: '0 18px 16px',
                              fontSize: '13.5px',
                              lineHeight: 1.6,
                              color: '#a7a6a6',
                            }}
                          >
                            {item.a}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="ss-info-footer">
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                <button
                  type="button"
                  className="ss-info-pill-btn"
                  onClick={() => {
                    setActiveInfoTab(null);
                    onOpenLogin();
                  }}
                >
                  Bắt đầu ngay
                </button>
                <button
                  type="button"
                  className="ss-info-ghost-btn"
                  onClick={() => {
                    setActiveInfoTab(null);
                    onOpenRegister();
                  }}
                >
                  Đăng ký tài khoản
                </button>
              </div>
              <button
                type="button"
                className="ss-info-ghost-btn"
                onClick={() => {
                  setActiveInfoTab(null);
                  onOpenEnroll();
                }}
              >
                <Users size={14} />
                <span>Ghi danh mã lớp</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
