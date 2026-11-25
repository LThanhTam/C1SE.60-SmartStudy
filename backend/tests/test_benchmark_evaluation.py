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
