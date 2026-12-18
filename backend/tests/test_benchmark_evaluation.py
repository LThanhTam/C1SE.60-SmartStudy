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

    # Ingest all 3 CMU-SE 450 reference PDFs
    chunker = RecursivePageChunker(chunk_size=600, chunk_overlap=100)
    for doc_id, pdf_name in enumerate([
        "Software_Engineering_Requirements_CMU.pdf",
        "CMU_SE450_System_Design_and_Deployment.pdf",
        "CMU_SE450_AI_RAG_and_Prompt_Engineering.pdf",
    ], 1):
        pdf_path = os.path.join("data", "sample_pdfs", pdf_name)
        pages = PageTrackedExtractor.extract_pages(pdf_path)
        chunks = chunker.chunk_pages(
            pages=pages,
            course_id=77,
            document_id=doc_id,
            doc_name=pdf_name,
        )
        embeddings = embedder.embed_documents([c.text for c in chunks])
        vs.add_chunks(chunks, embeddings)

    # Load ground truth questions (55 questions)
    eval_path = os.path.join("data", "ground_truth_eval.json")
    with open(eval_path, "r", encoding="utf-8") as f:
        test_dataset = json.load(f)
    assert len(test_dataset) >= 50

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


def test_benchmark_anti_hallucination_and_false_refusal_diagnostics(tmp_path):
    chroma_dir = str(tmp_path / "eval_guardrail_chroma")
    vs = ChromaVectorStore(persist_dir=chroma_dir)
    embedder = LocalDeterministicEmbeddingService()
    chunker = RecursivePageChunker(chunk_size=600, chunk_overlap=100)

    for doc_id, pdf_name in enumerate([
        "Software_Engineering_Requirements_CMU.pdf",
        "CMU_SE450_System_Design_and_Deployment.pdf",
        "CMU_SE450_AI_RAG_and_Prompt_Engineering.pdf",
    ], 1):
        pdf_path = os.path.join("data", "sample_pdfs", pdf_name)
        pages = PageTrackedExtractor.extract_pages(pdf_path)
        chunks = chunker.chunk_pages(
            pages=pages,
            course_id=88,
            document_id=doc_id,
            doc_name=pdf_name,
        )
        embeddings = embedder.embed_documents([c.text for c in chunks])
        vs.add_chunks(chunks, embeddings)

    with open(os.path.join("data", "ground_truth_eval.json"), "r", encoding="utf-8") as f:
        test_dataset = json.load(f)

    evaluator = BenchmarkEvaluator(
        retriever=CourseScopedRetriever(vector_store=vs, embedder=embedder),
        generator=GroundedAnswerGenerator(),
    )

    # 1. Standard threshold (0.50): verifies out-of-domain + near-domain traps & Cosine separation
    report = evaluator.run_benchmark(test_dataset=test_dataset, course_id=88, top_k=4, threshold=0.50)
    assert report.total_questions == 58
    assert report.answerable_questions == 43
    assert report.unanswerable_questions == 15
    assert report.out_of_domain_traps_total == 12
    assert report.near_domain_traps_total == 3
    assert report.guardrail_true_rejects == 15
    assert report.guardrail_false_answers == 0
    assert report.guardrail_false_refusals == 0
    assert report.false_refusal_rate == 0.0
    assert report.guardrail_precision == 100.0
    assert report.guardrail_f1_score == 100.0
    assert report.cosine_safety_margin > 0.30
    assert report.min_in_scope_similarity > report.max_trap_similarity

    trap_items = [d for d in report.details if d.is_unanswerable]
    assert len(trap_items) == 15
    assert all(d.guardrail_triggered and d.guardrail_outcome == "true_reject" for d in trap_items)
    assert any(d.trap_category == "near_domain" and d.raw_top_similarity_score >= 0.0 for d in trap_items)

    # 2. Extreme threshold (0.99): verifies False Refusal & Guardrail Precision degradation tracking
    strict_report = evaluator.run_benchmark(test_dataset=test_dataset, course_id=88, top_k=4, threshold=0.99)
    assert strict_report.guardrail_false_refusals > 0
    assert strict_report.false_refusal_rate > 0.0
    assert strict_report.guardrail_precision < 100.0
    assert any(d.guardrail_outcome == "false_refusal" and d.guardrail_triggered for d in strict_report.details)
