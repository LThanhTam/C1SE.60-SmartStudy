import json
import os
import re
from collections import defaultdict
from typing import List, Dict, Any, Optional, Tuple
import httpx

from app.config import settings
from app.models.document import DocumentChunk
from app.schemas.quiz import GeneratedQuestionSchema

INDEX_TO_LETTER = {0: "A", 1: "B", 2: "C", 3: "D"}
LETTER_TO_INDEX = {"A": 0, "B": 1, "C": 2, "D": 3}


class QuizGenerator:
    """
    Stratified Multi-Batch Practice Quiz Generator (20-30 questions, 10 questions/batch).
    Guarantees strict Pydantic schema validation, non-duplicate options A/B/C/D,
    topic tagging, and exact document + page traceability.
    """

    BATCH_SIZE = 10

    @staticmethod
    def infer_topic_from_text(text: str, page_number: int = 1) -> str:
        """
        Extracts a meaningful academic topic title from chunk headings, key phrases, or domain terms.
        """
        if not text:
            return f"Kiến thức bài giảng (Trang {page_number})"

        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        for ln in lines[:4]:
            # Look for numbered headings or crisp section titles (e.g., "1. Functional Requirements", "Chương 2: Quy trình Scrum")
            clean_ln = re.sub(r"^[\d\.\-\*\•\#\s]+", "", ln).strip(" :-–")
            if 6 <= len(clean_ln) <= 75 and not clean_ln.endswith("."):
                return clean_ln

        # Domain keyword mapping for common SE / AI / Academic topics when chunk starts mid-paragraph
        lower = text.lower()
        keyword_topics = [
            (["non-functional", "phi chức năng", "nfr", "hiệu năng", "bảo mật"], "Yêu cầu phi chức năng (NFR) & Chất lượng hệ thống"),
            (["functional requirement", "yêu cầu chức năng"], "Đặc tả Yêu cầu chức năng (Functional Requirements)"),
            (["scrum", "sprint", "product owner", "daily standup", "agile"], "Quy trình Agile & Khung làm việc Scrum"),
            (["architecture", "kiến trúc", "microservices", "layered", "rbac", "jwt", "bcrypt"], "Kiến trúc Phần mềm & Bảo mật Phân quyền"),
            (["retrieval-augmented", "rag", "vector", "chromadb", "embedding", "cosine"], "Kiến trúc RAG & Truy vấn Vector Ngữ nghĩa"),
            (["recall@", "hallucination", "citation", "benchmark", "đánh giá", "kiểm thử"], "Đo lường Chất lượng & Kiểm thử Chống ảo giác"),
        ]
        for kws, label in keyword_topics:
            if any(k in lower for k in kws):
                return label

        # Extract leading clause before colon or comma
        first_sent = re.split(r"[\.\?\!\n]", lines[0])[0].strip()
        if ":" in first_sent:
            prefix = first_sent.split(":")[0].strip()
            if 5 <= len(prefix) <= 70:
                return prefix

        words = first_sent.split()
        snippet_title = " ".join(words[:7]).strip(" ,;:-")
        return snippet_title if len(snippet_title) >= 5 else f"Nội dung trọng tâm Trang {page_number}"

    @staticmethod
    def stratified_sample_chunks(
        chunks: List[DocumentChunk],
        target_count: int,
    ) -> List[DocumentChunk]:
        """
        Stratified round-robin sampling across (document_id, page_number) buckets
        so generated questions span evenly across all selected documents and pages.
        """
        if not chunks:
            return []

        # Group by document_id -> page_number -> chunks
        doc_page_buckets: Dict[Tuple[int, int], List[DocumentChunk]] = defaultdict(list)
        for ch in sorted(chunks, key=lambda c: (c.document_id, c.page_number, c.chunk_index)):
            doc_page_buckets[(ch.document_id, ch.page_number)].append(ch)

        # Order keys so documents interleave evenly across pages
        by_doc: Dict[int, List[Tuple[int, int]]] = defaultdict(list)
        for doc_id, page_no in sorted(doc_page_buckets.keys()):
            by_doc[doc_id].append((doc_id, page_no))

        interleaved_keys: List[Tuple[int, int]] = []
        max_pages = max(len(v) for v in by_doc.values())
        doc_ids_sorted = sorted(by_doc.keys())
        for p_idx in range(max_pages):
            for d_id in doc_ids_sorted:
                if p_idx < len(by_doc[d_id]):
                    interleaved_keys.append(by_doc[d_id][p_idx])

        sampled: List[DocumentChunk] = []
        round_idx = 0
        while len(sampled) < max(target_count, len(chunks)):
            added_in_pass = False
            for key in interleaved_keys:
                bucket = doc_page_buckets[key]
                if round_idx < len(bucket):
                    sampled.append(bucket[round_idx])
                    added_in_pass = True
                    if len(sampled) >= max(target_count, len(chunks)):
                        break
            if not added_in_pass:
                break
            round_idx += 1

        # Cycle stratified list if target_count > total unique chunks
        if len(sampled) < target_count and sampled:
            base = list(sampled)
            while len(sampled) < target_count:
                sampled.extend(base)
        return sampled[: max(target_count, len(sampled))]

    @staticmethod
    def build_quiz_prompt(
        chunks: List[DocumentChunk],
        num_questions: int = 10,
        difficulty: str = "mixed",
        previous_questions: Optional[List[str]] = None,
        start_index: int = 1,
    ) -> str:
        """
        Builds structured batch prompt for LLM quiz generation (max 10 questions/batch),
        including prior batch stems/topics to prevent duplicate content.
        """
        difficulty_guide = {
            "easy": "Mức độ DỄ (Nhận biết): Hỏi trực tiếp định nghĩa, khái niệm cốt lõi, con số hoặc thành phần nêu rõ trong bài giảng.",
            "medium": "Mức độ TRUNG BÌNH (Thông hiểu): Hỏi về ý nghĩa, vai trò, cơ chế hoạt động và mối liên hệ giữa các khái niệm.",
            "hard": "Mức độ KHÓ (Vận dụng & Phân tích): Hỏi tình huống áp dụng, so sánh phân biệt sâu hoặc tìm phát biểu KHÔNG ĐÚNG theo tài liệu.",
            "mixed": "Mức độ HỖN HỢP: Phân bổ cân đối 30% Dễ (Nhận biết), 40% Trung bình (Thông hiểu), 30% Khó (Vận dụng/Phân tích).",
        }.get(difficulty, "Mức độ HỖN HỢP.")

        context_items = []
        for chunk in chunks[:14]:
            doc_name = chunk.document.file_name if chunk.document else f"Document_{chunk.document_id}.pdf"
            context_items.append(
                f"[DOC_ID: {chunk.document_id} | Tài liệu: {doc_name} | Trang: {chunk.page_number}]\n{chunk.content}"
            )
        combined_context = "\n\n---\n\n".join(context_items)

        avoid_section = ""
        if previous_questions:
            avoid_bullets = "\n".join(f"- {q}" for q in previous_questions[-20:])
            avoid_section = (
                f"\nDANH SÁCH CÂU HỎI ĐÃ SINH Ở ĐỢT TRƯỚC (TUYỆT ĐỐI KHÔNG LẶP LẠI Ý HỎI NÀY):\n"
                f"{avoid_bullets}\n"
            )

        prompt = f"""Bạn là chuyên gia khảo thí đại học môn Kỹ thuật Phần mềm (CMU-SE).
Dựa DUY NHẤT vào nội dung các đoạn tài liệu bài giảng dưới đây, hãy biên soạn đúng {num_questions} câu hỏi trắc nghiệm khách quan (từ câu số {start_index} đến câu số {start_index + num_questions - 1}).

YÊU CẦU ĐỘ KHÓ: {difficulty_guide}
{avoid_section}
NỘI DUNG TÀI LIỆU HỌC TẬP:
{combined_context}

QUY TẮC BẮT BUỘC:
1. 100% câu hỏi, đáp án và lời giải thích phải bám sát tài liệu trên, sử dụng ngôn ngữ tiếng Việt học thuật rõ ràng, tuyệt đối không bịa đặt ngoài tài liệu.
2. Mỗi câu hỏi có ĐÚNG 4 phương án lựa chọn khác nhau (không trùng lặp nội dung) trong mảng "options" (tương ứng A, B, C, D — KHÔNG ghi tiền tố "A.", "B." bên trong chuỗi phương án).
3. Chỉ có 1 đáp án đúng: ghi nhận cả "correct_option" ("A" | "B" | "C" | "D") và "correct_option_index" (0 | 1 | 2 | 3).
4. Trường "topic" ghi rõ tên chủ đề/mục kiến thức cụ thể của câu hỏi (VD: "Yêu cầu phi chức năng (NFR)", "Quy trình Scrum").
5. Trường "source_doc_name", "source_document_id", "source_page_number" truy vết chính xác tới đoạn tài liệu gốc.
6. Trả về DUY NHẤT một JSON Array hợp lệ (không bọc văn bản thừa ngoài JSON):
[
  {{
    "question_index": {start_index},
    "question_text": "Nội dung câu hỏi...",
    "options": ["Phương án 1", "Phương án 2", "Phương án 3", "Phương án 4"],
    "correct_option": "B",
    "correct_option_index": 1,
    "explanation": "Giải thích ngắn gọn vì sao đúng dựa trên trang tài liệu...",
    "topic": "Tên chủ đề kiến thức",
    "source_doc_name": "Ten_tai_lieu.pdf",
    "source_document_id": 1,
    "source_page_number": 2
  }}
]
"""
        return prompt

    @staticmethod
    def _call_configured_llm(prompt: str) -> Optional[str]:
        """
        Calls OpenAI or Gemini with larger token budget suitable for a 10-question JSON batch.
        Returns None when LLM_PROVIDER is 'mock', in TESTING mode, or if network/API fails.
        """
        if os.environ.get("TESTING") == "1":
            return None

        provider = settings.LLM_PROVIDER.lower()
        system_msg = (
            "Bạn là hệ thống biên soạn đề thi trắc nghiệm đại học chuẩn xác. "
            "Luôn trả về duy nhất JSON Array hợp lệ đúng cấu trúc yêu cầu."
        )

        if provider == "openai" and settings.OPENAI_API_KEY:
            try:
                with httpx.Client(timeout=60.0) as client:
                    res = client.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": settings.OPENAI_MODEL or "gpt-4o-mini",
                            "temperature": 0.25,
                            "max_tokens": 4000,
                            "messages": [
                                {"role": "system", "content": system_msg},
                                {"role": "user", "content": prompt},
                            ],
                        },
                    )
                    if res.status_code == 200:
                        return res.json()["choices"][0]["message"]["content"]
            except Exception:
                return None

        if provider == "gemini" and settings.GEMINI_API_KEY:
            try:
                gemini_model = settings.GEMINI_MODEL or "gemini-2.0-flash"
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent?key={settings.GEMINI_API_KEY}"
                with httpx.Client(timeout=60.0) as client:
                    res = client.post(
                        url,
                        json={
                            "system_instruction": {"parts": [{"text": system_msg}]},
                            "contents": [{"parts": [{"text": prompt}]}],
                            "generationConfig": {"temperature": 0.25, "maxOutputTokens": 4096},
                        },
                    )
                    if res.status_code == 200:
                        candidates = res.json().get("candidates", [])
                        if candidates:
                            return candidates[0].get("content", {}).get("parts", [{}])[0].get("text")
            except Exception:
                return None

        return None

    @staticmethod
    def parse_llm_quiz_response(
        raw_response: str,
        fallback_chunks: Optional[List[DocumentChunk]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Safely parses JSON array from LLM output, stripping markdown code fences,
        repairing trailing commas, and validating 4 distinct options + correct answer.
        """
        cleaned = (raw_response or "").strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)
            cleaned = cleaned.strip()

        # Extract JSON array substring if wrapped in prose
        arr_match = re.search(r"\[[\s\S]*\]", cleaned)
        if arr_match:
            cleaned = arr_match.group(0)
        # Repair trailing commas before ] or }
        cleaned = re.sub(r",\s*([\]\}])", r"\1", cleaned)

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list) and len(parsed) > 0:
                validated: List[Dict[str, Any]] = []
                for idx, item in enumerate(parsed, 1):
                    if not isinstance(item, dict):
                        continue
                    q_text = str(item.get("question_text", "")).strip()
                    raw_opts = item.get("options")
                    if not q_text or not isinstance(raw_opts, list) or len(raw_opts) != 4:
                        continue

                    # Strip accidental leading "A. ", "B) " prefixes inside option text
                    opts = [
                        re.sub(r"^[A-Da-d][\.\)\:\-]\s+", "", str(o).strip())
                        for o in raw_opts
                    ]
                    if any(not o for o in opts) or len({o.lower() for o in opts}) != 4:
                        continue

                    corr_letter = str(item.get("correct_option", "")).strip().upper()
                    corr_idx = item.get("correct_option_index")
                    if corr_letter in LETTER_TO_INDEX:
                        c_idx = LETTER_TO_INDEX[corr_letter]
                    elif isinstance(corr_idx, int) and corr_idx in (0, 1, 2, 3):
                        c_idx = corr_idx
                        corr_letter = INDEX_TO_LETTER[c_idx]
                    else:
                        continue

                    src_doc = str(
                        item.get("source_doc_name")
                        or item.get("source_document")
                        or "Tài liệu môn học"
                    ).strip()
                    src_page = int(item.get("source_page_number") or item.get("source_page") or 1)
                    src_doc_id = int(item.get("source_document_id") or 0)
                    topic = str(item.get("topic") or "").strip() or QuizGenerator.infer_topic_from_text(q_text, src_page)
                    explanation = str(item.get("explanation") or "Đối chiếu trực tiếp từ nội dung bài giảng.").strip()

                    validated.append({
                        "question_index": int(item.get("question_index") or idx),
                        "question_text": q_text,
                        "options": opts,
                        "correct_option": corr_letter,
                        "correct_option_index": c_idx,
                        "explanation": explanation,
                        "topic": topic,
                        "source_document": src_doc,
                        "source_doc_name": src_doc,
                        "source_document_id": src_doc_id,
                        "source_page": max(1, src_page),
                        "source_page_number": max(1, src_page),
                    })
                if validated:
                    return validated
        except Exception:
            pass

        if fallback_chunks:
            return QuizGenerator.generate_questions_from_chunks(
                chunks=fallback_chunks,
                num_questions=min(len(fallback_chunks), 5),
            )
        return []

    @staticmethod
    def _extract_knowledge_facts(chunks: List[DocumentChunk]) -> List[Dict[str, Any]]:
        """
        Extracts granular factual statements across all chunks and pages so even concise
        lecture PDFs (e.g. 5 pages) yield 30+ distinct, traceable academic facts.
        """
        facts: List[Dict[str, Any]] = []
        seen_norm: set[str] = set()

        for ch in chunks:
            doc_name = ch.document.file_name if ch.document else f"Document_{ch.document_id}.pdf"
            topic = QuizGenerator.infer_topic_from_text(ch.content, ch.page_number)

            # Split chunk into sentences and bullet items
            raw_segments = re.split(r"(?<=[\.\!\?])\s+|\n+", ch.content)
            for seg in raw_segments:
                clean = re.sub(r"^[\-\*\•\d\.\)\s]+", "", seg.strip()).strip()
                # Skip pure short headers or tiny fragments
                if len(clean) < 28 or len(clean.split()) < 6:
                    continue
                norm = clean.lower()
                if norm in seen_norm:
                    continue
                seen_norm.add(norm)
                facts.append({
                    "statement": clean if len(clean) <= 220 else clean[:217].rsplit(" ", 1)[0] + "...",
                    "full_snippet": ch.content[:320] + ("..." if len(ch.content) > 320 else ""),
                    "topic": topic,
                    "doc_name": doc_name,
                    "doc_id": ch.document_id,
                    "page_number": ch.page_number,
                    "chunk_index": ch.chunk_index,
                })

            # If a chunk had very long unbroken text, ensure at least 1 fact per chunk
            if not any(f["doc_id"] == ch.document_id and f["chunk_index"] == ch.chunk_index for f in facts):
                clean = ch.content.strip()
                if len(clean) >= 20:
                    facts.append({
                        "statement": clean[:200] + ("..." if len(clean) > 200 else ""),
                        "full_snippet": clean[:320],
                        "topic": topic,
                        "doc_name": doc_name,
                        "doc_id": ch.document_id,
                        "page_number": ch.page_number,
                        "chunk_index": ch.chunk_index,
                    })

        return facts

    @staticmethod
    def _mutate_false_statement(stmt: str, variant: int) -> str:
        """
        Creates realistic academic distractor statements when contrasting statements are needed.
        """
        short = stmt.rstrip(".")
        if len(short) > 135:
            short = short[:132].rsplit(" ", 1)[0] + "..."
        templates = [
            f"Loại bỏ hoàn toàn bước kiểm chứng và không áp dụng nguyên tắc: {short}",
            f"Chỉ áp dụng duy nhất cho hệ thống tĩnh cục bộ, trái ngược với nội dung: {short}",
            f"Thay thế cơ chế chuẩn bằng suy đoán tự do không cần căn cứ đối với: {short}",
            f"Bỏ qua giới hạn kỹ thuật và cho phép truy cập không kiểm soát đối với: {short}",
        ]
        return templates[variant % len(templates)]

    @classmethod
    def _synthesize_grounded_question(
        cls,
        q_idx: int,
        fact: Dict[str, Any],
        all_facts: List[Dict[str, Any]],
        difficulty: str,
        used_questions: set[str],
    ) -> GeneratedQuestionSchema:
        """
        Synthesizes a diverse, strictly validated 4-option MCQ grounded in `fact`
        using recognition, comprehension, application, or negative-EXCEPT templates.
        """
        eff_diff = difficulty
        if difficulty == "mixed":
            eff_diff = ["easy", "medium", "hard"][(q_idx - 1) % 3]

        topic = fact["topic"]
        doc_name = fact["doc_name"]
        page_no = fact["page_number"]
        stmt = fact["statement"]

        # Extract a key subject phrase from statement if possible
        words = stmt.split()
        key_phrase = " ".join(words[: min(6, len(words))]).strip(" ,:;.")

        other_facts = [
            f for f in all_facts
            if f["statement"].lower() != stmt.lower()
        ]

        # Choose question style — use negative ("KHÔNG ĐÚNG") when we have >=3 other true facts and hard mode
        is_negative_style = (eff_diff == "hard" and len(other_facts) >= 3 and q_idx % 2 == 0)

        if is_negative_style:
            stem_candidates = [
                f"Khi phân tích chủ đề \"{topic}\" (tài liệu {doc_name}, trang {page_no}), phát biểu nào sau đây KHÔNG ĐÚNG với nội dung bài giảng?",
                f"Đối chiếu với nội dung tại trang {page_no} ({doc_name}) về \"{topic}\", nhận định nào dưới đây là SAI?",
            ]
            correct_text = cls._mutate_false_statement(stmt, q_idx)
            # 3 true statements from course material serve as the 3 incorrect choices for "which is NOT true"!
            distractors = []
            for offset in range(len(other_facts)):
                cand = other_facts[(q_idx * 3 + offset) % len(other_facts)]["statement"]
                if cand.lower() != correct_text.lower() and cand.lower() not in {d.lower() for d in distractors}:
                    distractors.append(cand)
                if len(distractors) == 3:
                    break
            while len(distractors) < 3:
                distractors.append(f"Nội dung được trình bày tại trang {page_no}: {stmt}")
            explanation = (
                f"Theo tài liệu '{doc_name}' (Trang {page_no}), bài giảng khẳng định: \"{stmt}\". "
                f"Do đó phát biểu phủ định/sai lệch trên là phương án KHÔNG ĐÚNG cần chọn."
            )
        else:
            if eff_diff == "easy":
                stem_candidates = [
                    f"Theo tài liệu {doc_name} (Trang {page_no}) về chủ đề \"{topic}\", phát biểu nào sau đây được nêu ĐÚNG trong bài giảng?",
                    f"Trong phần \"{topic}\" (Trang {page_no} - {doc_name}), nội dung cốt lõi nào dưới đây phản ánh chính xác kiến thức bài giảng?",
                    f"Liên quan đến \"{key_phrase}...\" thuộc chủ đề \"{topic}\" (Trang {page_no}), khẳng định nào sau đây là CHÍNH XÁC?",
                ]
            elif eff_diff == "medium":
                stem_candidates = [
                    f"Khi tìm hiểu về \"{topic}\" trong giáo trình {doc_name} (Trang {page_no}), đặc điểm hoặc cơ chế nào sau đây được mô tả đúng?",
                    f"Dựa trên phân tích về \"{topic}\" tại trang {page_no} ({doc_name}), nhận định nào giải thích đúng nguyên lý của hệ thống/quy trình?",
                    f"Xét khía cạnh \"{key_phrase}...\" trong chủ đề \"{topic}\" (Trang {page_no}), kết luận nào bám sát tài liệu học tập nhất?",
                ]
            else:
                stem_candidates = [
                    f"Vận dụng kiến thức phần \"{topic}\" ({doc_name} - Trang {page_no}), nguyên tắc nào cần tuân thủ đúng theo đặc tả bài giảng?",
                    f"Giả sử nhóm dự án đang rà soát mục \"{topic}\" dựa theo chuẩn tại trang {page_no} ({doc_name}), tiêu chí nào sau đây là ĐÚNG?",
                    f"Khi đối chiếu thực tiễn với đặc tả \"{key_phrase}...\" ở phần \"{topic}\" (Trang {page_no}), phương án nào chuẩn xác nhất?",
                ]

            correct_text = stmt
            distractors = [
                cls._mutate_false_statement(stmt, q_idx),
                cls._mutate_false_statement(stmt, q_idx + 1),
                cls._mutate_false_statement(stmt, q_idx + 2),
            ]
            # Mix in altered statements from other topics so options read naturally
            if other_facts:
                other_stmt = other_facts[(q_idx * 2) % len(other_facts)]["statement"]
                alt = cls._mutate_false_statement(other_stmt, q_idx + 3)
                if alt.lower() != correct_text.lower():
                    distractors[0] = alt

            explanation = (
                f"Căn cứ trực tiếp tại '{doc_name}' (Trang {page_no}, mục {topic}): \"{stmt}\"."
            )

        question_text = stem_candidates[(q_idx - 1) % len(stem_candidates)]
        if question_text.lower() in used_questions:
            question_text = f"[Câu {q_idx} - {topic}] {question_text}"
        used_questions.add(question_text.lower())

        # Ensure 4 strictly unique non-empty options and rotate correct position A/B/C/D
        unique_distractors: List[str] = []
        seen_opts = {correct_text.strip().lower()}
        for d in distractors:
            d_clean = d.strip()
            if d_clean and d_clean.lower() not in seen_opts:
                seen_opts.add(d_clean.lower())
                unique_distractors.append(d_clean)
        fallback_idx = 1
        while len(unique_distractors) < 3:
            extra = f"Phương án giả định số {fallback_idx} không được quy định tại trang {page_no} của tài liệu."
            if extra.lower() not in seen_opts:
                seen_opts.add(extra.lower())
                unique_distractors.append(extra)
            fallback_idx += 1

        target_pos = (q_idx * 3 + page_no) % 4
        options = list(unique_distractors[:3])
        options.insert(target_pos, correct_text.strip())
        corr_letter = INDEX_TO_LETTER[target_pos]

        return GeneratedQuestionSchema(
            question_index=q_idx,
            question_text=question_text,
            options=options,
            correct_option=corr_letter,
            explanation=explanation,
            topic=topic,
            source_doc_name=doc_name,
            source_document_id=fact["doc_id"],
            source_page_number=max(1, int(page_no)),
            source_snippet=fact["full_snippet"],
        )

    @classmethod
    def generate_questions_from_chunks(
        cls,
        chunks: List[DocumentChunk],
        num_questions: int = 20,
        difficulty: str = "mixed",
    ) -> List[Dict[str, Any]]:
        """
        Generates `num_questions` (up to 30) grounded MCQs using:
        1. Stratified sampling across all selected documents and pages.
        2. Multi-batch LLM generation (10 questions per batch) to prevent JSON truncation.
        3. Deduplication across batches + Pydantic validation + deterministic grounded synthesis fallback.
        """
        if not chunks or num_questions <= 0:
            return []

        stratified_chunks = cls.stratified_sample_chunks(chunks, target_count=max(num_questions, len(chunks)))
        all_facts = cls._extract_knowledge_facts(stratified_chunks)
        if not all_facts:
            return []

        validated_questions: List[GeneratedQuestionSchema] = []
        used_questions: set[str] = set()
        previous_summaries: List[str] = []

        # Split into batches of <= 10 questions (e.g. 20 -> [10, 10], 25 -> [10, 10, 5], 30 -> [10, 10, 10])
        remaining = num_questions
        batch_idx = 0
        while remaining > 0:
            current_batch_size = min(cls.BATCH_SIZE, remaining)
            start_q_index = len(validated_questions) + 1

            # Select stratified chunk slice for this batch
            slice_start = (batch_idx * cls.BATCH_SIZE) % len(stratified_chunks)
            batch_chunks = [
                stratified_chunks[(slice_start + k) % len(stratified_chunks)]
                for k in range(min(12, len(stratified_chunks)))
            ]

            prompt = cls.build_quiz_prompt(
                chunks=batch_chunks,
                num_questions=current_batch_size,
                difficulty=difficulty,
                previous_questions=previous_summaries,
                start_index=start_q_index,
            )

            raw_llm = cls._call_configured_llm(prompt)
            if raw_llm:
                parsed_items = cls.parse_llm_quiz_response(raw_llm, fallback_chunks=None)
                for item in parsed_items:
                    if len(validated_questions) >= start_q_index + current_batch_size - 1:
                        break
                    q_norm = item["question_text"].strip().lower()
                    if q_norm in used_questions:
                        continue
                    # Match chunk metadata for snippet & verified document_id
                    matched_chunk = next(
                        (
                            c for c in batch_chunks
                            if c.page_number == item["source_page_number"]
                        ),
                        batch_chunks[0],
                    )
                    doc_id = item["source_document_id"] or matched_chunk.document_id
                    doc_name = (
                        matched_chunk.document.file_name
                        if matched_chunk.document
                        else item["source_doc_name"]
                    )
                    try:
                        schema_obj = GeneratedQuestionSchema(
                            question_index=len(validated_questions) + 1,
                            question_text=item["question_text"],
                            options=item["options"],
                            correct_option=item["correct_option"],
                            explanation=item["explanation"],
                            topic=item["topic"],
                            source_doc_name=doc_name,
                            source_document_id=doc_id,
                            source_page_number=item["source_page_number"],
                            source_snippet=matched_chunk.content[:320],
                        )
                        used_questions.add(q_norm)
                        previous_summaries.append(f"[{schema_obj.topic}] {schema_obj.question_text}")
                        validated_questions.append(schema_obj)
                    except Exception:
                        continue

            # Fill remaining slots in this batch deterministically from stratified facts
            while len(validated_questions) < start_q_index + current_batch_size - 1:
                next_q_idx = len(validated_questions) + 1
                fact = all_facts[(next_q_idx - 1) % len(all_facts)]
                schema_obj = cls._synthesize_grounded_question(
                    q_idx=next_q_idx,
                    fact=fact,
                    all_facts=all_facts,
                    difficulty=difficulty,
                    used_questions=used_questions,
                )
                previous_summaries.append(f"[{schema_obj.topic}] {schema_obj.question_text}")
                validated_questions.append(schema_obj)

            remaining -= current_batch_size
            batch_idx += 1

        # Convert validated Pydantic schemas to dicts ready for DB persistence
        results: List[Dict[str, Any]] = []
        for q in validated_questions[:num_questions]:
            results.append({
                "question_index": q.question_index,
                "question_text": q.question_text,
                "options": q.options,
                "correct_option": q.correct_option,
                "correct_option_index": q.correct_option_index,
                "explanation": q.explanation,
                "topic": q.topic,
                "source_document": q.source_doc_name,
                "source_doc_name": q.source_doc_name,
                "source_document_id": q.source_document_id,
                "source_page": q.source_page_number,
                "source_page_number": q.source_page_number,
                "source_snippet": q.source_snippet,
            })
        return results
