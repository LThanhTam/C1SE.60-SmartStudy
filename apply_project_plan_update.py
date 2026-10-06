import os
import docx
from docx.shared import Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

doc_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\Proposal\C1SE.60_ProjectPlan_SS_APLA_v2.0.docx"
doc = docx.Document(doc_path)

def set_cell(cell, text, bold=False, fill_color=None, font_size_pt=10, font_name="Times New Roman", align="left"):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    
    if align == "center":
        p.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
    else:
        p.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.LEFT

    run = p.add_run(text)
    run.bold = bold
    run.font.name = font_name
    run.font.size = Pt(font_size_pt)
    run._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), font_name)

    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith("shd"):
            tcPr.remove(child)
    if fill_color:
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_color}" w:val="clear"/>')
        tcPr.append(shd)

print("Starting document updates...")

# -----------------------------------------------------------------------------
# 1. Table 0: Project Information
# -----------------------------------------------------------------------------
t0 = doc.tables[0]
set_cell(t0.rows[2].cells[1], "25 Aug 2026", bold=False)
set_cell(t0.rows[2].cells[3], "05 Dec 2026", bold=False)
set_cell(t0.rows[8].cells[0], "Student ID", bold=True, fill_color="d9d9d9")
set_cell(t0.rows[8].cells[1], "Full Name", bold=True, fill_color="d9d9d9")
set_cell(t0.rows[8].cells[2], "Email", bold=True, fill_color="d9d9d9")
set_cell(t0.rows[8].cells[3], "Role / Phone", bold=True, fill_color="d9d9d9")

members_info = [
    ("29200250783", "Tam, Le Thanh", "lethanhtam2k5@gmail.com", "Leader / AI & Backend\n0782501784"),
    ("29209256873", "Trinh, Le Thi Diem", "lethidiemtrinh7799@gmail.com", "Frontend & UI Designer\n0865671876"),
    ("29201155172", "Nguyet, Le Thi Thanh", "thanhnguyet2204@gmail.com", "Frontend & QA Tester\n0934825397"),
    ("29200250783", "Thu, Kieu Minh", "kmt14112004@gmail.com", "Frontend & QA Tester\n0332846335"),
    ("29211153918", "Nghia, Le Van", "Nghia0743@gmail.com", "Backend & DevOps\n0867578125"),
]
for idx, m in enumerate(members_info):
    row = t0.rows[9 + idx]
    set_cell(row.cells[0], m[0])
    set_cell(row.cells[1], m[1])
    set_cell(row.cells[2], m[2])
    set_cell(row.cells[3], m[3])

print("Updated Table 0.")

# -----------------------------------------------------------------------------
# 2. Table 4 (Doc Table 1): Team Members
# -----------------------------------------------------------------------------
t4 = doc.tables[4]
team_positions = [
    ("Dr Hong Soon Goo", "0934898700", "soongoohong@gmail.com", "Faculty Mentor / Advisor"),
    ("Tam, Le Thanh", "0782501784", "lethanhtam2k5@gmail.com", "Scrum Master / AI & Backend Engineer"),
    ("Trinh, Le Thi Diem", "0865671876", "lethidiemtrinh7799@gmail.com", "Frontend Developer & UI/UX Designer"),
    ("Nguyet, Le Thi Thanh", "0934825397", "thanhnguyet2204@gmail.com", "Frontend Developer & QA Tester"),
    ("Thu, Kieu Minh", "0332846335", "kmt14112004@gmail.com", "Frontend Developer & QA Tester"),
    ("Nghia, Le Van", "0867578125", "Nghia0743@gmail.com", "Backend Developer & DevOps Engineer"),
]
for idx, tp in enumerate(team_positions):
    row = t4.rows[1 + idx]
    set_cell(row.cells[0], tp[0])
    set_cell(row.cells[1], tp[1])
    set_cell(row.cells[2], tp[2])
    set_cell(row.cells[3], tp[3])

print("Updated Table 4 (Team members).")

# -----------------------------------------------------------------------------
# 3. Table 5 (Doc Table 2): Role and Responsibility
# -----------------------------------------------------------------------------
t5 = doc.tables[5]
roles_responsibilities = [
    ("Faculty Mentor / Advisor", "Guide the engineering process, monitor sprint increments, evaluate academic alignment, and provide guidance on RAG evaluation criteria.", "Dr Hong Soon Goo"),
    ("Scrum Master / AI Dev", "Facilitate Scrum ceremonies, resolve technical blockers, design RAG pipeline architecture (chunking, embedding, retrieval, prompting), and orchestrate external LLM integration.", "Tam, Le Thanh"),
    ("Backend & DevOps", "Design PostgreSQL relational schemas, build REST APIs using FastAPI, implement JWT authentication and RBAC middleware, and configure Docker containers.", "Nghia, Le Van"),
    ("Frontend & UI Designer", "Create user-centered UI/UX on Figma, build React + TypeScript components, integrate Tailwind CSS design system, and implement the interactive Chat & Citation Drawer.", "Trinh, Le Thi Diem"),
    ("Frontend & QA Tester", "Implement client state management, develop automated unit and integration tests (Pytest/Jest), execute manual test scenarios, and manage defect tracking.", "Nguyet, Le Thi Thanh"),
    ("Frontend & QA Tester", "Integrate in-browser PDF Viewer, build interactive Practice Quiz UI, construct the Ground-Truth evaluation dataset, and run automated RAG benchmark tests.", "Thu, Kieu Minh"),
    ("Code & Design Reviewer", "Review pull requests, conduct pre-commit code inspections, verify adherence to CMU-SE standards, and enforce anti-hallucination guardrails.", "All Members"),
    ("Requirements Analyst", "Gather user stories, formulate Acceptance Criteria (AC), refine Product Backlog, and verify requirements traceability against SRS/SAD.", "All Members"),
]
for idx, rr in enumerate(roles_responsibilities):
    row = t5.rows[1 + idx]
    set_cell(row.cells[0], rr[0], bold=True)
    set_cell(row.cells[1], rr[1])
    set_cell(row.cells[2], rr[2])

print("Updated Table 5 (Role & Responsibility).")

# -----------------------------------------------------------------------------
# 4. Table 8 (Doc Table 5): Detailed Schedule (Rebuilding 8 Sprints)
# -----------------------------------------------------------------------------
t8 = doc.tables[8]

schedule_data = [
    # (level, no, name, start, finish, effort)
    (1, "1", "Inception & Requirements", "18/08", "24/08", "45 hrs"),
    (2, "1.1", "Gathering Requirements", "18/08", "21/08", "12 hrs"),
    (3, "1.1.1", "Survey course-specific learning challenges & existing RAG tools", "18/08", "19/08", "6 hrs"),
    (3, "1.1.2", "Define target stakeholders (Student, Lecturer, Admin) & problem scope", "20/08", "21/08", "6 hrs"),
    (2, "1.2", "Create Project Proposal Document", "22/08", "24/08", "33 hrs"),
    (3, "1.2.1", "Define SMART project objectives & measurable RAG evaluation targets", "22/08", "22/08", "9 hrs"),
    (3, "1.2.2", "Specify technical architecture, component ownership & technology stack", "23/08", "23/08", "12 hrs"),
    (3, "1.2.3", "Justify Complex Engineering Problem criteria & risk mitigation plan", "24/08", "24/08", "12 hrs"),

    (1, "2", "Start Up & Architecture", "25/08", "04/09", "105 hrs"),
    (2, "2.1", "Project Kick-off & Tooling Setup", "25/08", "26/08", "15 hrs"),
    (3, "2.1.1", "Configure Git repository, Jira board & development environments", "25/08", "26/08", "15 hrs"),
    (2, "2.2", "System & RAG Architecture Specification", "27/08", "30/08", "45 hrs"),
    (3, "2.2.1", "Design System Context & Component Diagrams", "27/08", "28/08", "15 hrs"),
    (3, "2.2.2", "Define RAG ingestion, chunking, embedding and retrieval workflows", "29/08", "30/08", "15 hrs"),
    (3, "2.2.3", "Establish RBAC access policies & AI Academic Integrity guidelines", "30/08", "30/08", "15 hrs"),
    (2, "2.3", "Scrum Setup & Product Backlog Definition", "31/08", "04/09", "45 hrs"),
    (3, "2.3.1", "Author 20 Core User Stories (FR01 to FR20) with Acceptance Criteria", "31/08", "01/09", "15 hrs"),
    (3, "2.3.2", "Construct prioritized Product Backlog & story point estimations", "02/09", "03/09", "15 hrs"),
    (3, "2.3.3", "Finalize Project Management Plan document & mentor alignment", "04/09", "04/09", "15 hrs"),

    (1, "3", "Development Sprints", "25/08", "05/12", "1,500 hrs"),

    # SPRINT 1
    (2, "3.1", "Sprint 1: RAG Pilot – Core Feasibility", "25/08", "07/09", "200 hrs"),
    (3, "3.1.1", "Sprint Planning & Ingestion Backlog breakdown", "25/08", "25/08", "6 hrs"),
    (3, "3.1.2", "Research & benchmark PDF extraction libraries (pypdf vs PyMuPDF)", "26/08", "28/08", "18 hrs"),
    (3, "3.1.3", "Implement Page-Tracked text extractor & whitespace/noise cleaner", "29/08", "31/08", "24 hrs"),
    (3, "3.1.4", "Implement RecursivePageChunker with metadata preservation", "01/09", "02/09", "22 hrs"),
    (3, "3.1.5", "Integrate Embedding Model API with batching and retry logic", "02/09", "04/09", "26 hrs"),
    (3, "3.1.6", "Setup ChromaDB Vector Store & course-isolated partition indexing", "04/09", "06/09", "30 hrs"),
    (3, "3.1.7", "Ingestion pipeline integration testing on representative course PDFs", "06/09", "07/09", "50 hrs"),
    (3, "3.1.8", "Sprint 1 Review Meeting & Retrospective", "07/09", "07/09", "24 hrs"),

    # SPRINT 2
    (2, "3.2", "Sprint 2: RAG Retrieval, Citation & Evaluation", "08/09", "21/09", "200 hrs"),
    (3, "3.2.1", "Sprint Planning & Retrieval specifications", "08/09", "08/09", "6 hrs"),
    (3, "3.2.2", "Implement Course-scoped Top-K cosine similarity retrieval", "08/09", "10/09", "26 hrs"),
    (3, "3.2.3", "Design & tune Grounded System Prompt (anti-hallucination rules)", "11/09", "13/09", "22 hrs"),
    (3, "3.2.4", "External LLM client integration & insufficient-information fallback", "13/09", "15/09", "26 hrs"),
    (3, "3.2.5", "Implement Citation Mapping Engine [Document Name - Page X]", "15/09", "17/09", "24 hrs"),
    (3, "3.2.6", "Construct Ground-Truth benchmark dataset (representative Q&A + traps)", "17/09", "19/09", "34 hrs"),
    (3, "3.2.7", "Automated benchmark evaluation harness (Recall@K, Latency runner)", "19/09", "20/09", "38 hrs"),
    (3, "3.2.8", "Sprint 2 Review Meeting & Retrospective", "21/09", "21/09", "24 hrs"),

    # SPRINT 3
    (2, "3.3", "Sprint 3: Core System & Authentication", "22/09", "05/10", "200 hrs"),
    (3, "3.3.1", "Sprint Planning & Auth task allocation", "22/09", "22/09", "6 hrs"),
    (3, "3.3.2", "Design ERD & PostgreSQL Database Schema (Users, Roles)", "22/09", "24/09", "24 hrs"),
    (3, "3.3.3", "Setup FastAPI Boilerplate with Clean Architecture & Alembic", "24/09", "26/09", "22 hrs"),
    (3, "3.3.4", "Develop Auth APIs (Bcrypt hashing, JWT Access & Refresh tokens)", "26/09", "29/09", "32 hrs"),
    (3, "3.3.5", "Implement RBAC Middleware & Dependency Injection", "29/09", "01/10", "22 hrs"),
    (3, "3.3.6", "Frontend Design System, Login & Register UI (React + Tailwind CSS)", "01/10", "03/10", "36 hrs"),
    (3, "3.3.7", "Admin Portal for User Management & Role assignment", "03/10", "04/10", "32 hrs"),
    (3, "3.3.8", "Unit & Integration Testing (Pytest 13 tests passed) & Sprint 3 Review", "05/10", "05/10", "26 hrs"),

    # SPRINT 4
    (2, "3.4", "Sprint 4: Course & Document Management", "06/10", "19/10", "200 hrs"),
    (3, "3.4.1", "Sprint Planning & Architecture synchronization", "06/10", "06/10", "6 hrs"),
    (3, "3.4.2", "Database schema migration for Courses, Enrollments, Documents", "06/10", "08/10", "20 hrs"),
    (3, "3.4.3", "Develop Course CRUD APIs & enrollment code generator", "08/10", "10/10", "28 hrs"),
    (3, "3.4.4", "Develop PDF Upload API (MIME validation, 25MB limit)", "11/10", "13/10", "26 hrs"),
    (3, "3.4.5", "Connect Background Ingestion Pipeline to Upload endpoint", "13/10", "15/10", "32 hrs"),
    (3, "3.4.6", "Frontend Course Dashboard & PDF Viewer Integration", "15/10", "17/10", "40 hrs"),
    (3, "3.4.7", "Multi-course Ingestion Testing & Sprint 4 Review", "18/10", "19/10", "48 hrs"),

    # SPRINT 5
    (2, "3.5", "Sprint 5: RAG Integration & AI Chat", "20/10", "02/11", "200 hrs"),
    (3, "3.5.1", "Sprint Planning & Chat API Specifications", "20/10", "20/10", "6 hrs"),
    (3, "3.5.2", "Database schema for ChatSessions & ChatMessages", "20/10", "22/10", "18 hrs"),
    (3, "3.5.3", "Develop Chat APIs & SSE streaming endpoint", "22/10", "25/10", "34 hrs"),
    (3, "3.5.4", "Enforce course-scoped vector isolation in query pipeline", "25/10", "27/10", "28 hrs"),
    (3, "3.5.5", "Frontend AI Chat Interface with Markdown & Math rendering", "27/10", "30/10", "44 hrs"),
    (3, "3.5.6", "Interactive Citation Drawer with Page-jump preview", "30/10", "01/11", "38 hrs"),
    (3, "3.5.7", "Multi-user Chat Testing & Sprint 5 Review", "02/11", "02/11", "32 hrs"),

    # SPRINT 6
    (2, "3.6", "Sprint 6: Quiz & Learning Support Features", "03/11", "16/11", "200 hrs"),
    (3, "3.6.1", "Sprint Planning & Quiz Feature Scope", "03/11", "03/11", "6 hrs"),
    (3, "3.6.2", "Database schema for Quizzes, Questions, Attempts", "03/11", "05/11", "20 hrs"),
    (3, "3.6.3", "Develop AI Quiz Generation Engine from course chunks", "05/11", "08/11", "36 hrs"),
    (3, "3.6.4", "Develop Quiz Submission & Automated Grading APIs", "08/11", "10/11", "28 hrs"),
    (3, "3.6.5", "Frontend Practice Quiz UI (Timer, Question picker)", "11/11", "13/11", "42 hrs"),
    (3, "3.6.6", "Frontend Quiz Result View with source explanations", "13/11", "15/11", "38 hrs"),
    (3, "3.6.7", "End-to-End Quiz Verification & Sprint 6 Review", "16/11", "16/11", "30 hrs"),

    # SPRINT 7
    (2, "3.7", "Sprint 7: Testing, RAG Improvement & Administration", "17/11", "30/11", "200 hrs"),
    (3, "3.7.1", "Sprint Planning & Quality Gates Definition", "17/11", "17/11", "6 hrs"),
    (3, "3.7.2", "RAG parameter tuning (chunk size, overlap, similarity threshold)", "17/11", "20/11", "38 hrs"),
    (3, "3.7.3", "Performance optimization & vector query caching", "21/11", "23/11", "30 hrs"),
    (3, "3.7.4", "Lecturer Course Analytics Dashboard API & UI", "23/11", "26/11", "44 hrs"),
    (3, "3.7.5", "Security audit, RBAC penetration testing & IDOR prevention", "26/11", "28/11", "34 hrs"),
    (3, "3.7.6", "System-wide End-to-End Regression Testing", "28/11", "30/11", "48 hrs"),

    # SPRINT 8
    (2, "3.8", "Sprint 8: Final Evaluation, Deployment & Submission", "01/12", "05/12", "100 hrs"),
    (3, "3.8.1", "Final Benchmark Evaluation on 25-75 ground-truth questions", "01/12", "01/12", "20 hrs"),
    (3, "3.8.2", "Docker Compose containerization & deployment packaging", "02/12", "02/12", "22 hrs"),
    (3, "3.8.3", "Finalize Technical Documentation (SRS, SAD, Test Summary)", "03/12", "03/12", "24 hrs"),
    (3, "3.8.4", "Produce Presentation Slides & Demo Video", "04/12", "04/12", "20 hrs"),
    (3, "3.8.5", "Dry Run with Mentor Dr. Hong Soon Goo & Final Submission", "05/12", "05/12", "14 hrs"),
]

target_rows = 1 + len(schedule_data)
current_rows = len(t8.rows)

# Adjust row count
if current_rows < target_rows:
    for _ in range(target_rows - current_rows):
        t8.add_row()
elif current_rows > target_rows:
    for _ in range(current_rows - target_rows):
        tr = t8.rows[-1]._tr
        t8._tbl.remove(tr)

# Header
set_cell(t8.rows[0].cells[0], "No.", bold=True, fill_color="d9d9d9", align="center")
set_cell(t8.rows[0].cells[1], "Task Name", bold=True, fill_color="d9d9d9")
set_cell(t8.rows[0].cells[2], "Start", bold=True, fill_color="d9d9d9", align="center")
set_cell(t8.rows[0].cells[3], "Finish", bold=True, fill_color="d9d9d9", align="center")
set_cell(t8.rows[0].cells[4], "Effort", bold=True, fill_color="d9d9d9", align="center")

for idx, item in enumerate(schedule_data):
    level, no, name, start, finish, effort = item
    row = t8.rows[1 + idx]
    if level == 1:
        set_cell(row.cells[0], no, bold=True, fill_color="ffe699", align="center")
        set_cell(row.cells[1], name, bold=True, fill_color="ffe699")
        set_cell(row.cells[2], start, bold=True, fill_color="ffe699", align="center")
        set_cell(row.cells[3], finish, bold=True, fill_color="ffe699", align="center")
        set_cell(row.cells[4], effort, bold=True, fill_color="ffe699", align="center")
    elif level == 2:
        set_cell(row.cells[0], no, bold=True, fill_color="fce4d6", align="center")
        set_cell(row.cells[1], name, bold=True, fill_color="fce4d6")
        set_cell(row.cells[2], start, bold=True, fill_color="fce4d6", align="center")
        set_cell(row.cells[3], finish, bold=True, fill_color="fce4d6", align="center")
        set_cell(row.cells[4], effort, bold=True, fill_color="fce4d6", align="center")
    else:
        set_cell(row.cells[0], no, bold=False, fill_color=None, align="center")
        set_cell(row.cells[1], name, bold=False, fill_color=None)
        set_cell(row.cells[2], start, bold=False, fill_color=None, align="center")
        set_cell(row.cells[3], finish, bold=False, fill_color=None, align="center")
        set_cell(row.cells[4], effort, bold=False, fill_color=None, align="center")

print(f"Rebuilt Table 8 with {len(t8.rows)} rows (8 Sprints).")

# -----------------------------------------------------------------------------
# 5. Table 10 (Doc Table 7) & Table 11: Cost Estimation
# -----------------------------------------------------------------------------
t10 = doc.tables[10]
set_cell(t10.rows[1].cells[1], "Working hours (1,500 person-hours)")
set_cell(t10.rows[1].cells[2], "1500", align="right")
set_cell(t10.rows[1].cells[3], "1500", align="right")

set_cell(t10.rows[2].cells[1], "Infrastructure, Hosting & API Quotas")
set_cell(t10.rows[2].cells[2], "1920", align="right")
set_cell(t10.rows[2].cells[3], "1920", align="right")

set_cell(t10.rows[3].cells[1], "Total Estimated Cost", bold=True)
set_cell(t10.rows[3].cells[3], "3420", bold=True, align="right")

t11 = doc.tables[11]
set_cell(t11.rows[1].cells[1], "5", align="center")
set_cell(t11.rows[2].cells[1], "3", align="center")
set_cell(t11.rows[3].cells[1], "1", align="center")
set_cell(t11.rows[4].cells[1], "100", align="center")

doc.paragraphs[139].text = "Amount of working hours = 5 members * 3 hours/day * 100 days = 1,500 hours"
doc.paragraphs[140].text = "Other cost = 1,920 USD (Cloud VPS hosting, LLM and Embedding API quotas, development tools)"

print("Updated Cost Tables and Paragraphs.")

# -----------------------------------------------------------------------------
# 6. Table 13 (Doc Table 9): Project Risk
# -----------------------------------------------------------------------------
t13 = doc.tables[13]
while len(t13.rows) > 6:
    tr = t13.rows[-1]._tr
    t13._tbl.remove(tr)

risks_data = [
    ("RAG retrieval quality is poor", "Retrieval accuracy may be low due to complex document layout, table structure or inappropriate chunking, returning irrelevant context.", "H", "M", "Validate in Phase 0 pilot (Sprint 1-2); tune recursive chunk size (600 chars), overlap (100 chars), cosine similarity threshold (0.28) and preserve page tracking."),
    ("LLM hallucination / unsupported answers", "The language model may generate speculative answers not supported by course lecture materials.", "H", "M", "Ground prompts strictly in retrieved context with strict boundary rules; implement insufficient-information fallback; configure temperature=0.1."),
    ("Citation is incorrect or misleading", "Generated citations may point to the wrong page or non-existent document source, breaking traceability.", "M", "L", "Map citations directly from retrieved chunk metadata; cross-verify displayed sources against retrieved evidence chunks."),
    ("External AI API cost & rate limits", "Embedding and LLM APIs may encounter rate limits, quota exhaustion, or unexpected billing spikes.", "M", "H", "Implement request batching, vector caching via content MD5 hashing, and local deterministic fallback embedding service."),
    ("Schedule delay due to scope creep", "Attempting excessive extended features (summaries, flashcards) could delay the core RAG delivery.", "H", "L", "Strictly timebox 8 Sprints; prioritize Core RAG and course/document MVP first; treat quizzes and analytics as incremental features once core RAG is stable."),
]

for idx, r in enumerate(risks_data):
    row = t13.rows[1 + idx]
    set_cell(row.cells[0], r[0], bold=True)
    set_cell(row.cells[1], r[1])
    set_cell(row.cells[2], r[2], align="center")
    set_cell(row.cells[3], r[3], align="center")
    set_cell(row.cells[4], r[4])

print("Updated Table 13 (Project Risk).")

# -----------------------------------------------------------------------------
# 7. Table 14 (Doc Table 10): Deliverables
# -----------------------------------------------------------------------------
t14 = doc.tables[14]
while len(t14.rows) < 10:
    t14.add_row()

deliverables_data = [
    ("1", "Project Proposal Document", "05–Sep–2026", "C1SE.60_Proposal_SS_APLA_v2.0.docx"),
    ("2", "Project Plan Document", "13–Sep–2026", "C1SE.60_ProjectPlan_SS_APLA_v2.0.docx"),
    ("3", "Software Requirements Specification (SRS)", "05–Oct–2026", "C1SE.60_SRS_SmartStudy_v1.0.docx"),
    ("4", "Software Architecture Document (SAD)", "19–Oct–2026", "C1SE.60_SAD_SmartStudy_v1.0.docx"),
    ("5", "Working Prototype & Source Code Repository", "02–Nov–2026", "SmartStudy Source Code (FastAPI + React)"),
    ("6", "Practice Quiz & Learning Feature Module", "16–Nov–2026", "Quiz Subsystem & Automated Grading"),
    ("7", "Automated Test Suite & Benchmark Evaluation Report", "30–Nov–2026", "C1SE.60_RAG_Benchmark_Evaluation_Report.docx"),
    ("8", "Docker Deployment Package", "02–Dec–2026", "docker-compose.yml & Setup Guide"),
    ("9", "Final Capstone Report, Demo Video & Presentation Slides", "05–Dec–2026", "C1SE.60_Final_Report_and_Presentation.zip"),
]

for idx, d in enumerate(deliverables_data):
    row = t14.rows[1 + idx]
    set_cell(row.cells[0], d[0], align="center")
    set_cell(row.cells[1], d[1])
    set_cell(row.cells[2], d[2], align="center")
    set_cell(row.cells[3], d[3])

print("Updated Table 14 (Deliverables).")

# Save document
doc.save(doc_path)
print("SUCCESS: Fully updated and saved:", doc_path)
