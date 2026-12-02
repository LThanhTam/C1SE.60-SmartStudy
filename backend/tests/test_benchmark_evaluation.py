import json
import os
import pytest

from app.rag.evaluator import BenchmarkEvaluator
from app.rag.retriever import CourseScopedRetriever
from app.rag.generator import GroundedAnswerGenerator
from app.rag.extractor import PageTrackedExtractor
from app.rag.chunker import RecursivePageChunker
from app.rag.embedder import LocalDeterministicEmbeddingService
from app.rag.vector_store import ChromaVectorStore


def test_rag_benchmark_metrics_evaluation(tmp_path):
    # Setup temporary vector store
    chroma_dir = str(tmp_path / "eval_chroma")
    vs = ChromaVectorStore(persist_dir=chroma_dir)
    embedder = LocalDeterministicEmbeddingService()

    # Ingest sample lecture PDF
    pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    pages = PageTrackedExtractor.extract_pages(pdf_path)
    chunker = RecursivePageChunker(chunk_size=400, chunk_overlap=50)
    chunks = chunker.chunk_pages(
        pages=pages,
        course_id=77,
        document_id=1,
        doc_name="Software_Engineering_Requirements_CMU.pdf",
    )
    embeddings = embedder.embed_documents([c.text for c in chunks])
    vs.add_chunks(chunks, embeddings)

    # Load ground truth questions
    eval_path = os.path.join("data", "ground_truth_eval.json")
    with open(eval_path, "r", encoding="utf-8") as f:
        test_dataset = json.load(f)

    retriever = CourseScopedRetriever(vector_store=vs, embedder=embedder)
    generator = GroundedAnswerGenerator()
    evaluator = BenchmarkEvaluator(retriever=retriever, generator=generator)

    report = evaluator.run_benchmark(
        test_dataset=test_dataset,
        course_id=77,
        top_k=4,
    )

    print("\n--- BENCHMARK EVALUATION SUMMARY ---")
    print(f"Total Questions Evaluated: {report.total_questions}")
    print(f"Recall@K: {report.recall_at_k}% (Target >= 85%)")
    print(f"Citation Accuracy: {report.citation_accuracy}% (Target >= 90%)")
    print(f"Hallucination Rate: {report.hallucination_rate}% (Target <= 5%)")
    print(f"Unanswerable Detection Rate: {report.unanswerable_detection_rate}% (Target >= 90%)")
    print(f"Mean Latency: {report.mean_latency_ms} ms (Target <= 4000ms)")
    print(f"Median Latency: {report.median_latency_ms} ms")
    print(f"P95 Latency: {report.p95_latency_ms} ms")

    # Assert commitments from proposal
    assert report.total_questions == len(test_dataset)
    assert report.recall_at_k >= 85.0
    assert report.citation_accuracy >= 90.0
    assert report.hallucination_rate <= 5.0
    assert report.unanswerable_detection_rate >= 90.0
    assert report.mean_latency_ms <= 4000.0


def test_citation_accuracy_independent_from_recall():
    """
    Verify Recall@K (retrieval layer) and Citation Accuracy (generation layer)
    are evaluated independently: retrieving the right page does NOT grant
    Citation Accuracy unless the generated answer text actually embeds [idx]
    pointing to that exact page with no out-of-range citation indices.
    """
    from app.rag.retriever import RetrievedChunk

    class StubRetriever:
        def retrieve(self, query: str, course_id: int, top_k: int = 4):
            return [
                RetrievedChunk(
                    text="Intro text on page 1",
                    doc_name="Lecture.pdf",
                    page_number=1,
                    chunk_index=0,
                    document_id=1,
                    similarity_score=0.88,
                    token_count=10,
                ),
                RetrievedChunk(
                    text="Target answer on page 5",
                    doc_name="Lecture.pdf",
                    page_number=5,
                    chunk_index=4,
                    document_id=1,
                    similarity_score=0.82,
                    token_count=10,
                ),
            ]

    class StubGenerator:
        def __init__(self, answer_text: str):
            self.answer_text = answer_text

        def generate(self, query: str, chunks):
            return {
                "text": self.answer_text,
                "citations": [
                    {
                        "index": idx,
                        "document_name": c.doc_name,
                        "page_number": c.page_number,
                    }
                    for idx, c in enumerate(chunks, 1)
                ],
                "has_insufficient_info": False,
                "latency_ms": 1.0,
            }

    dataset = [
        {
            "question_id": "Q1",
            "question_text": "What is on page 5?",
            "expected_source_doc": "Lecture.pdf",
            "expected_page_number": 5,
            "is_unanswerable": False,
        }
    ]

    # Case 1: Retriever hits page 5 at rank #2, but Generator cites wrong chunk [1]
    report_wrong_cite = BenchmarkEvaluator(
        retriever=StubRetriever(),
        generator=StubGenerator("Answer citing wrong page [1]."),
    ).run_benchmark(dataset, course_id=1, top_k=4)
    assert report_wrong_cite.recall_at_k == 100.0
    assert report_wrong_cite.citation_accuracy == 0.0

    # Case 2: Retriever hits page 5, but Generator omits inline citations completely
    report_no_cite = BenchmarkEvaluator(
        retriever=StubRetriever(),
        generator=StubGenerator("Answer without any inline citation marker."),
    ).run_benchmark(dataset, course_id=1, top_k=4)
    assert report_no_cite.recall_at_k == 100.0
    assert report_no_cite.citation_accuracy == 0.0

    # Case 3: Retriever hits page 5, but Generator hallucinates out-of-range [9]
    report_invalid_cite = BenchmarkEvaluator(
        retriever=StubRetriever(),
        generator=StubGenerator("Answer citing [2] and fabricated [9]."),
    ).run_benchmark(dataset, course_id=1, top_k=4)
    assert report_invalid_cite.recall_at_k == 100.0
    assert report_invalid_cite.citation_accuracy == 0.0

    # Case 4: Retriever hits page 5 AND Generator accurately cites [2]
    report_valid_cite = BenchmarkEvaluator(
        retriever=StubRetriever(),
        generator=StubGenerator("Accurate grounded answer from target page [2]."),
    ).run_benchmark(dataset, course_id=1, top_k=4)
    assert report_valid_cite.recall_at_k == 100.0
    assert report_valid_cite.citation_accuracy == 100.0
