import re
from typing import List, Dict, Any


class PageAwareChunk:
    def __init__(
        self,
        course_id: int,
        document_id: int,
        doc_name: str,
        page_number: int,
        chunk_index: int,
        text: str,
    ):
        self.course_id = course_id
        self.document_id = document_id
        self.doc_name = doc_name
        self.page_number = page_number
        self.chunk_index = chunk_index
        self.text = text
        self.token_count = len(text.split())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "course_id": self.course_id,
            "document_id": self.document_id,
            "doc_name": self.doc_name,
            "page_number": self.page_number,
            "chunk_index": self.chunk_index,
            "text": self.text,
            "token_count": self.token_count,
        }


class RecursivePageChunker:
    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        # Delimiters in order of priority: paragraph, sentence, clause, whitespace
        self.separators = ["\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " "]

    def _split_text(self, text: str) -> List[str]:
        if len(text) <= self.chunk_size:
            return [text] if text.strip() else []

        # Find best separator
        selected_sep = " "
        for sep in self.separators:
            if sep in text:
                selected_sep = sep
                break

        parts = text.split(selected_sep)
        chunks: List[str] = []
        current_chunk: List[str] = []
        current_len = 0

        for part in parts:
            part_len = len(part) + len(selected_sep)
            if current_len + part_len > self.chunk_size and current_chunk:
                joined = selected_sep.join(current_chunk).strip()
                if joined:
                    chunks.append(joined)
                
                # Calculate overlap
                overlap_chars = 0
                overlap_chunk: List[str] = []
                for p in reversed(current_chunk):
                    if overlap_chars + len(p) <= self.chunk_overlap:
                        overlap_chunk.insert(0, p)
                        overlap_chars += len(p)
                    else:
                        break
                current_chunk = overlap_chunk
                current_len = sum(len(p) for p in current_chunk) + len(current_chunk) * len(selected_sep)

            current_chunk.append(part)
            current_len += part_len

        if current_chunk:
            joined = selected_sep.join(current_chunk).strip()
            if joined:
                chunks.append(joined)

        return chunks

    def chunk_pages(
        self,
        pages: List[Dict[str, Any]],
        course_id: int,
        document_id: int,
        doc_name: str,
    ) -> List[PageAwareChunk]:
        """
        Chunks pages while guaranteeing exact page-number metadata inheritance.
        """
        all_chunks: List[PageAwareChunk] = []
        global_chunk_idx = 0

        for page in pages:
            page_no = page["page_number"]
            page_text = page["text"]
            if not page_text or len(page_text.strip()) < 10:
                continue

            sub_chunks = self._split_text(page_text)
            for chunk_text in sub_chunks:
                clean_chunk = chunk_text.strip()
                if len(clean_chunk) >= 15:
                    chunk_obj = PageAwareChunk(
                        course_id=course_id,
                        document_id=document_id,
                        doc_name=doc_name,
                        page_number=page_no,
                        chunk_index=global_chunk_idx,
                        text=clean_chunk,
                    )
                    all_chunks.append(chunk_obj)
                    global_chunk_idx += 1

        return all_chunks
