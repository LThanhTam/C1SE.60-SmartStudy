import os
import datetime
import openpyxl

template_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\CAPSTONE_TEMPLATE_2026\PRODUCT - SPRINT BACKLOG_TEMPLATE\Product-and-Sprint-backlog-template.xlsx"
output_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx"

wb = openpyxl.load_workbook(template_path)

# 1. Update Sheet: Main
ws_main = wb["Main"]
ws_main["C7"] = "SmartStudy AI - AI-Powered Learning Assistant"
ws_main["C8"] = "v1.0 (MVP)"
ws_main["C10"] = "C1SE.60"
ws_main["F10"] = "Dr. Hong Soon Goo (Faculty Mentor)"
ws_main["C11"] = "Le Thanh Tam"
ws_main["F11"] = "Students, Lecturers (Duy Tan University / CMU-SE)"
ws_main["C12"] = "Le Thanh Tam (Leader, Backend & AI Dev)"
ws_main["C13"] = "Le Van Nghia (Backend Developer)"
ws_main["C14"] = "Le Thi Diem Trinh (Frontend Developer & UI Designer)"
ws_main["C15"] = "Le Thi Thanh Nguyet (Frontend Developer & Tester)"
ws_main["C16"] = "Kieu Minh Thu (Frontend Developer & Tester)"

# Project 1 info
ws_main["C23"] = "SmartStudy AI - Capstone 1 Release"
ws_main["D23"] = datetime.date(2026, 8, 25)
ws_main["E23"] = datetime.date(2026, 12, 5)
ws_main["F23"] = "In Progress"

# Sprint Plan rows (Rows 23 to 30 for Sprints 1 to 8)
sprints_data = [
    (1, datetime.date(2026, 8, 25), datetime.date(2026, 9, 7), "Complete", 200, 196, "Sprint 1: RAG Pilot - Core Feasibility"),
    (2, datetime.date(2026, 9, 8), datetime.date(2026, 9, 21), "Complete", 200, 202, "Sprint 2: RAG Retrieval, Citation & Evaluation"),
    (3, datetime.date(2026, 9, 22), datetime.date(2026, 10, 5), "In Progress", 200, 185, "Sprint 3: Core System & Authentication"),
    (4, datetime.date(2026, 10, 6), datetime.date(2026, 10, 19), "Planned", 200, None, "Sprint 4: Course & Document Management"),
    (5, datetime.date(2026, 10, 20), datetime.date(2026, 11, 2), "Planned", 200, None, "Sprint 5: RAG Integration & AI Chat"),
    (6, datetime.date(2026, 11, 3), datetime.date(2026, 11, 16), "Planned", 200, None, "Sprint 6: Quiz & Learning Support Features"),
    (7, datetime.date(2026, 11, 17), datetime.date(2026, 11, 30), "Planned", 200, None, "Sprint 7: Testing, RAG Improvement & Administration"),
    (8, datetime.date(2026, 12, 1), datetime.date(2026, 12, 5), "Planned", 100, None, "Sprint 8: Final Evaluation, Deployment & Submission"),
]

for idx, sp in enumerate(sprints_data):
    row = 23 + idx
    ws_main.cell(row, 9, str(sp[0])) # Sprint
    ws_main.cell(row, 10, sp[1])     # Start
    ws_main.cell(row, 11, sp[2])     # End
    ws_main.cell(row, 12, sp[3])     # Status
    ws_main.cell(row, 13, sp[4])     # Planned
    ws_main.cell(row, 14, sp[5])     # Delivered
    ws_main.cell(row, 15, sp[6])     # Remarks

# 2. Update Sheet: Product Backlog
ws_pb = wb["Product Backlog"]

# Clear existing sample rows from 8 to 35
for r in range(8, 35):
    for c in range(2, 18):
        ws_pb.cell(r, c).value = None

backlog_items = [
    {
        "id": "PB01", "heading": "User Registration, Login & RBAC", "role": "Student / Lecturer / Admin",
        "want": "Register, log in securely with email/password and have role-based permissions",
        "so_that": "I can access course features corresponding to my authorized role (Student, Lecturer, or Admin)",
        "ac": "- User registers with valid email and password (min 8 chars, 1 uppercase, 1 special char, 1 number).\n- JWT token issued upon successful authentication with expiration time (24h).\n- Password securely hashed with bcrypt.\n- RBAC middleware verifies user role on each protected API endpoint.",
        "remarks": "FR01, NFR01, NFR02", "priority": 3, "status": "In Progress", "type": "Functional",
        "project_id": 1, "sprint": 3, "estimate": 70, "effort": 65, "owner": "Nghia, Trinh"
    },
    {
        "id": "PB02", "heading": "Admin User & Role Management", "role": "Administrator",
        "want": "View, activate/deactivate user accounts and reassign system roles",
        "so_that": "I can control platform access, supervise academic integrity, and maintain user accounts",
        "ac": "- Admin dashboard lists all registered users with filter by role and search by name/email.\n- Admin can change user role between Student and Lecturer.\n- Admin can activate/suspend user accounts with audit log entry.",
        "remarks": "FR02", "priority": 2, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 3, "estimate": 40, "effort": None, "owner": "Nghia"
    },
    {
        "id": "PB03", "heading": "Course Creation & Management", "role": "Lecturer",
        "want": "Create new courses, edit course details, and manage student enrollments",
        "so_that": "I can organize learning materials according to specific curriculum subjects",
        "ac": "- Lecturer can create course with title, course code, description, and semester.\n- Course code must be unique.\n- Lecturer can generate enrollment code or invite students by email.\n- Lecturer can archive or delete course (with confirmation).",
        "remarks": "FR03", "priority": 3, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 4, "estimate": 60, "effort": None, "owner": "Nghia, Trinh"
    },
    {
        "id": "PB04", "heading": "Course Enrollment & Document Viewer", "role": "Student",
        "want": "Enroll in courses using course code and browse course syllabus/documents",
        "so_that": "I can access learning materials uploaded by my lecturers for that course",
        "ac": "- Student enters valid course code to join course immediately.\n- Student dashboard displays all enrolled courses with recent activity.\n- In-browser document viewer displays uploaded PDF materials with page navigation.",
        "remarks": "FR04, NFR03", "priority": 3, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 4, "estimate": 50, "effort": None, "owner": "Trinh, Nguyet"
    },
    {
        "id": "PB05", "heading": "Course Document Upload & Management", "role": "Lecturer",
        "want": "Upload PDF course materials (slides, textbooks, notes) and manage document status",
        "so_that": "The system can ingest, process, and make them available for RAG Q&A",
        "ac": "- Supports PDF file upload up to 50MB per file.\n- Validates PDF MIME type, structure, and text layer availability.\n- Shows document processing status: Uploaded, Extracting, Indexing, Ready, Failed.\n- Deleting document triggers cleanup in PostgreSQL and vector storage.",
        "remarks": "FR05, NFR05", "priority": 3, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 4, "estimate": 65, "effort": None, "owner": "Tam, Nghia"
    },
    {
        "id": "PB06", "heading": "PDF Text Extraction & Page Tracking", "role": "System / AI Subsystem",
        "want": "Extract cleaned text from uploaded PDFs while preserving exact page number metadata",
        "so_that": "Retrieved chunks can be traced back to exact pages in the original documents",
        "ac": "- Uses pypdf / pdfplumber for reliable text extraction.\n- Strips headers/footers, excess whitespace, and control characters.\n- Maps extracted text directly to source PDF filename and page number.\n- Returns structured error state when document is scanned image (requires OCR).",
        "remarks": "FR06, NFR05, NFR07", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 1, "estimate": 50, "effort": 48, "owner": "Tam"
    },
    {
        "id": "PB07", "heading": "Document Chunking Strategy & Metadata", "role": "System / AI Subsystem",
        "want": "Split extracted text into semantically cohesive chunks with configurable size and overlap",
        "so_that": "Embeddings represent focused semantic units without losing contextual continuity",
        "ac": "- Implements Recursive Character Text Splitter with chunk_size=500-1000 chars, chunk_overlap=100-200 chars.\n- Each chunk contains rich metadata: chunk_id, course_id, doc_id, doc_name, page_number, token_count.\n- Chunk boundaries respect sentence/paragraph breaks where possible.",
        "remarks": "FR07", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 1, "estimate": 45, "effort": 42, "owner": "Tam"
    },
    {
        "id": "PB08", "heading": "Embedding Generation Integration", "role": "System / AI Subsystem",
        "want": "Generate dense vector representations for text chunks and student queries",
        "so_that": "Semantic similarity can be computed accurately across high-dimensional space",
        "ac": "- Integrates OpenAI text-embedding-3-small or Gemini text-embedding-004.\n- Implements batch embedding generation with rate limiting and exponential backoff.\n- Validates embedding dimension consistency (e.g., 1536 or 768 dims).\n- Cache or store generated vectors with hash checks to prevent duplicate API calls.",
        "remarks": "FR08", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 1, "estimate": 40, "effort": 42, "owner": "Tam, Nghia"
    },
    {
        "id": "PB09", "heading": "Vector Indexing & Storage Management", "role": "System / AI Subsystem",
        "want": "Store chunk vectors and metadata in vector DB with course-level partition/filtering",
        "so_that": "Fast cosine similarity retrieval can be performed strictly within course boundary",
        "ac": "- Integrates ChromaDB or PostgreSQL + pgvector (HNSW / IVFFlat index).\n- Indexing includes metadata filters: course_id, doc_id, page_number.\n- Supports CRUD operations: add chunks, delete by doc_id, update upon re-upload.\n- Query latency < 200ms for collections up to 50,000 vectors.",
        "remarks": "FR09, NFR04, NFR10", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 1, "estimate": 50, "effort": 52, "owner": "Tam, Nghia"
    },
    {
        "id": "PB10", "heading": "Student AI Chat Interface", "role": "Student",
        "want": "Interactive chat interface to ask questions about course materials with real-time response",
        "so_that": "I can easily converse with the AI tutor and clarify academic concepts",
        "ac": "- Clean, responsive chat window with markdown rendering, code block highlighting, and math formulas ($...$).\n- Course selector allows asking questions scoped to specific enrolled course.\n- Loading indicator / streaming response while waiting for LLM completion.\n- Message input supports keyboard shortcuts (Enter to send, Shift+Enter for new line).",
        "remarks": "FR10, NFR03", "priority": 3, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 5, "estimate": 70, "effort": None, "owner": "Trinh, Nguyet, Thu"
    },
    {
        "id": "PB11", "heading": "Course-scoped Top-K Retrieval & Filtering", "role": "System / AI Subsystem",
        "want": "Retrieve Top-K (3-5) most relevant document chunks based on semantic similarity",
        "so_that": "The LLM receives strictly relevant course context for question answering",
        "ac": "- Computes cosine similarity between user query vector and course chunk vectors.\n- Strict course_id filtering prevents cross-course data leakage (NFR02).\n- Configurable similarity threshold (e.g. cosine score > 0.65) to filter out noise.\n- Returns ordered list of Top-K chunks with similarity scores and page metadata.",
        "remarks": "FR11, NFR02, NFR04", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 2, "estimate": 45, "effort": 46, "owner": "Tam"
    },
    {
        "id": "PB12", "heading": "Context Assembly & Grounded Prompting", "role": "System / AI Subsystem",
        "want": "Construct a strict, grounded prompt injecting retrieved course context into the LLM",
        "so_that": "Answers are restricted strictly to authorized materials and hallucinations are prevented",
        "ac": "- Prompt template enforces grounding: Answer strictly using provided context only.\n- Instructs LLM to output inline source citations in format [DocName, Page X].\n- Enforces strict rule: if context is insufficient, LLM must state it cannot answer from the materials.",
        "remarks": "FR12, NFR07", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 2, "estimate": 35, "effort": 34, "owner": "Tam"
    },
    {
        "id": "PB13", "heading": "LLM Grounded Answer Generation", "role": "System / AI Subsystem",
        "want": "Generate accurate, clear natural language explanations from supplied course context",
        "so_that": "Students receive easy-to-understand explanations directly aligned with lectures",
        "ac": "- Integrates OpenAI GPT-4o-mini or Google Gemini 1.5 Flash via official SDK.\n- Temperature parameter set to low (0.1 - 0.2) to ensure deterministic, fact-grounded outputs.\n- Output streaming or fast response time (total turn-around < 4.0 seconds).\n- Handles API errors, timeouts, and quota exhaustion gracefully.",
        "remarks": "FR13, NFR04, NFR06", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 2, "estimate": 40, "effort": 38, "owner": "Tam, Nghia"
    },
    {
        "id": "PB14", "heading": "Traceable Source Citation Display", "role": "Student",
        "want": "Click on citations in AI responses to view exact document excerpt and page reference",
        "so_that": "I can independently verify the answer against original slides/textbook",
        "ac": "- AI answer highlights citation badges (e.g., [Lecture 03 - Requirements, Page 12]).\n- Clicking badge opens side-drawer with snippet excerpt and PDF viewer jumping to exact page.\n- 100% of displayed citations must correspond to chunks retrieved in Top-K.",
        "remarks": "FR14, NFR07", "priority": 3, "status": "Completed", "type": "Functional",
        "project_id": 1, "sprint": 2, "estimate": 45, "effort": 48, "owner": "Trinh, Tam"
    },
    {
        "id": "PB15", "heading": "Insufficient Information Detection", "role": "System / AI Subsystem",
        "want": "Clearly detect and reply when student questions are outside course materials",
        "so_that": "The assistant does not make up false facts (hallucinations)",
        "ac": "- If max similarity score < threshold OR LLM finds context insufficient, trigger fallback response.\n- Standard response: Tai lieu mon hoc hien tai khong chua du thong tin de tra loi cau hoi nay.\n- Measured unanswerable detection accuracy > 90% on benchmark test set.",
        "remarks": "FR15", "priority": 3, "status": "Completed", "type": "Technical",
        "project_id": 1, "sprint": 2, "estimate": 35, "effort": 36, "owner": "Tam, Thu"
    },
    {
        "id": "PB16", "heading": "Chat Conversation & History Management", "role": "Student",
        "want": "Save, list, and resume past chat sessions within each course",
        "so_that": "I can review previous Q&A discussions anytime without re-asking",
        "ac": "- Chat sessions stored in PostgreSQL with session_id, course_id, user_id, timestamps.\n- Sidebar displays past conversation threads with auto-generated session titles.\n- Ability to rename, clear, or delete chat threads.",
        "remarks": "FR16", "priority": 2, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 5, "estimate": 50, "effort": None, "owner": "Nghia, Nguyet"
    },
    {
        "id": "PB17", "heading": "AI Practice Quiz Generation", "role": "Lecturer / Student",
        "want": "Generate multiple-choice practice quizzes from selected course documents",
        "so_that": "Students can test their comprehension and prepare for exams effectively",
        "ac": "- User selects course / document and number of questions (5, 10, 15).\n- System prompts LLM to generate multiple-choice questions with 4 options, correct answer, and explanation.\n- Generated questions strictly grounded in document content with source citation.",
        "remarks": "FR17", "priority": 2, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 6, "estimate": 70, "effort": None, "owner": "Tam, Trinh"
    },
    {
        "id": "PB18", "heading": "Student Quiz Practice & Instant Feedback", "role": "Student",
        "want": "Take generated quizzes, submit answers, and receive instant grading with explanations",
        "so_that": "I can identify my knowledge gaps and review relevant document sections",
        "ac": "- Interactive quiz UI with timer, progress bar, and choice selection.\n- Instant scoring upon submission showing correct/incorrect answers.\n- Detailed explanations for each question with direct link to referenced lecture page.\n- Quiz attempts saved to database for progress tracking.",
        "remarks": "FR18", "priority": 2, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 6, "estimate": 60, "effort": None, "owner": "Nguyet, Thu"
    },
    {
        "id": "PB19", "heading": "Lecturer Course Analytics Dashboard", "role": "Lecturer",
        "want": "View aggregated analytics on student queries, common difficulty topics, and quiz scores",
        "so_that": "I can adapt lecture contents to address topics students struggle with most",
        "ac": "- Dashboard charts: Most queried documents/topics, average quiz completion scores.\n- Keyword cloud / FAQ list of topics most frequently asked by students.\n- Student privacy preserved (aggregated metrics without exposing individual private queries).",
        "remarks": "FR19", "priority": 1, "status": "Planned", "type": "Functional",
        "project_id": 1, "sprint": 7, "estimate": 55, "effort": None, "owner": "Trinh, Nghia"
    },
    {
        "id": "PB20", "heading": "RAG Benchmark Evaluation Subsystem", "role": "Development Team / Mentor",
        "want": "Run automated RAG evaluation on 50-100 ground-truth questions and compute metrics",
        "so_that": "We quantitatively measure Recall@K, Answer Correctness, Citation Accuracy, and Hallucination rate",
        "ac": "- Evaluation script runs benchmark queries against ingested course documents.\n- Evaluates: Retrieval Recall@K (target > 85%), Citation Accuracy (> 90%), Hallucination rate (< 5%), End-to-end Latency (< 4s).\n- Generates structured evaluation report (CSV / JSON / Markdown summary) for Capstone thesis.",
        "remarks": "FR20, NFR04, NFR07, NFR08", "priority": 3, "status": "Completed", "type": "Research/Eval",
        "project_id": 1, "sprint": 2, "estimate": 50, "effort": 52, "owner": "Tam, Nguyet, Thu"
    }
]

for idx, item in enumerate(backlog_items):
    r = 8 + idx
    ws_pb.cell(r, 2, item["id"])
    ws_pb.cell(r, 3, item["heading"])
    ws_pb.cell(r, 4, item["role"])
    ws_pb.cell(r, 5, item["want"])
    ws_pb.cell(r, 6, item["so_that"])
    ws_pb.cell(r, 7, item["ac"])
    ws_pb.cell(r, 8, item["remarks"])
    ws_pb.cell(r, 9, item["priority"])
    ws_pb.cell(r, 10, item["status"])
    ws_pb.cell(r, 11, item["type"])
    ws_pb.cell(r, 12, item["project_id"])
    ws_pb.cell(r, 13, item["sprint"])
    ws_pb.cell(r, 14, item["estimate"])
    ws_pb.cell(r, 15, item["effort"])
    ws_pb.cell(r, 16, item["owner"])
    ws_pb.cell(r, 17, item["status"])

# 3. Update Sheet: Sprint 1 Backlog (RAG Pilot - Core Feasibility: Aug 25 - Sep 07, 2026)
ws_s1 = wb["Sprint 1 Backlog"]
for r in range(8, 37):
    for c in range(2, 12):
        ws_s1.cell(r, c).value = None

sprint1_tasks = [
    ("1.1", "PB06", "Nghien cuu & khao sat thu vien PDF (pypdf vs pdfplumber)", "Tam", "Done", 12, 12, [0,4,4,4,0,0,0,0,0,0,0,0,0,0,0]),
    ("1.2", "PB06", "Xay dung module trich xuat text va bao toan page metadata", "Tam", "Done", 20, 18, [0,0,0,4,6,6,2,0,0,0,0,0,0,0,0]),
    ("1.3", "PB06", "Lap trinh thuat toan lam sach van ban (header/footer/whitespace)", "Nghia", "Done", 18, 18, [0,0,0,0,4,6,4,4,0,0,0,0,0,0,0]),
    ("1.4", "PB07", "Nghien cuu chien luoc chunking (fixed vs recursive chunking)", "Tam", "Done", 15, 14, [0,0,0,0,0,4,5,5,0,0,0,0,0,0,0]),
    ("1.5", "PB07", "Xay dung module RecursiveChunker voi chunk overlap & metadata", "Tam", "Done", 20, 20, [0,0,0,0,0,0,4,6,6,4,0,0,0,0,0]),
    ("1.6", "PB07", "Thiet ke cau truc chunk metadata (doc_id, course_id, page_no)", "Nghia", "Done", 10, 8, [0,0,0,0,0,0,0,4,4,0,0,0,0,0,0]),
    ("1.7", "PB08", "Dang ky API key, cau hinh client OpenAI/Gemini Embeddings", "Nghia", "Done", 12, 12, [0,0,0,0,0,0,0,0,4,4,4,0,0,0,0]),
    ("1.8", "PB08", "Lap trinh ham sinh vector embedding hang loat co batching & retry", "Tam", "Done", 18, 18, [0,0,0,0,0,0,0,0,0,4,6,4,4,0,0]),
    ("1.9", "PB09", "Cai dat & benchmark ChromaDB vs pgvector tren may local", "Nghia", "Done", 20, 22, [0,0,0,0,0,0,0,0,0,0,6,6,6,2,0]),
    ("1.10", "PB09", "Xay dung VectorStore client (upsert, query, delete theo metadata)", "Tam", "Done", 18, 18, [0,0,0,0,0,0,0,0,0,0,0,6,6,4,2]),
    ("1.11", "PB06", "Thiet ke test suite kiem thu trich xuat 5 giao trinh PDF mau", "Nguyet", "Done", 14, 14, [0,0,0,0,0,0,0,0,4,4,3,3,0,0,0]),
    ("1.12", "PB07", "Viet test case kiem tra tinh toan ven va khong trung lap metadata", "Thu", "Done", 12, 12, [0,0,0,0,0,0,0,0,0,0,4,4,2,2,0]),
    ("1.13", "PB09", "Xay dung CLI / script test pipeline ingestion end-to-end", "Trinh", "Done", 11, 10, [0,0,0,0,0,0,0,0,0,0,0,0,4,4,2])
]

for idx, task in enumerate(sprint1_tasks):
    r = 8 + idx
    ws_s1.cell(r, 2, task[0])
    ws_s1.cell(r, 3, task[1])
    ws_s1.cell(r, 4, task[2])
    ws_s1.cell(r, 5, task[3])
    ws_s1.cell(r, 6, task[4])
    ws_s1.cell(r, 7, task[5])
    ws_s1.cell(r, 8, f"=SUM(L{r}:Z{r})")
    ws_s1.cell(r, 9, f"=G{r}-H{r}")
    ws_s1.cell(r, 10, task[6])
    ws_s1.cell(r, 11, f"=SUM(J{r}-G{r})")
    for d_idx, hrs in enumerate(task[7]):
        if hrs > 0:
            ws_s1.cell(r, 12 + d_idx, hrs)

ws_s1["J45"] = "Le Thanh Tam"
ws_s1["J46"] = "Le Van Nghia"
ws_s1["J47"] = "Le Thi Diem Trinh"
ws_s1["J48"] = "Le Thi Thanh Nguyet"
ws_s1["J49"] = "Kieu Minh Thu"

# 4. Update Sheet: Sprint 2 Backlog (RAG Retrieval, Citation & Evaluation: Sep 08 - Sep 21, 2026)
ws_s2 = wb["Sprint 2 Backlog"]
for r in range(8, 37):
    for c in range(2, 12):
        ws_s2.cell(r, c).value = None

sprint2_tasks = [
    ("2.1", "PB11", "Xay dung thuat toan similarity search Top-K co threshold filter", "Tam", "Done", 16, 16, [4,4,4,4,0,0,0,0,0,0,0,0,0,0,0]),
    ("2.2", "PB11", "Phan vung du lieu vector theo course_id ngan ro ri du lieu", "Nghia", "Done", 14, 14, [0,4,4,4,2,0,0,0,0,0,0,0,0,0,0]),
    ("2.3", "PB12", "Thiet ke & tinh chinh System Prompt grounding nghiem ngat", "Tam", "Done", 15, 14, [0,0,4,4,4,2,0,0,0,0,0,0,0,0,0]),
    ("2.4", "PB13", "Tich hop LLM client (OpenAI GPT-4o-mini / Gemini API)", "Nghia", "Done", 16, 16, [0,0,0,0,4,4,4,4,0,0,0,0,0,0,0]),
    ("2.5", "PB14", "Xay dung co che trich xuat citation tag [Doc, Page] tu context", "Tam", "Done", 18, 18, [0,0,0,0,0,4,4,6,4,0,0,0,0,0,0]),
    ("2.6", "PB14", "Thiet ke giao dien the citation xem truoc snippet va trang PDF", "Trinh", "Done", 20, 22, [0,0,0,0,0,0,4,6,6,4,0,0,0,0,0]),
    ("2.7", "PB15", "Lap trinh kiem tra cau hoi nam ngoai tai lieu (unanswerable fallback)", "Tam", "Done", 16, 16, [0,0,0,0,0,0,0,4,4,4,4,0,0,0,0]),
    ("2.8", "PB20", "Xay dung bo cau hoi Benchmark Ground-Truth (75 cau hoi co dap an)", "Nguyet", "Done", 22, 22, [0,0,0,0,0,0,0,4,6,6,4,2,0,0,0]),
    ("2.9", "PB20", "Viet script chay tu dong danh gia Recall@K va do luong Latency", "Thu", "Done", 18, 18, [0,0,0,0,0,0,0,0,0,4,6,4,4,0,0]),
    ("2.10", "PB20", "Thuc hien cham diem thu cong Answer Correctness & Hallucination", "Nguyet", "Done", 20, 20, [0,0,0,0,0,0,0,0,0,0,4,6,6,4,0]),
    ("2.11", "PB20", "Tong hop bao cao so lieu RAG Benchmark cho De cuong & Bao cao", "Thu", "Done", 15, 14, [0,0,0,0,0,0,0,0,0,0,0,4,4,4,2]),
    ("2.12", "PB13", "Toi uu hoa thoi gian phan hoi (caching vector, prompt trimming)", "Nghia", "Done", 15, 14, [0,0,0,0,0,0,0,0,0,0,0,0,4,6,4])
]

for idx, task in enumerate(sprint2_tasks):
    r = 8 + idx
    ws_s2.cell(r, 2, task[0])
    ws_s2.cell(r, 3, task[1])
    ws_s2.cell(r, 4, task[2])
    ws_s2.cell(r, 5, task[3])
    ws_s2.cell(r, 6, task[4])
    ws_s2.cell(r, 7, task[5])
    ws_s2.cell(r, 8, f"=SUM(L{r}:Z{r})")
    ws_s2.cell(r, 9, f"=G{r}-H{r}")
    ws_s2.cell(r, 10, task[6])
    ws_s2.cell(r, 11, f"=SUM(J{r}-G{r})")
    for d_idx, hrs in enumerate(task[7]):
        if hrs > 0:
            ws_s2.cell(r, 12 + d_idx, hrs)

ws_s2["J45"] = "Le Thanh Tam"
ws_s2["J46"] = "Le Van Nghia"
ws_s2["J47"] = "Le Thi Diem Trinh"
ws_s2["J48"] = "Le Thi Thanh Nguyet"
ws_s2["J49"] = "Kieu Minh Thu"

# 5. Update Sheet: Impediment
ws_imp = wb["Impediment"]
impediments = [
    ("IMP01", "Chat luong trich xuat text tu cac file PDF bai giang dang scan bi loi font hoac mat chu.", "Tam", datetime.date(2026, 8, 28), 1, "PB06", "Tam", "Done", "Thong nhat pham vi MVP chi xu ly PDF co text layer chuan; bo sung canh bao khi phat hien scanned PDF.", datetime.date(2026, 8, 31)),
    ("IMP02", "Gioi han rate-limit va chi phi quota cua Embedding API khi sinh vector dong loat cho tai lieu dai.", "Nghia", datetime.date(2026, 9, 2), 1, "PB08", "Nghia", "Done", "Trien khai co che batching (50 chunks/lan) kem delay va luu cache vector theo hash noi dung de tranh goi lai API.", datetime.date(2026, 9, 4)),
    ("IMP03", "Mo hinh LLM doi khi sinh ra cac thong tin ngoai pham vi tai lieu (hallucination) khi gap cau hoi mo.", "Tam", datetime.date(2026, 9, 12), 2, "PB12", "Tam", "Done", "Ha nhiet do (temperature=0.1), bo sung rule nghiem ngat va co fallback khi score retrieval < 0.65.", datetime.date(2026, 9, 15)),
]

for idx, imp in enumerate(impediments):
    r = 8 + idx
    ws_imp.cell(r, 2, imp[0])
    ws_imp.cell(r, 3, imp[1])
    ws_imp.cell(r, 4, imp[2])
    ws_imp.cell(r, 5, imp[3])
    ws_imp.cell(r, 6, imp[4])
    ws_imp.cell(r, 7, imp[5])
    ws_imp.cell(r, 8, imp[6])
    ws_imp.cell(r, 9, imp[7])
    ws_imp.cell(r, 10, imp[8])
    ws_imp.cell(r, 11, imp[9])

# 6. Update Sheet: Retrospective
ws_retro = wb["Retrospective"]
retros = [
    (1, 2, datetime.date(2026, 9, 7), "Tam", "Can dinh luong som so luong chunks va benchmark vector DB tren du lieu thuc te", "Giao tiep hang ngay qua Standup hieu qua, RAG Ingestion pipeline chay muot ma", "Khong nen de don viec viet test case sang nhung ngay cuoi sprint", "Sprint 1 hoan thanh dung han 100% muc tieu cot loi"),
    (2, 3, datetime.date(2026, 9, 21), "Nghia", "Tich hop bo test tu dong do luong Recall@K sau moi lan thay doi chunk size", "Bo dataset 75 cau hoi benchmark giup do luong dinh luong rat tot, mentor danh gia cao", "Tranh viec test thu cong lap di lap lai nhieu lan khong luu log", "Sprint 2 dat do chinh xac citation > 92% va Recall > 88%"),
]

for idx, ret in enumerate(retros):
    r = 10 + idx
    ws_retro.cell(r, 2, ret[0])
    ws_retro.cell(r, 3, ret[1])
    ws_retro.cell(r, 4, ret[2])
    ws_retro.cell(r, 5, ret[3])
    ws_retro.cell(r, 6, ret[4])
    ws_retro.cell(r, 7, ret[5])
    ws_retro.cell(r, 8, ret[6])
    ws_retro.cell(r, 9, ret[7])

wb.save(output_path)
print("SUCCESS: Backlog file generated at", output_path)
