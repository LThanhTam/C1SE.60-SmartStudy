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
        self.course_id = int(course_id)
        self.document_id = int(document_id)
        self.doc_name = str(doc_name)
        self.page_number = int(page_number)
        self.chunk_index = int(chunk_index)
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
    """
    Splits extracted page text into 400-800 character overlapping chunks (default 600 chars,
    overlap 80-100 chars) while guaranteeing full metadata inheritance:
    course_id, document_id, doc_name, page_number, chunk_index.
    """
    def __init__(self, chunk_size: int = 600, chunk_overlap: int = 80):
        self.chunk_size = max(200, min(1200, chunk_size))
        self.chunk_overlap = max(20, min(self.chunk_size // 2, chunk_overlap))
        self.separators = ["\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " "]

    def _hard_split(self, text: str) -> List[str]:
        step = max(1, self.chunk_size - self.chunk_overlap)
        return [
            text[i : i + self.chunk_size].strip()
            for i in range(0, len(text), step)
            if text[i : i + self.chunk_size].strip()
        ]

    def _split_recursive(self, text: str, sep_idx: int = 0) -> List[str]:
        cleaned = text.strip()
        if not cleaned:
            return []
        if len(cleaned) <= self.chunk_size:
            return [cleaned]
        if sep_idx >= len(self.separators):
            return self._hard_split(cleaned)

        sep = self.separators[sep_idx]
        if sep not in cleaned:
            return self._split_recursive(cleaned, sep_idx + 1)

        parts = cleaned.split(sep)
        chunks: List[str] = []
        current_parts: List[str] = []
        current_len = 0

        for part in parts:
            if not part:
                continue
            # If an individual part exceeds chunk_size, split it finer first
            if len(part) > self.chunk_size:
                if current_parts:
                    joined = sep.join(current_parts).strip()
                    if joined:
                        chunks.append(joined)
                    current_parts = []
                    current_len = 0
                chunks.extend(self._split_recursive(part, sep_idx + 1))
                continue

            added_len = len(part) + (len(sep) if current_parts else 0)
            if current_len + added_len > self.chunk_size and current_parts:
                joined = sep.join(current_parts).strip()
                if joined:
                    chunks.append(joined)

                # Carry overlap suffix into next chunk
                overlap_parts: List[str] = []
                overlap_len = 0
                for prev in reversed(current_parts):
                    extra = len(prev) + (len(sep) if overlap_parts else 0)
                    if overlap_len + extra <= self.chunk_overlap:
                        overlap_parts.insert(0, prev)
                        overlap_len += extra
                    else:
                        break
                current_parts = overlap_parts
                current_len = overlap_len

            current_parts.append(part)
            current_len += len(part) + (len(sep) if len(current_parts) > 1 else 0)

        if current_parts:
            joined = sep.join(current_parts).strip()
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
        all_chunks: List[PageAwareChunk] = []
        global_chunk_idx = 0

        for page in pages:
            page_no = int(page["page_number"])
            page_text = (page.get("text") or "").strip()
            if len(page_text) < 10:
                continue

            sub_chunks = self._split_recursive(page_text)
            for chunk_text in sub_chunks:
                clean_chunk = chunk_text.strip()
                if len(clean_chunk) >= 15:
                    all_chunks.append(
                        PageAwareChunk(
                            course_id=course_id,
                            document_id=document_id,
                            doc_name=doc_name,
                            page_number=page_no,
                            chunk_index=global_chunk_idx,
                            text=clean_chunk,
                        )
                    )
                    global_chunk_idx += 1

        return all_chunks
