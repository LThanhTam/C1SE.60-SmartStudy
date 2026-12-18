import os
import re
import unicodedata
from typing import List, Dict, Any, Tuple
import pymupdf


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

        # Primary engine: PyMuPDF
        try:
            with pymupdf.open(file_path) as doc:
                if doc.is_encrypted:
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
        except PDFExtractionError:
            raise
        except Exception as exc:
            raise PDFExtractionError(
                f"File PDF bị hỏng cấu trúc hoặc không hợp lệ: {str(exc)}"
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
            with pymupdf.open(file_path) as doc:
                if doc.is_encrypted:
                    raise PDFExtractionError("File PDF đang bị khóa mật khẩu nên không thể đọc nội dung.")
                total_pages = len(doc)
                if page_number > total_pages:
                    raise PDFExtractionError(f"Trang {page_number} vượt quá tổng số trang ({total_pages}).")
                page_text = cls.clean_text(doc[page_number - 1].get_text("text"))
                return page_text, total_pages
        except PDFExtractionError:
            raise
        except Exception as exc:
            raise PDFExtractionError(
                f"Không thể đọc nội dung trang {page_number}: {str(exc)}"
            )

    @classmethod
    def render_page_png(cls, file_path: str, page_number: int, dpi: int = 150) -> Tuple[bytes, int]:
        """
        Renders a specific 1-indexed PDF page to crisp PNG bytes via PyMuPDF.
        Returns (png_bytes, total_pages). Raises PDFExtractionError if missing/encrypted/out-of-range.
        """
        if not os.path.exists(file_path):
            raise PDFExtractionError(f"Không tìm thấy file PDF tại đường dẫn: {file_path}")
        if page_number < 1:
            raise PDFExtractionError("Số trang phải lớn hơn hoặc bằng 1.")

        safe_dpi = max(72, min(250, int(dpi or 150)))
        try:
            with pymupdf.open(file_path) as doc:
                if doc.is_encrypted:
                    raise PDFExtractionError("File PDF đang bị khóa mật khẩu nên không thể hiển thị trang.")
                total_pages = len(doc)
                if page_number > total_pages:
                    raise PDFExtractionError(f"Trang {page_number} vượt quá tổng số trang ({total_pages}).")
                pix = doc[page_number - 1].get_pixmap(dpi=safe_dpi, alpha=False)
                return pix.tobytes("png"), total_pages
        except PDFExtractionError:
            raise
        except Exception as exc:
            raise PDFExtractionError(
                f"Không thể kết xuất hình ảnh trang {page_number}: {str(exc)}"
            )
