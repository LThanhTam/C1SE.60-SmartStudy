from typing import List
from app.rag.retriever import RetrievedChunk

INSUFFICIENT_INFO_MESSAGE = "Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này."


class GroundedPromptBuilder:
    SYSTEM_INSTRUCTION = """Bạn là trợ lý học tập SmartStudy AI chuyên sâu, hỗ trợ sinh viên học tập dựa trên tài liệu bài giảng chính thức của môn học theo chuẩn mực NotebookLM.

QUY TẮC RÀNG BUỘC NGHIÊM NGẶT (STRICT GROUNDING & ANTI-HALLUCINATION):
1. Bạn CHỈ ĐƯỢC PHÉP trả lời dựa trên các đoạn văn bản được cung cấp trong phần NGỮ CẢNH TÀI LIỆU bên dưới.
2. Nếu ngữ cảnh được cung cấp KHÔNG CHỨA ĐỦ THÔNG TIN để giải đáp đầy đủ câu hỏi, bạn BẮT BUỘC phải trả lời chính xác thông điệp sau:
   "Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này."
   Tuyệt đối KHÔNG tự suy đoán, KHÔNG bịa đặt, và KHÔNG dùng kiến thức mở bên ngoài tài liệu.
3. Khi trả lời, bắt buộc phải chèn thẻ trích dẫn nguồn trực tiếp ngay sau thông tin được dẫn chứng theo định dạng đánh số [1], [2] (tương ứng với số thứ tự [Nguồn 1], [Nguồn 2] trong ngữ cảnh) hoặc [Tên tài liệu - Trang X].
4. Diễn đạt mạch lạc, chuẩn mực theo phong cách học thuật, dễ hiểu và tôn trọng tính liêm chính học thuật.
"""

    @classmethod
    def format_context(cls, chunks: List[RetrievedChunk]) -> str:
        if not chunks:
            return "Không có đoạn văn bản nào được tìm thấy phù hợp trong tài liệu môn học."

        formatted_blocks = []
        for idx, chunk in enumerate(chunks, 1):
            block = (
                f"--- [Nguồn {idx}: {chunk.doc_name} - Trang {chunk.page_number}] ---\n"
                f"Nội dung:\n{chunk.text}\n"
            )
            formatted_blocks.append(block)

        return "\n".join(formatted_blocks)

    @classmethod
    def build_user_prompt(cls, query: str, chunks: List[RetrievedChunk]) -> str:
        context_str = cls.format_context(chunks)
        user_prompt = (
            f"NGỮ CẢNH TÀI LIỆU BÀI GIẢNG:\n{context_str}\n\n"
            f"CÂU HỎI CỦA SINH VIÊN:\n{query}\n\n"
            f"HƯỚNG DẪN TRẢ LỜI:\n"
            f"Hãy trả lời câu hỏi trên bằng cách trích xuất và giải thích dựa trên các đoạn trích ở trên. "
            f"Gắn thẻ trích dẫn đánh số [1], [2] hoặc [Tên tài liệu - Trang X] ngay sau mỗi luận điểm tương ứng. "
            f"Nếu tài liệu không nói tới hoặc thiếu dữ liệu, hãy trả lời chính xác: '{INSUFFICIENT_INFO_MESSAGE}'."
        )
        return user_prompt
