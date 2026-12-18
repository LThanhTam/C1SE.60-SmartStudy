import os
from typing import List, Dict, Any, Optional, Tuple
import chromadb
from app.config import settings
from app.rag.chunker import PageAwareChunk


class ChromaVectorStore:
    def __init__(
        self,
        persist_dir: Optional[str] = None,
        host: Optional[str] = None,
        port: Optional[int] = None,
    ):
        resolved_host = "" if persist_dir is not None else (host if host is not None else settings.CHROMA_HOST).strip()
        if resolved_host:
            resolved_port = int(port if port is not None else settings.CHROMA_PORT)
            self.mode = "http"
            self.persist_dir = f"http://{resolved_host}:{resolved_port}"
            self.client = chromadb.HttpClient(host=resolved_host, port=resolved_port)
        else:
            self.mode = "persistent"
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
        batch_size: int = 64,
    ) -> List[str]:
        if not chunks:
            return []

        ids: List[str] = []
        documents: List[str] = []
        metadatas: List[Dict[str, Any]] = []

        for chunk in chunks:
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

        step = max(1, batch_size)
        for start in range(0, len(ids), step):
            end = start + step
            self.collection.upsert(
                ids=ids[start:end],
                embeddings=embeddings[start:end],
                documents=documents[start:end],
                metadatas=metadatas[start:end],
            )
        return ids

    def query(
        self,
        course_id: int,
        query_embedding: List[float],
        top_k: int = 4,
        selected_document_ids: Optional[List[int]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Executes similarity search strictly partitioned by course_id (RBAC metadata isolation),
        and optionally scoped to selected_document_ids (NotebookLM source selection).
        """
        # If user explicitly selected 0 documents, return empty immediately
        if selected_document_ids is not None and len(selected_document_ids) == 0:
            return []

        # Build where clause
        where_clause: Dict[str, Any]
        if selected_document_ids:
            doc_ids = [int(d) for d in selected_document_ids]
            if len(doc_ids) == 1:
                where_clause = {
                    "$and": [
                        {"course_id": int(course_id)},
                        {"document_id": doc_ids[0]},
                    ]
                }
            else:
                where_clause = {
                    "$and": [
                        {"course_id": int(course_id)},
                        {"document_id": {"$in": doc_ids}},
                    ]
                }
        else:
            where_clause = {"course_id": int(course_id)}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_clause,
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

    def count_document_chunks(self, document_id: int) -> int:
        res = self.collection.get(where={"document_id": int(document_id)})
        return len(res["ids"]) if res and "ids" in res else 0

    def get_all_metadatas(self) -> Tuple[List[str], List[Dict[str, Any]]]:
        res = self.collection.get(include=["metadatas"])
        ids = list(res.get("ids") or []) if res else []
        metas = list(res.get("metadatas") or []) if res else []
        return ids, metas

    def health_check(self) -> Dict[str, Any]:
        count = int(self.collection.count())
        return {
            "status": "ok",
            "mode": self.mode,
            "vector_count": count,
        }


_vector_store_instance: Optional[ChromaVectorStore] = None


def get_vector_store() -> ChromaVectorStore:
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = ChromaVectorStore()
    return _vector_store_instance
