import os
import re
import unicodedata
from typing import List, Dict, Any, Tuple, Tuple
import fitz  # PyMuPDF
from pypdf import PdfReader


class PDFExtractionError(Exception):
    pass


class EmptyTextLayerError(PDFExtractionError):
    pass


SCANNED_OR_EMPTY_PDF_MSG = (
    "File PDF không có lớp văn bản (có thể là file ảnh scan) nên không thể lập chỉ mục"
)


class PageTrackedExtractor:
    MIN_VALID_CHARS = 50

    @staticmethod
    def clean_text(raw_text: str) -> str:
        if not raw_text:
            return ""
        # 1. Unicode NFKC normalization for Vietnamese accents & composite characters
        text = unicodedata.normalize("NFKC", raw_text)
        # 2. Remove null bytes, non-breaking spaces (\xa0), zero-width chars, replace soft hyphens
        text = (
            text.replace("\x00", "")
            .replace("\xa0", " ")
            .replace("\u200b", "")
            .replace("\ufeff", "")
            .replace("\xad", "-")
        )
        # 3. Remove unprintable control characters except newline/tab
        text = re.sub(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
        # 4. Normalize horizontal whitespaces
        text = re.sub(r"[ \t]+", " ", text)
        # 5. Collapse excessive blank lines
        text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
        return text.strip()

    @classmethod
    def extract_pages(cls, file_path: str) -> List[Dict[str, Any]]:
        """
        Extracts text page by page preserving 1-indexed page numbers.
        Rejects empty or scanned image-only PDFs (< 50 valid characters).
        Returns a list of dicts: [{"page_number": int, "text": str, "char_count": int}]
        """
        if not os.path.exists(file_path):
            raise PDFExtractionError(f"Không tìm thấy file PDF tại đường dẫn: {file_path}")

        pages: List[Dict[str, Any]] = []
        total_alnum_chars = 0

        # Primary engine: PyMuPDF (fitz)
        try:
            doc = fitz.open(file_path)
            if doc.is_encrypted:
                doc.close()
                raise PDFExtractionError("File PDF đang bị khóa mật khẩu nên không thể trích xuất văn bản.")
            page_total = len(doc)
            for page_idx in range(page_total):
                page = doc[page_idx]
                page_text = cls.clean_text(page.get_text("text"))
                pages.append({
                    "page_number": page_idx + 1,
                    "text": page_text,
                    "char_count": len(page_text),
                })
                total_alnum_chars += sum(1 for ch in page_text if ch.isalnum())
            doc.close()
        except PDFExtractionError:
            raise
        except Exception as e_fitz:
            # Fallback to pypdf if PyMuPDF encounters minor stream quirks
            try:
                reader = PdfReader(file_path)
                pages = []
                total_alnum_chars = 0
                for idx, page in enumerate(reader.pages):
                    page_text = cls.clean_text(page.extract_text() or "")
                    pages.append({
                        "page_number": idx + 1,
                        "text": page_text,
                        "char_count": len(page_text),
                    })
                    total_alnum_chars += sum(1 for ch in page_text if ch.isalnum())
            except Exception as e_pypdf:
                raise PDFExtractionError(
                    f"File PDF bị hỏng cấu trúc hoặc không hợp lệ: {str(e_fitz)} | {str(e_pypdf)}"
                )

        total_chars = sum(p["char_count"] for p in pages)
        if len(pages) == 0 or total_chars < cls.MIN_VALID_CHARS or total_alnum_chars < 20:
            raise EmptyTextLayerError(SCANNED_OR_EMPTY_PDF_MSG)

        return pages

    @classmethod
    def extract_single_page(cls, file_path: str, page_number: int) -> Tuple[str, int]:
        """
        Extracts and cleans the complete text of a single 1-indexed page from a PDF file.
        Returns (page_text, total_pages). Raises PDFExtractionError if out of range or unreadable.
        """
        if not os.path.exists(file_path):
            raise PDFExtractionError(f"Không tìm thấy file PDF tại đường dẫn: {file_path}")
        if page_number < 1:
            raise PDFExtractionError("Số trang phải lớn hơn hoặc bằng 1.")

        try:
            doc = fitz.open(file_path)
            if doc.is_encrypted:
                doc.close()
                raise PDFExtractionError("File PDF đang bị khóa mật khẩu nên không thể đọc nội dung.")
            total_pages = len(doc)
            if page_number > total_pages:
                doc.close()
                raise PDFExtractionError(f"Trang {page_number} vượt quá tổng số trang ({total_pages}).")
            page_text = cls.clean_text(doc[page_number - 1].get_text("text"))
            doc.close()
            return page_text, total_pages
        except PDFExtractionError:
            raise
        except Exception as e_fitz:
            try:
                reader = PdfReader(file_path)
                total_pages = len(reader.pages)
                if page_number > total_pages:
                    raise PDFExtractionError(f"Trang {page_number} vượt quá tổng số trang ({total_pages}).")
                page_text = cls.clean_text(reader.pages[page_number - 1].extract_text() or "")
                return page_text, total_pages
            except PDFExtractionError:
                raise
            except Exception as e_pypdf:
                raise PDFExtractionError(
                    f"Không thể đọc nội dung trang {page_number}: {str(e_fitz)} | {str(e_pypdf)}"
                )
