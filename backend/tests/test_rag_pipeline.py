import os
import pytest

from app.rag.extractor import PageTrackedExtractor
from app.rag.chunker import RecursivePageChunker
from app.rag.embedder import LocalDeterministicEmbeddingService
from app.rag.vector_store import ChromaVectorStore
from app.rag.retriever import CourseScopedRetriever
from app.rag.prompt_builder import GroundedPromptBuilder, INSUFFICIENT_INFO_MESSAGE
from app.rag.generator import GroundedAnswerGenerator


@pytest.fixture
def populated_vector_store(tmp_path):
    chroma_dir = str(tmp_path / "rag_chroma")
    vs = ChromaVectorStore(persist_dir=chroma_dir)
    embedder = LocalDeterministicEmbeddingService()

    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    pages = PageTrackedExtractor.extract_pages(pdf_path)
    chunker = RecursivePageChunker(chunk_size=400, chunk_overlap=50)

    # Ingest for Course 1
    chunks_c1 = chunker.chunk_pages(pages, course_id=1, document_id=101, doc_name="SE_Course.pdf")
    emb_c1 = embedder.embed_documents([c.text for c in chunks_c1])
    vs.add_chunks(chunks_c1, emb_c1)

    # Ingest unrelated data for Course 2
    dummy_pages = [{"page_number": 1, "text": "Hóa học hữu cơ: Cấu trúc phân tử benzen và liên kết đôi carbon."}]
    chunks_c2 = chunker.chunk_pages(dummy_pages, course_id=2, document_id=202, doc_name="Chemistry.pdf")
    emb_c2 = embedder.embed_documents([c.text for c in chunks_c2])
    vs.add_chunks(chunks_c2, emb_c2)

    return vs, embedder


def test_course_scoped_isolation(populated_vector_store):
    vs, embedder = populated_vector_store
    retriever = CourseScopedRetriever(vector_store=vs, embedder=embedder)

    # Query course 1 for SE concepts
    res_c1 = retriever.retrieve(
        query="Yêu cầu chức năng và phi chức năng",
        course_id=1,
        top_k=3,
        threshold=0.3,
    )
    assert len(res_c1) > 0
    for chunk in res_c1:
        assert chunk.doc_name == "SE_Course.pdf"
        assert chunk.document_id == 101

    # Query course 2 for SE concepts -> must NOT return course 1 documents!
    res_c2 = retriever.retrieve(
        query="Yêu cầu chức năng và phi chức năng",
        course_id=2,
        top_k=3,
        threshold=0.3,
    )
    for chunk in res_c2:
        assert chunk.doc_name != "SE_Course.pdf"
        assert chunk.document_id != 101


def test_grounded_answer_with_traceable_citation(populated_vector_store):
    vs, embedder = populated_vector_store
    retriever = CourseScopedRetriever(vector_store=vs, embedder=embedder)
    generator = GroundedAnswerGenerator()

    # Query about Scrum roles
    query = "Vai trò của Product Owner và Scrum Master là gì?"
    chunks = retriever.retrieve(query=query, course_id=1, top_k=3, threshold=0.3)
    assert len(chunks) > 0

    ans = generator.generate(query=query, chunks=chunks)
    assert ans["has_insufficient_info"] is False
    assert len(ans["citations"]) > 0
    assert ans["latency_ms"] >= 0

    # Verify citation fields
    cit = ans["citations"][0]
    assert cit["document_name"] == "SE_Course.pdf"
    assert cit["page_number"] in [1, 2, 3, 4, 5]
    assert len(cit["snippet"]) > 10


def test_insufficient_information_fallback(populated_vector_store):
    vs, embedder = populated_vector_store
    retriever = CourseScopedRetriever(vector_store=vs, embedder=embedder)
    generator = GroundedAnswerGenerator()

    # Query completely outside course materials
    query = "Công thức tính gia tốc trọng trường của Trái Đất là bao nhiêu?"
    chunks = retriever.retrieve(query=query, course_id=1, top_k=3, threshold=0.85)

    ans = generator.generate(query=query, chunks=chunks)
    assert ans["has_insufficient_info"] is True
    assert INSUFFICIENT_INFO_MESSAGE in ans["text"]
    assert len(ans["citations"]) == 0


def test_selected_document_ids_scoping(populated_vector_store):
    """
    Test NotebookLM source selection: queries scoped strictly to selected document IDs.
    """
    vs, embedder = populated_vector_store
    retriever = CourseScopedRetriever(vector_store=vs, embedder=embedder)

    # 1. Scoped to document 101 -> returns chunks from doc 101
    res = retriever.retrieve(
        query="Yêu cầu hệ thống",
        course_id=1,
        selected_document_ids=[101],
        threshold=0.2,
    )
    assert len(res) > 0
    for chunk in res:
        assert chunk.document_id == 101

    # 2. Scoped to a document that doesn't exist -> 0 chunks
    res_empty = retriever.retrieve(
        query="Yêu cầu hệ thống",
        course_id=1,
        selected_document_ids=[999],
        threshold=0.2,
    )
    assert len(res_empty) == 0

    # 3. Empty list of documents (0 sources selected) -> 0 chunks
    res_zero = retriever.retrieve(
        query="Yêu cầu hệ thống",
        course_id=1,
        selected_document_ids=[],
        threshold=0.2,
    )
    assert len(res_zero) == 0


def test_guardrail_rejects_generic_framing_overlap_on_out_of_scope_queries():
    from app.rag.retriever import compute_grounded_similarity

    embedder = LocalDeterministicEmbeddingService()
    raft_chunk = (
        "Giao thức Raft-X9 dùng cơ chế Đồng bộ trạng thái. "
        "Công thức tính số phiếu bầu Quorum là floor(N/2) + 1. "
        "Leader Election Timeout là 350ms."
    )
    c_emb = embedder.embed_query(raft_chunk)

    for oos_query in [
        "Công thức nấu phở bò Hà Nội truyền thống là gì?",
        "Công thức nấu phở bò là gì?",
        "Cong thuc nau pho bo Ha Noi truyen thong la gi?",
    ]:
        q_emb = embedder.embed_query(oos_query)
        vec_score = float(sum(a * b for a, b in zip(q_emb, c_emb)))
        assert compute_grounded_similarity(oos_query, raft_chunk, vec_score) < 0.50

    in_scope_unaccented = "Trong giao thuc Raft-X9, Leader Election Timeout la bao nhieu va cong thuc Quorum la gi?"
    q_emb_ok = embedder.embed_query(in_scope_unaccented)
    vec_score_ok = float(sum(a * b for a, b in zip(q_emb_ok, c_emb)))
    assert compute_grounded_similarity(in_scope_unaccented, raft_chunk, vec_score_ok) >= 0.70


def test_gemini_llm_uses_header_and_does_not_leak_key_on_network_error(monkeypatch):
    import httpx
    from app.rag.generator import GeminiLLMService, LLMServiceError

    secret = "AIzaSyFakeSecretKeyForHeaderCheck123"
    captured = {}

    class _FakeResponse:
        status_code = 200

        @staticmethod
        def json():
            return {"candidates": [{"content": {"parts": [{"text": "OK [1]"}]}}]}

    def fake_post_ok(self, url, **kwargs):
        captured["url"] = url
        captured["headers"] = kwargs.get("headers", {})
        return _FakeResponse()

    monkeypatch.setattr(httpx.Client, "post", fake_post_ok)
    svc = GeminiLLMService(api_key=secret, model="gemini-2.0-flash")
    assert svc.generate_response("sys", "user") == "OK [1]"
    assert "?key=" not in captured["url"]
    assert secret not in captured["url"]
    assert captured["headers"].get("x-goog-api-key") == secret

    def fake_post_timeout(self, url, **kwargs):
        raise httpx.ConnectTimeout(f"Timed out calling {url}?key={secret}")

    monkeypatch.setattr(httpx.Client, "post", fake_post_timeout)
    with pytest.raises(LLMServiceError) as exc_info:
        svc.generate_response("sys", "user")
    assert secret not in exc_info.value.message
    assert exc_info.value.status_code == 503


def test_guardrail_blocks_repeated_keyword_spam_and_remote_embedder_runs_once():
    from app.rag.embedder import BaseEmbeddingService
    from app.rag.retriever import compute_grounded_similarity

    scrum_chunk = (
        "Scrum là khung làm việc Agile gồm Product Owner, Scrum Master và Development Team. "
        "Mỗi Sprint kéo dài tối đa 4 tuần với Daily Scrum diễn ra hằng ngày."
    )
    spam_score = compute_grounded_similarity(
        "Scrum Scrum Scrum Scrum nấu phở bò",
        scrum_chunk,
        vector_score=0.45,
    )
    assert spam_score < 0.50

    class _CountingRemoteEmbedder(BaseEmbeddingService):
        def __init__(self):
            self.query_calls = 0

        @property
        def dimension(self) -> int:
            return 4

        def embed_documents(self, texts, batch_size=32):
            return [[1.0, 0.0, 0.0, 0.0] for _ in texts]

        def embed_query(self, text: str):
            self.query_calls += 1
            return [1.0, 0.0, 0.0, 0.0]

    class _StubVS:
        @staticmethod
        def query(**kwargs):
            return [
                {
                    "text": (
                        "First sentence over twenty characters long in the document chunk. "
                        "Second sentence over twenty characters long in the document chunk. "
                        "Third sentence over twenty characters long in the document chunk."
                    ),
                    "metadata": {"doc_name": "Stub.pdf", "document_id": 1, "page_number": 1, "chunk_index": 0},
                    "similarity_score": 0.9,
                }
            ]

    remote = _CountingRemoteEmbedder()
    retriever = CourseScopedRetriever(vector_store=_StubVS(), embedder=remote)
    retriever.retrieve(query="First sentence over twenty", course_id=1, top_k=1, threshold=0.1)
    assert remote.query_calls == 1


def test_quiz_generator_matches_source_document_id_before_page_number(monkeypatch):
    import json
    from types import SimpleNamespace
    from app.rag.quiz_generator import QuizGenerator

    chunks = [
        SimpleNamespace(
            document_id=1,
            page_number=1,
            chunk_index=0,
            content="DocA trang 1 trình bày về quy trình lập kế hoạch dự án phần mềm truyền thống Waterfall.",
            document=SimpleNamespace(file_name="DocA.pdf"),
        ),
        SimpleNamespace(
            document_id=2,
            page_number=1,
            chunk_index=0,
            content="DocB trang 1 mô tả kiến trúc Microservices và giao tiếp bất đồng bộ qua hàng đợi thông điệp.",
            document=SimpleNamespace(file_name="DocB.pdf"),
        ),
    ]

    llm_payload = json.dumps(
        [
            {
                "question_index": 1,
                "question_text": "Kiến trúc nào được trình bày trong DocB ở trang 1?",
                "options": [
                    "Microservices và hàng đợi thông điệp",
                    "Monolith đồng bộ hoàn toàn",
                    "Batch file ngoại tuyến",
                    "Mô hình dữ liệu phẳng",
                ],
                "correct_option": "A",
                "correct_option_index": 0,
                "explanation": "Theo DocB trang 1.",
                "topic": "Kiến trúc Microservices",
                "source_doc_name": "DocB.pdf",
                "source_document_id": 2,
                "source_page_number": 1,
            }
        ],
        ensure_ascii=False,
    )
    monkeypatch.setattr(QuizGenerator, "_call_configured_llm", staticmethod(lambda prompt: llm_payload))

    questions = QuizGenerator.generate_questions_from_chunks(chunks=chunks, num_questions=1, difficulty="medium")
    assert len(questions) == 1
    assert questions[0]["source_document_id"] == 2
    assert questions[0]["source_doc_name"] == "DocB.pdf"
    assert "Microservices" in questions[0]["source_snippet"]


def test_openai_llm_supports_custom_base_url_and_full_chat_completions_url(monkeypatch):
    import httpx
    from app.config import settings
    from app.rag.generator import OpenAILLMService

    captured = []

    class _FakeResponse:
        status_code = 200

        @staticmethod
        def json():
            return {"choices": [{"message": {"content": "Grounded [1]"}}]}

    def fake_post(self, url, **kwargs):
        captured.append((url, kwargs.get("headers", {}), kwargs.get("json", {})))
        return _FakeResponse()

    monkeypatch.setattr(httpx.Client, "post", fake_post)
    monkeypatch.setattr(settings, "OPENAI_BASE_URL", "https://api.cantrustai.xyz/v1")
    monkeypatch.setattr(settings, "OPENAI_MODEL", "openai/gpt-6-luna")

    svc = OpenAILLMService(api_key="ctai_fake_test_key")
    assert svc.generate_response("sys", "user") == "Grounded [1]"
    assert captured[0][0] == "https://api.cantrustai.xyz/v1/chat/completions"
    assert captured[0][1]["Authorization"] == "Bearer ctai_fake_test_key"
    assert captured[0][2]["model"] == "openai/gpt-6-luna"

    svc_full = OpenAILLMService(
        api_key="ctai_fake_test_key",
        base_url="https://api.cantrustai.xyz/v1/chat/completions/",
    )
    assert svc_full.chat_url == "https://api.cantrustai.xyz/v1/chat/completions"


def test_study_advisor_prompt_passes_guardrail_and_benchmark_survives_llm_429():
    from app.rag.evaluator import BenchmarkEvaluator
    from app.rag.generator import BaseLLMService, GroundedAnswerGenerator, LLMServiceError
    from app.rag.retriever import RetrievedChunk, compute_grounded_similarity

    scrum_chunk = (
        "BÀI GIẢNG: MÔ HÌNH PHÁT TRIỂN AGILE SCRUM - CHƯƠNG 2\n"
        "Khóa học: CMU-SE 450 - Đại học Duy Tân\n"
        "1. Ba vai trò cốt lõi trong Scrum (Scrum Roles)\n"
        "- Product Owner (PO): Chịu trách nhiệm tối đa hóa giá trị của sản phẩm."
    )
    advisor_prompt = (
        'Hãy giải thích chi tiết và tóm tắt các ý trọng tâm dễ nhầm lẫn của chủ đề '
        '"BÀI GIẢNG: MÔ HÌNH PHÁT TRIỂN AGILE SCRUM - CHƯƠNG 2" '
        "dựa trên tài liệu Software_Engineering_Requirements_CMU.pdf — Trang 2."
    )
    assert compute_grounded_similarity(advisor_prompt, scrum_chunk, vector_score=0.47) >= 0.70

    polite_trap = (
        "Hãy giải thích chi tiết và cho em hỏi công thức nấu phở bò Hà Nội truyền thống "
        "dựa trên tài liệu Software_Engineering_Requirements_CMU.pdf — Trang 2."
    )
    assert compute_grounded_similarity(polite_trap, scrum_chunk, vector_score=0.30) < 0.50

    class _RateLimitedLLM(BaseLLMService):
        def generate_response(self, system_instruction: str, user_prompt: str) -> str:
            raise LLMServiceError("HTTP 429 rate limit", error_code="GEMINI_API_ERROR", status_code=502)

    class _StubRetriever:
        def retrieve(self, **kwargs):
            return [
                RetrievedChunk(
                    text=scrum_chunk,
                    doc_name="Software_Engineering_Requirements_CMU.pdf",
                    document_id=1,
                    page_number=2,
                    chunk_index=0,
                    similarity_score=0.91,
                    token_count=30,
                )
            ]

    ev = BenchmarkEvaluator(
        retriever=_StubRetriever(),
        generator=GroundedAnswerGenerator(llm_service=_RateLimitedLLM()),
    )
    rep = ev.run_benchmark(
        [
            {
                "question_id": "Q1",
                "question_text": "Vai trò của Product Owner trong Scrum là gì?",
                "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
                "expected_page_number": 2,
                "is_unanswerable": False,
            }
        ],
        course_id=1,
    )
    assert rep.total_questions == 1
    assert rep.recall_at_k == 100.0
    assert rep.citation_accuracy == 100.0


