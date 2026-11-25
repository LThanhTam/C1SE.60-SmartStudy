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
