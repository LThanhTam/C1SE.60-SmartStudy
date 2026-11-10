import json
import re
from typing import List, Dict, Any, Optional

from app.models.document import DocumentChunk


class QuizGenerator:
    @staticmethod
    def build_quiz_prompt(
        chunks: List[DocumentChunk],
        num_questions: int = 5,
    ) -> str:
        """
        Builds a structured prompt instructing the LLM to generate multiple-choice questions
        strictly grounded in the provided course document chunks.
        """
        context_items = []
        for idx, chunk in enumerate(chunks[:10]):
            doc_name = chunk.document.file_name if chunk.document else f"Doc_{chunk.document_id}"
            context_items.append(
                f"[Tài liệu: {doc_name} | Trang: {chunk.page_number}]\n{chunk.content}"
            )
        combined_context = "\n\n---\n\n".join(context_items)

        prompt = f"""Bạn là chuyên gia khảo thí và sư phạm đại học môn Kỹ thuật Phần mềm (CMU-SE).
Dựa DUY NHẤT vào nội dung các đoạn tài liệu bài giảng dưới đây, hãy tạo đúng {num_questions} câu hỏi trắc nghiệm khách quan (MCQ) để sinh viên ôn tập.

NỘI DUNG TÀI LIỆU HỌC TẬP:
{combined_context}

QUY TẮC BẮT BUỘC:
1. 100% nội dung câu hỏi và đáp án phải dựa trực tiếp vào tài liệu bài giảng trên, tuyệt đối không bịa đặt hoặc hỏi kiến thức ngoài tài liệu.
2. Mỗi câu hỏi phải có đúng 4 phương án lựa chọn: A, B, C, D (mảng 'options' gồm đúng 4 chuỗi).
3. Chỉ có DUY NHẤT 1 phương án đúng, chỉ số đáp án đúng được ghi nhận trong 'correct_option_index' (0 cho A, 1 cho B, 2 cho C, 3 cho D).
4. Phải có lời giải thích cặn kẽ tại trường 'explanation', trích dẫn rõ câu văn trong tài liệu và ghi rõ trang bài giảng tại trường 'source_page'.
5. Trả về kết quả DUY NHẤT là một JSON Array hợp lệ, không bọc thêm lời dẫn nào ngoài JSON:
[
  {{
    "question_text": "Câu hỏi...",
    "options": ["Lựa chọn A", "Lựa chọn B", "Lựa chọn C", "Lựa chọn D"],
    "correct_option_index": 0,
    "explanation": "Giải thích chi tiết...",
    "source_document": "Tên tài liệu",
    "source_page": 1
  }}
]
"""
        return prompt

    @staticmethod
    def parse_llm_quiz_response(
        raw_response: str,
        fallback_chunks: Optional[List[DocumentChunk]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Safely parses JSON array from LLM response, stripping markdown fences and repairing common JSON syntax flaws.
        Falls back to rule-based generation if parsing fails.
        """
        cleaned = raw_response.strip()
        # Remove markdown code blocks if present
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\s*```$", "", cleaned)
            cleaned = cleaned.strip()

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, list) and len(parsed) > 0:
                validated = []
                for item in parsed:
                    if (
                        isinstance(item, dict)
                        and "question_text" in item
                        and "options" in item
                        and isinstance(item["options"], list)
                        and len(item["options"]) == 4
                        and "correct_option_index" in item
                        and item["correct_option_index"] in [0, 1, 2, 3]
                    ):
                        validated.append({
                            "question_text": str(item["question_text"]),
                            "options": [str(opt) for opt in item["options"]],
                            "correct_option_index": int(item["correct_option_index"]),
                            "explanation": str(item.get("explanation", "Giải thích theo bài giảng môn học.")),
                            "source_document": str(item.get("source_document", "Tài liệu môn học")),
                            "source_page": int(item.get("source_page", 1)),
                        })
                if validated:
                    return validated
        except Exception:
            pass

        # Fallback to chunk extractor if parsing was unsuccessful
        if fallback_chunks:
            return QuizGenerator.generate_questions_from_chunks(fallback_chunks)
        return []

    @staticmethod
    def generate_questions_from_chunks(
        chunks: List[DocumentChunk],
        num_questions: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Generates grounded multiple-choice questions directly from course document chunks.
        """
        if not chunks:
            return []

        questions: List[Dict[str, Any]] = []
        step = max(1, len(chunks) // num_questions)

        for i in range(min(num_questions, len(chunks))):
            chunk = chunks[(i * step) % len(chunks)]
            text = chunk.content.strip()
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]
            
            if not sentences:
                continue

            core_sentence = sentences[0]
            # Formulate realistic question based on content
            question_text = f"Theo bài giảng (trang {chunk.page_number}), phát biểu nào sau đây là ĐÚNG nhất?"
            
            correct_opt = core_sentence
            distractor_1 = f"Hệ thống không yêu cầu tuân thủ nguyên tắc {core_sentence[:30]}..."
            distractor_2 = "Khái niệm này chỉ áp dụng trong các hệ thống phần mềm đơn giản không có bảo mật."
            distractor_3 = "Không có mối liên hệ nào giữa các thành phần kiến trúc này."

            options = [
                correct_opt,
                distractor_1,
                distractor_2,
                distractor_3,
            ]
            
            # Use chunk index to rotate correct answer index (0, 1, 2, 3)
            correct_idx = i % 4
            # Swap correct_opt with options[correct_idx]
            options[0], options[correct_idx] = options[correct_idx], options[0]

            explanation = (
                f"Đáp án chính xác được nêu rõ tại tài liệu '{chunk.document.file_name if chunk.document else 'Bài giảng'}' "
                f"(Trang {chunk.page_number}): \"{core_sentence}\"."
            )

            questions.append({
                "question_text": question_text,
                "options": options,
                "correct_option_index": correct_idx,
                "explanation": explanation,
                "source_document": chunk.document.file_name if chunk.document else "Tài liệu môn học",
                "source_page": chunk.page_number,
            })

        return questions
