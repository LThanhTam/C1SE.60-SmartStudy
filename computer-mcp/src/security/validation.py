import os
from typing import Dict, Any, Tuple
from src.config import settings


def validate_file_size(file_path: str, max_mb: Optional[int] = None) -> Tuple[bool, int]:
    """
    Checks if a file exceeds size limit configured in settings.
    Returns (is_valid, size_in_bytes).
    """
    limit_mb = max_mb if max_mb is not None else settings.max_file_read_mb
    max_bytes = limit_mb * 1024 * 1024
    
    try:
        size = os.path.getsize(file_path)
        return (size <= max_bytes, size)
    except OSError:
        return (True, 0)


def is_binary_content(data: bytes) -> bool:
    """
    Detects if raw bytes represent binary content (non-text).
    """
    if not data:
        return False
    # Check for null bytes or high proportion of control characters
    if b'\x00' in data:
        return True
    text_chars = bytearray({7, 8, 9, 10, 12, 13, 27} | set(range(0x20, 0x100)) - {0x7f})
    non_text = data.translate(None, text_chars)
    return len(non_text) / len(data) > 0.30
