import abc
import json
import logging
import os
import re
import time
from typing import List, Dict, Any, Optional, Generator
import httpx

from app.config import settings
from app.schemas.chat import CitationItem
from app.rag.retriever import RetrievedChunk
from app.rag.prompt_builder import GroundedPromptBuilder, INSUFFICIENT_INFO_MESSAGE
from app.rag.embedder import STOPWORDS, strip_vietnamese_accents

logger = logging.getLogger(__name__)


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

    def stream_response(self, system_instruction: str, user_prompt: str) -> Generator[str, None, None]:
        yield self.generate_response(system_instruction, user_prompt)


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

        # Select the candidate chunk combining lexical + bigram + dense similarity score
        q_words = set(re.findall(r"\w+", query.lower())) - STOPWORDS
        q_folded_list = [t for t in re.findall(r"\w+", strip_vietnamese_accents(query)) if t not in STOPWORDS]
        q_folded = set(q_folded_list)
        q_bgs = [q_folded_list[i] + " " + q_folded_list[i + 1] for i in range(len(q_folded_list) - 1)]

        best_chunk = chunks[0]
        best_score = -1.0
        best_idx = 1
        for i, c in enumerate(chunks, 1):
            c_words = set(re.findall(r"\w+", c.text.lower()))
            c_folded_text = strip_vietnamese_accents(c.text)
            c_folded = set(re.findall(r"\w+", c_folded_text))
            exact_ov = len(q_words & c_words)
            folded_ov = len(q_folded & c_folded)
            bg_ov = sum(1 for bg in q_bgs if bg in c_folded_text)
            combined_score = (
                float(c.similarity_score or 0.0) * 100.0
                + bg_ov * 0.5
                + exact_ov * 0.1
                + folded_ov * 0.05
            )
            if combined_score > best_score:
                best_score = combined_score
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
    def __init__(
        self,
        api_key: str,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.api_key = api_key
        self.model = model or settings.OPENAI_MODEL or "gpt-4o-mini"
        raw_base = (base_url or settings.OPENAI_BASE_URL or "https://api.openai.com/v1").strip().rstrip("/")
        self.chat_url = raw_base if raw_base.endswith("/chat/completions") else f"{raw_base}/chat/completions"

    def generate_response(
        self,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        timeout: float = 60.0,
    ) -> str:
        url = self.chat_url
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload: Dict[str, Any] = {
            "model": self.model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt}
            ]
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        try:
            with httpx.Client(timeout=timeout) as client:
                res = client.post(url, headers=headers, json=payload)
                if res.status_code != 200:
                    logger.warning("OpenAI API returned HTTP %s", res.status_code)
                    raise LLMServiceError(
                        f"Lỗi gọi OpenAI API (HTTP {res.status_code}). Vui lòng thử lại sau.",
                        error_code="OPENAI_API_ERROR",
                        status_code=502
                    )
                data = res.json()
                choices = data.get("choices") or []
                if not choices:
                    return ""
                message = choices[0].get("message") or {}
                return message.get("content") or ""
        except httpx.RequestError as e:
            logger.warning("OpenAI API request error: %s", type(e).__name__)
            raise LLMServiceError(
                "Không thể kết nối đến OpenAI API. Vui lòng thử lại sau.",
                error_code="OPENAI_NETWORK_ERROR",
                status_code=503
            )

    def stream_response(
        self,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.1,
        timeout: float = 60.0,
    ) -> Generator[str, None, None]:
        url = self.chat_url
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "temperature": temperature,
            "stream": True,
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=timeout) as client:
                with client.stream("POST", url, headers=headers, json=payload) as res:
                    if res.status_code != 200:
                        logger.warning("OpenAI stream returned HTTP %s", res.status_code)
                        raise LLMServiceError(
                            f"Lỗi gọi OpenAI API (HTTP {res.status_code}). Vui lòng thử lại sau.",
                            error_code="OPENAI_API_ERROR",
                            status_code=502,
                        )
                    for line in res.iter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        raw = line[5:].strip()
                        if raw == "[DONE]":
                            break
                        try:
                            chunk = json.loads(raw)
                            delta = chunk["choices"][0].get("delta", {}).get("content")
                            if delta:
                                yield delta
                        except (KeyError, IndexError, json.JSONDecodeError):
                            continue
        except httpx.RequestError as e:
            logger.warning("OpenAI stream request error: %s", type(e).__name__)
            raise LLMServiceError(
                "Không thể kết nối đến OpenAI API. Vui lòng thử lại sau.",
                error_code="OPENAI_NETWORK_ERROR",
                status_code=503,
            )


class GeminiLLMService(BaseLLMService):
    def __init__(self, api_key: str, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model or settings.GEMINI_MODEL or "gemini-3.5-flash-lite"

    def generate_response(
        self,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        timeout: float = 45.0,
    ) -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens or 1024}
        }
        try:
            with httpx.Client(timeout=timeout) as client:
                res = client.post(url, headers=headers, json=payload)
                if res.status_code != 200:
                    logger.warning("Gemini API returned HTTP %s", res.status_code)
                    raise LLMServiceError(
                        f"Lỗi gọi Gemini API (HTTP {res.status_code}). Vui lòng thử lại sau.",
                        error_code="GEMINI_API_ERROR",
                        status_code=502
                    )
                data = res.json()
                candidates = data.get("candidates") or []
                if candidates:
                    parts = (candidates[0].get("content") or {}).get("parts") or []
                    return "".join(p.get("text", "") for p in parts if isinstance(p, dict))
                return ""
        except httpx.RequestError as e:
            logger.warning("Gemini API request error: %s", type(e).__name__)
            raise LLMServiceError(
                "Không thể kết nối đến Gemini API. Vui lòng thử lại sau.",
                error_code="GEMINI_NETWORK_ERROR",
                status_code=503
            )

    def stream_response(
        self,
        system_instruction: str,
        user_prompt: str,
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        timeout: float = 45.0,
    ) -> Generator[str, None, None]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:streamGenerateContent?alt=sse"
        headers = {
            "x-goog-api-key": self.api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens or 1024},
        }
        try:
            with httpx.Client(timeout=timeout) as client:
                with client.stream("POST", url, headers=headers, json=payload) as res:
                    if res.status_code != 200:
                        logger.warning("Gemini stream returned HTTP %s", res.status_code)
                        raise LLMServiceError(
                            f"Lỗi gọi Gemini API (HTTP {res.status_code}). Vui lòng thử lại sau.",
                            error_code="GEMINI_API_ERROR",
                            status_code=502,
                        )
                    for line in res.iter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        raw = line[5:].strip()
                        try:
                            chunk = json.loads(raw)
                            candidates = chunk.get("candidates", [])
                            if candidates:
                                parts = candidates[0].get("content", {}).get("parts", [])
                                text_piece = "".join(p.get("text", "") for p in parts)
                                if text_piece:
                                    yield text_piece
                        except json.JSONDecodeError:
                            continue
        except httpx.RequestError as e:
            logger.warning("Gemini stream request error: %s", type(e).__name__)
            raise LLMServiceError(
                "Không thể kết nối đến Gemini API. Vui lòng thử lại sau.",
                error_code="GEMINI_NETWORK_ERROR",
                status_code=503,
            )


def call_configured_llm(
    system_instruction: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 1024,
    timeout: float = 45.0,
) -> Optional[str]:
    """
    Shared non-throwing helper for auxiliary LLM tasks (quiz generation, study advice).
    Returns None when TESTING=1, provider is 'mock', API key is missing, or call fails.
    """
    if os.environ.get("TESTING") == "1":
        return None

    provider = settings.LLM_PROVIDER.lower()
    try:
        if provider == "openai" and settings.OPENAI_API_KEY:
            return OpenAILLMService(api_key=settings.OPENAI_API_KEY).generate_response(
                system_instruction,
                user_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=timeout,
            )
        if provider == "gemini" and settings.GEMINI_API_KEY:
            return GeminiLLMService(api_key=settings.GEMINI_API_KEY).generate_response(
                system_instruction,
                user_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=timeout,
            )
    except Exception as exc:
        logger.warning("call_configured_llm failed (%s): %s", provider, exc)
    return None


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

    def _finalize_answer(self, raw_text: str, chunks: List[RetrievedChunk], elapsed_ms: float) -> Dict[str, Any]:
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

        # Extract and map citations strictly to retrieved chunks (NotebookLM 1-indexed citations)
        citations: List[CitationItem] = []
        for idx, c in enumerate(chunks, 1):
            citations.append(
                CitationItem(
                    index=idx,
                    document_id=c.document_id,
                    document_name=c.doc_name,
                    page_number=c.page_number,
                    chunk_index=c.chunk_index,
                    snippet=c.text.strip(),
                    similarity_score=c.similarity_score,
                )
            )

        return {
            "text": raw_text,
            "citations": [c.model_dump() for c in citations],
            "has_insufficient_info": False,
            "latency_ms": elapsed_ms,
        }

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
        return self._finalize_answer(raw_text, chunks, elapsed_ms)

    def stream_generate(self, query: str, chunks: List[RetrievedChunk]) -> Generator[Dict[str, Any], None, None]:
        start_time = time.perf_counter()
        if not chunks:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            yield {
                "type": "done",
                "text": INSUFFICIENT_INFO_MESSAGE,
                "citations": [],
                "has_insufficient_info": True,
                "latency_ms": elapsed_ms,
            }
            return

        if isinstance(self.llm_service, GroundedMockLLMService):
            res = self.generate(query=query, chunks=chunks)
            words = res["text"].split(" ")
            for idx, w in enumerate(words):
                yield {"type": "token", "token": w + (" " if idx < len(words) - 1 else "")}
            yield {"type": "done", **res}
            return

        system_instruction = GroundedPromptBuilder.SYSTEM_INSTRUCTION
        user_prompt = GroundedPromptBuilder.build_user_prompt(query, chunks)
        parts: List[str] = []
        for delta in self.llm_service.stream_response(system_instruction, user_prompt):
            if delta:
                parts.append(delta)
                yield {"type": "token", "token": delta}

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        final_res = self._finalize_answer("".join(parts).strip(), chunks, elapsed_ms)
        yield {"type": "done", **final_res}
