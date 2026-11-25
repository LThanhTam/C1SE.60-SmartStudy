import os
import pytest
import numpy as np

from app.rag.extractor import PageTrackedExtractor, EmptyTextLayerError
from app.rag.chunker import RecursivePageChunker
from app.rag.embedder import LocalDeterministicEmbeddingService
from app.rag.vector_store import ChromaVectorStore


def test_pdf_extraction_page_tracking():
    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    pages = PageTrackedExtractor.extract_pages(pdf_path)
    
    assert len(pages) == 5
    for idx, page in enumerate(pages, 1):
        assert page["page_number"] == idx
        assert len(page["text"]) > 50
        assert page["char_count"] == len(page["text"])

    # Verify specific page content
    assert "software requirements" in pages[0]["text"].lower()
    assert "scrum" in pages[1]["text"].lower()
    assert "architecture" in pages[2]["text"].lower()
    assert "retrieval-augmented generation" in pages[3]["text"].lower()
    assert "recall@k" in pages[4]["text"].lower()


def test_recursive_page_chunker():
    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    pages = PageTrackedExtractor.extract_pages(pdf_path)

    chunker = RecursivePageChunker(chunk_size=350, chunk_overlap=50)
    chunks = chunker.chunk_pages(
        pages=pages,
        course_id=101,
        document_id=202,
        doc_name="Requirements.pdf",
    )

    assert len(chunks) >= 5
    for c in chunks:
        assert c.course_id == 101
        assert c.document_id == 202
        assert c.doc_name == "Requirements.pdf"
        assert 1 <= c.page_number <= 5
        assert len(c.text) > 10
        assert c.token_count > 0


def test_deterministic_embedding_service():
    embedder = LocalDeterministicEmbeddingService(dim=384)
    assert embedder.dimension == 384

    v1 = embedder.embed_query("Yêu cầu chức năng của hệ thống phần mềm")
    v2 = embedder.embed_query("Yêu cầu chức năng của hệ thống phần mềm")
    v3 = embedder.embed_query("Công thức nấu phở truyền thống Hà Nội")

    # Determinism
    assert v1 == v2

    # Unit length (cosine normalized)
    norm1 = np.linalg.norm(v1)
    assert abs(norm1 - 1.0) < 1e-4

    # Cosine similarity
    sim_same = float(np.dot(v1, v2))
    sim_diff = float(np.dot(v1, v3))
    assert abs(sim_same - 1.0) < 1e-4
    assert sim_diff < 0.3


def test_vector_store_crud(tmp_path):
    chroma_dir = str(tmp_path / "chroma_test")
    vs = ChromaVectorStore(persist_dir=chroma_dir)

    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    pages = PageTrackedExtractor.extract_pages(pdf_path)
    chunker = RecursivePageChunker(chunk_size=400, chunk_overlap=50)
    chunks = chunker.chunk_pages(pages, course_id=1, document_id=10, doc_name="SE.pdf")

    embedder = LocalDeterministicEmbeddingService()
    embeddings = embedder.embed_documents([c.text for c in chunks])

    # Add chunks
    ids = vs.add_chunks(chunks, embeddings)
    assert len(ids) == len(chunks)
    assert vs.count_course_chunks(course_id=1) == len(chunks)

    # Query
    q_vec = embedder.embed_query("Scrum Master và Product Owner")
    matches = vs.query(course_id=1, query_embedding=q_vec, top_k=3)
    assert len(matches) > 0
    top_doc = matches[0]
    assert top_doc["similarity_score"] > 0.35
    assert "metadata" in top_doc
    assert top_doc["metadata"]["course_id"] == 1

    # Delete by document
    vs.delete_by_document(document_id=10)
    assert vs.count_course_chunks(course_id=1) == 0
