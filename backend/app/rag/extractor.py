import os
import re
from typing import List, Dict, Any
import fitz  # PyMuPDF
from pypdf import PdfReader


class PDFExtractionError(Exception):
    pass


class EmptyTextLayerError(PDFExtractionError):
    pass


class PageTrackedExtractor:
    @staticmethod
    def clean_text(raw_text: str) -> str:
        if not raw_text:
            return ""
        # Remove null bytes, non-breaking spaces, replace soft hyphens with hyphen
        text = raw_text.replace("\x00", "").replace("\xa0", " ").replace("\xad", "-")
        # Remove multiple whitespaces/tabs
        text = re.sub(r"[ \t]+", " ", text)
        # Remove excessive empty lines
        text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
        return text.strip()

    @classmethod
    def extract_pages(cls, file_path: str) -> List[Dict[str, Any]]:
        """
        Extracts text page by page preserving 1-indexed page numbers.
        Returns a list of dicts: [{"page_number": int, "text": str, "char_count": int}]
        """
        if not os.path.exists(file_path):
            raise PDFExtractionError(f"PDF file not found at: {file_path}")

        pages: List[Dict[str, Any]] = []
        total_extracted_chars = 0

        # Try PyMuPDF first (fast and robust)
        try:
            doc = fitz.open(file_path)
            for page_idx in range(len(doc)):
                page = doc[page_idx]
                page_text = cls.clean_text(page.get_text("text"))
                pages.append({
                    "page_number": page_idx + 1,
                    "text": page_text,
                    "char_count": len(page_text)
                })
                total_extracted_chars += len(page_text)
            doc.close()
        except Exception as e_fitz:
            # Fallback to pypdf if PyMuPDF fails
            try:
                reader = PdfReader(file_path)
                pages = []
                total_extracted_chars = 0
                for idx, page in enumerate(reader.pages):
                    page_text = cls.clean_text(page.extract_text() or "")
                    pages.append({
                        "page_number": idx + 1,
                        "text": page_text,
                        "char_count": len(page_text)
                    })
                    total_extracted_chars += len(page_text)
            except Exception as e_pypdf:
                raise PDFExtractionError(f"Failed to extract PDF text: {str(e_fitz)} | {str(e_pypdf)}")

        # Check for empty text layer (scanned PDF without OCR)
        if total_extracted_chars < 20 and len(pages) > 0:
            raise EmptyTextLayerError(
                "Tài liệu PDF không có lớp văn bản (text layer) hoặc là tài liệu scan dạng hình ảnh. "
                "Hệ thống yêu cầu tài liệu PDF có lớp chữ chuẩn để xử lý RAG."
            )

        return pages
