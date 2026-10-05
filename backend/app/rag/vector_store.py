import os
from typing import List, Dict, Any, Optional
import chromadb
from app.config import settings
from app.rag.chunker import PageAwareChunk


class ChromaVectorStore:
    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        os.makedirs(self.persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.client.get_or_create_collection(
            name="smartstudy_course_chunks",
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(
        self,
        chunks: List[PageAwareChunk],
        embeddings: List[List[float]],
    ) -> List[str]:
        if not chunks:
            return []

        ids: List[str] = []
        documents: List[str] = []
        metadatas: List[Dict[str, Any]] = []

        for idx, chunk in enumerate(chunks):
            chunk_id = f"c{chunk.course_id}_d{chunk.document_id}_p{chunk.page_number}_i{chunk.chunk_index}"
            ids.append(chunk_id)
            documents.append(chunk.text)
            metadatas.append({
                "course_id": int(chunk.course_id),
                "document_id": int(chunk.document_id),
                "doc_name": str(chunk.doc_name),
                "page_number": int(chunk.page_number),
                "chunk_index": int(chunk.chunk_index),
                "token_count": int(chunk.token_count),
            })

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )
        return ids

    def query(
        self,
        course_id: int,
        query_embedding: List[float],
        top_k: int = 4,
    ) -> List[Dict[str, Any]]:
        """
        Executes similarity search strictly partitioned by course_id (RBAC metadata isolation).
        """
        # ChromaDB cosine distance: 0 = identical, 1 = orthogonal, 2 = opposite
        # Similarity score = 1 - distance
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"course_id": int(course_id)},
            include=["documents", "metadatas", "distances"],
        )

        matches: List[Dict[str, Any]] = []
        if not results or not results["documents"] or not results["documents"][0]:
            return matches

        docs = results["documents"][0]
        metas = results["metadatas"][0] if results["metadatas"] else []
        distances = results["distances"][0] if results["distances"] else []

        for i in range(len(docs)):
            dist = distances[i] if i < len(distances) else 1.0
            sim_score = max(0.0, min(1.0, 1.0 - float(dist)))
            matches.append({
                "text": docs[i],
                "metadata": metas[i] if i < len(metas) else {},
                "similarity_score": round(sim_score, 4),
            })

        return matches

    def delete_by_document(self, document_id: int) -> None:
        self.collection.delete(where={"document_id": int(document_id)})

    def delete_by_course(self, course_id: int) -> None:
        self.collection.delete(where={"course_id": int(course_id)})

    def count_course_chunks(self, course_id: int) -> int:
        res = self.collection.get(where={"course_id": int(course_id)})
        return len(res["ids"]) if res and "ids" in res else 0


_vector_store_instance: Optional[ChromaVectorStore] = None


def get_vector_store() -> ChromaVectorStore:
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = ChromaVectorStore()
    return _vector_store_instance
