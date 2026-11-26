import json
import re
from typing import List, Dict, Any, Optional

from app.models.document import DocumentChunk


class QuizGenerator:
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
