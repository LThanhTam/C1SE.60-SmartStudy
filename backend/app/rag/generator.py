import abc
import os
import re
import time
from typing import List, Dict, Any, Optional
import httpx

from app.config import settings
from app.schemas.chat import CitationItem
from app.rag.retriever import RetrievedChunk
from app.rag.prompt_builder import GroundedPromptBuilder, INSUFFICIENT_INFO_MESSAGE
from app.rag.embedder import STOPWORDS


class LLMServiceError(Exception):
    def __init__(self, message: str, error_code: str = "LLM_ERROR", status_code: int = 503):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


class BaseLLMService(abc.ABC):
    @abc.abstractmethod
    def generate_response(self, system_instruction: str, user_prompt: str) -> str:
        pass


class GroundedMockLLMService(BaseLLMService):
    """
    Deterministic grounded extractive synthesizer for automated test suites and offline mode.
    Directly extracts and synthesizes actual sentences from candidate chunks without hardcoding.
    """
    def generate_response(
        self,
        system_instruction: str,
        user_prompt: str,
        chunks: Optional[List[RetrievedChunk]] = None
    ) -> str:
        # Check if user prompt indicates no context
        if not chunks or "Không có đoạn văn bản nào được tìm thấy phù hợp" in user_prompt:
            return INSUFFICIENT_INFO_MESSAGE

        # Extract query
        query_match = re.search(r"CÂU HỎI CỦA SINH VIÊN:\s*\n(.*?)\n\nHƯỚNG DẪN", user_prompt, re.DOTALL)
        query = query_match.group(1).strip() if query_match else ""

        # Select the candidate chunk with highest keyword overlap
        q_words = set(re.findall(r"\w+", query.lower())) - STOPWORDS
        best_chunk = chunks[0]
        best_ov = -1
        best_idx = 1
        for i, c in enumerate(chunks, 1):
            c_words = set(re.findall(r"\w+", c.text.lower()))
            ov = len(q_words & c_words)
            if ov > best_ov:
                best_ov = ov
                best_chunk = c
                best_idx = i

        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", best_chunk.text) if len(s.strip()) > 15]
        synthesis = " ".join(sentences[:3]) if sentences else best_chunk.text[:250]

        answer = (
            f"Dựa trên tài liệu bài giảng môn học, đối với vấn đề '{query}':\n\n"
            f"{synthesis} [{best_idx}]"
        )
        return answer


class OpenAILLMService(BaseLLMService):
    def __init__(self, api_key: str, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model or settings.OPENAI_MODEL or "gpt-4o-mini"

    def generate_response(self, system_instruction: str, user_prompt: str) -> str:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt}
            ]
        }
        try:
            with httpx.Client(timeout=45.0) as client:
                res = client.post(url, headers=headers, json=payload)
                if res.status_code != 200:
                    raise LLMServiceError(
                        f"Lỗi gọi OpenAI API (HTTP {res.status_code}): {res.text}",
                        error_code="OPENAI_API_ERROR",
                        status_code=502
                    )
                data = res.json()
                return data["choices"][0]["message"]["content"] or ""
        except httpx.RequestError as e:
            raise LLMServiceError(
                f"Không thể kết nối đến OpenAI API: {str(e)}",
                error_code="OPENAI_NETWORK_ERROR",
                status_code=503
            )


class GeminiLLMService(BaseLLMService):
    def __init__(self, api_key: str, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model or settings.GEMINI_MODEL or "gemini-2.0-flash"

    def generate_response(self, system_instruction: str, user_prompt: str) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        payload = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": 0.1, "maxOutputTokens": 1024}
        }
        try:
            with httpx.Client(timeout=45.0) as client:
                res = client.post(url, json=payload)
                if res.status_code != 200:
                    raise LLMServiceError(
                        f"Lỗi gọi Gemini API (HTTP {res.status_code}): {res.text}",
                        error_code="GEMINI_API_ERROR",
                        status_code=502
                    )
                data = res.json()
                candidates = data.get("candidates", [])
                if candidates and "content" in candidates[0] and "parts" in candidates[0]["content"]:
                    return candidates[0]["content"]["parts"][0].get("text", "")
                return ""
        except httpx.RequestError as e:
            raise LLMServiceError(
                f"Không thể kết nối đến Gemini API: {str(e)}",
                error_code="GEMINI_NETWORK_ERROR",
                status_code=503
            )


class GroundedAnswerGenerator:
    def __init__(self, llm_service: Optional[BaseLLMService] = None):
        self.llm_service = llm_service or self._resolve_llm_service()

    def _resolve_llm_service(self) -> BaseLLMService:
        provider = settings.LLM_PROVIDER.lower()

        if provider == "openai":
            if not settings.OPENAI_API_KEY:
                if os.environ.get("TESTING") == "1":
                    return GroundedMockLLMService()
                raise LLMServiceError(
                    "Hệ thống chưa được cấu hình OPENAI_API_KEY trong file backend/.env. Vui lòng thêm API Key để hệ thống sinh câu trả lời AI.",
                    error_code="OPENAI_API_KEY_MISSING",
                    status_code=503
                )
            return OpenAILLMService(api_key=settings.OPENAI_API_KEY)

        if provider == "gemini":
            if not settings.GEMINI_API_KEY:
                if os.environ.get("TESTING") == "1":
                    return GroundedMockLLMService()
                raise LLMServiceError(
                    "Hệ thống chưa được cấu hình GEMINI_API_KEY trong file backend/.env. Vui lòng thêm API Key để hệ thống sinh câu trả lời AI.",
                    error_code="GEMINI_API_KEY_MISSING",
                    status_code=503
                )
            return GeminiLLMService(api_key=settings.GEMINI_API_KEY)

        # Default fallback to extractive mock for offline / testing
        return GroundedMockLLMService()

    def generate(self, query: str, chunks: List[RetrievedChunk]) -> Dict[str, Any]:
        start_time = time.perf_counter()

        # 1. Fallback if no relevant chunks found (Cosine threshold rejection)
        if not chunks:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            return {
                "text": INSUFFICIENT_INFO_MESSAGE,
                "citations": [],
                "has_insufficient_info": True,
                "latency_ms": elapsed_ms,
            }

        # 2. Build prompt
        system_instruction = GroundedPromptBuilder.SYSTEM_INSTRUCTION
        user_prompt = GroundedPromptBuilder.build_user_prompt(query, chunks)

        # 3. Call LLM
        if isinstance(self.llm_service, GroundedMockLLMService):
            raw_text = self.llm_service.generate_response(system_instruction, user_prompt, chunks=chunks).strip()
        else:
            raw_text = self.llm_service.generate_response(system_instruction, user_prompt).strip()
        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

        # 4. Check for insufficient info keywords
        has_insufficient = (
            raw_text.strip() == INSUFFICIENT_INFO_MESSAGE
            or raw_text.strip().startswith(INSUFFICIENT_INFO_MESSAGE)
        )

        if has_insufficient:
            return {
                "text": INSUFFICIENT_INFO_MESSAGE,
                "citations": [],
                "has_insufficient_info": True,
                "latency_ms": elapsed_ms,
            }

        # Clean duplicate citation badge artifacts (e.g. "[Nguồn 1]" -> "[1]", "[1] 1." -> "[1]", "[1][1]" -> "[1]")
        raw_text = re.sub(r"\[Nguồn\s*(\d+)\]", r"[\1]", raw_text, flags=re.IGNORECASE)
        raw_text = re.sub(r"\[(\d+)\]\s*\1\.", r"[\1]", raw_text)
        raw_text = re.sub(r"\[(\d+)\]\s*\[\1\]", r"[\1]", raw_text)
        raw_text = re.sub(r"\[(\d+)\]\s*\[[^\n\r\[\]]+?[-–,]\s*Trang\s*\d+\]", r"[\1]", raw_text)

        # 5. Extract and map citations strictly to retrieved chunks (NotebookLM 1-indexed citations)
        citations: List[CitationItem] = []
        for idx, c in enumerate(chunks, 1):
            snippet_clean = c.text.strip()
            if len(snippet_clean) > 300:
                snippet_clean = snippet_clean[:300] + "..."
            citations.append(
                CitationItem(
                    index=idx,
                    document_id=c.document_id,
                    document_name=c.doc_name,
                    page_number=c.page_number,
                    chunk_index=c.chunk_index,
                    snippet=snippet_clean,
                    similarity_score=c.similarity_score,
                )
            )

        return {
            "text": raw_text,
            "citations": [c.model_dump() for c in citations],
            "has_insufficient_info": False,
            "latency_ms": elapsed_ms,
        }
