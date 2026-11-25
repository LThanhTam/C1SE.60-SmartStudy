import os
import hashlib
from typing import Dict, Any, Optional
from diff_match_patch import diff_match_patch
from src.security.paths import enforce_allowed_path
from src.security.validation import validate_file_size, is_binary_content


def _compute_hash(content_bytes: bytes) -> str:
    return hashlib.sha256(content_bytes).hexdigest()


def read_file(
    path: str,
    offset: int = 0,
    length: Optional[int] = None,
    start_line: Optional[int] = None,
    end_line: Optional[int] = None,
    encoding: str = "utf-8"
) -> Dict[str, Any]:
    """
    READ-ONLY.
    Reads content from a file on the local computer.
    Supports partial reads using line numbers (start_line, end_line) or byte offsets to safely inspect large files.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist", "path": path}

    is_valid_size, file_bytes_size = validate_file_size(str(target))
    if not is_valid_size and start_line is None and length is None:
        return {
            "error_code": "FILE_TOO_LARGE",
            "message": f"File size ({file_bytes_size / (1024*1024):.1f} MB) exceeds maximum allowed file read limit. Use start_line/end_line or offset/length for partial read.",
            "file_size_bytes": file_bytes_size
        }

    try:
        with open(target, "rb") as f:
            raw = f.read(4096)
            if is_binary_content(raw):
                return {
                    "error_code": "BINARY_FILE",
                    "message": "File appears to be binary. Use read_binary_metadata instead.",
                    "file_size_bytes": file_bytes_size
                }

        # Handle line-based slicing
        if start_line is not None or end_line is not None:
            with open(target, "r", encoding=encoding, errors="replace") as f:
                lines = f.readlines()
                s_idx = (start_line - 1) if start_line and start_line > 0 else 0
                e_idx = end_line if end_line else len(lines)
                selected_lines = lines[s_idx:e_idx]
                content = "".join(selected_lines)
                return {
                    "path": str(target),
                    "content": content,
                    "total_lines": len(lines),
                    "returned_lines": len(selected_lines),
                    "start_line": s_idx + 1,
                    "end_line": min(e_idx, len(lines))
                }

        # Handle byte offset slicing
        with open(target, "r", encoding=encoding, errors="replace") as f:
            if offset > 0:
                f.seek(offset)
            content = f.read(length) if length is not None else f.read()

        return {
            "path": str(target),
            "content": content,
            "file_size_bytes": file_bytes_size,
            "read_offset": offset,
            "read_length": len(content)
        }

    except UnicodeDecodeError:
        return {"error_code": "ENCODING_ERROR", "message": f"Failed to decode file with encoding '{encoding}'"}
    except Exception as e:
        return {"error_code": "INTERNAL_ERROR", "message": str(e)}


def read_text(path: str, start_line: Optional[int] = None, end_line: Optional[int] = None) -> Dict[str, Any]:
    """
    READ-ONLY.
    Reads text content from a file. Shortcut to read_file.
    """
    return read_file(path, start_line=start_line, end_line=end_line)


def read_file_range(path: str, start_line: int, end_line: int) -> Dict[str, Any]:
    """
    READ-ONLY.
    Reads a specific inclusive line range from a text file (1-indexed).
    """
    return read_file(path, start_line=start_line, end_line=end_line)


def tail_file(path: str, num_lines: int = 50) -> Dict[str, Any]:
    """
    READ-ONLY.
    Reads the last N lines of a file.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    with open(target, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
        tail_lines = lines[-num_lines:] if len(lines) >= num_lines else lines
        return {
            "path": str(target),
            "content": "".join(tail_lines),
            "total_lines": len(lines),
            "returned_lines": len(tail_lines)
        }


def read_binary_metadata(path: str) -> Dict[str, Any]:
    """
    READ-ONLY.
    Reads metadata and SHA256 checksum of a binary file without reading full content into text.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    hasher = hashlib.sha256()
    size = 0
    with open(target, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
            size += len(chunk)

    return {
        "path": str(target),
        "file_size_bytes": size,
        "sha256": hasher.hexdigest(),
        "is_binary": True
    }


def write_file(
    path: str,
    content: str,
    encoding: str = "utf-8",
    create_parents: bool = True,
    overwrite: bool = True
) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Creates or overwrites a text file with the specified content.
    Use patch_file instead when only modifying a small portion of an existing file.
    """
    target = enforce_allowed_path(path)
    
    if target.exists() and not overwrite:
        return {"error_code": "ALREADY_EXISTS", "message": f"File '{path}' already exists and overwrite is set to False"}

    if create_parents:
        target.parent.mkdir(parents=True, exist_ok=True)

    before_hash = _compute_hash(target.read_bytes()) if target.exists() else None

    content_bytes = content.encode(encoding)
    target.write_bytes(content_bytes)
    after_hash = _compute_hash(content_bytes)

    return {
        "success": True,
        "path": str(target),
        "written_bytes": len(content_bytes),
        "before_hash": before_hash,
        "after_hash": after_hash
    }


def append_file(path: str, content: str, encoding: str = "utf-8") -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Appends text content to the end of a file.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    before_bytes = target.read_bytes()
    append_bytes = content.encode(encoding)
    
    with open(target, "ab") as f:
        f.write(append_bytes)

    after_bytes = target.read_bytes()

    return {
        "success": True,
        "path": str(target),
        "appended_bytes": len(append_bytes),
        "total_bytes": len(after_bytes),
        "before_hash": _compute_hash(before_bytes),
        "after_hash": _compute_hash(after_bytes)
    }


def patch_file(path: str, patch_text: str) -> Dict[str, Any]:
    """
    WRITE OPERATION (PATCH).
    Applies precise string or diff patches to a file without overwriting the entire file.
    Fails cleanly with PATCH_CONFLICT if the patch cannot be applied cleanly.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    original_text = target.read_text(encoding="utf-8", errors="replace")
    before_hash = _compute_hash(original_text.encode("utf-8"))

    dmp = diff_match_patch()
    patches = dmp.patch_fromText(patch_text)

    if not patches:
        return {"error_code": "PATCH_CONFLICT", "message": "Failed to parse unified patch input"}

    new_text, results = dmp.patch_apply(patches, original_text)

    # Verify all patch blocks succeeded
    if not all(results):
        failed_count = results.count(False)
        return {
            "error_code": "PATCH_CONFLICT",
            "message": f"Patch application failed on {failed_count} hunk(s). Original file left unchanged.",
            "success_results": results
        }

    target.write_text(new_text, encoding="utf-8")
    after_hash = _compute_hash(new_text.encode("utf-8"))

    orig_lines = original_text.splitlines()
    new_lines = new_text.splitlines()

    return {
        "success": True,
        "path": str(target),
        "changed_lines": len(new_lines) - len(orig_lines),
        "before_hash": before_hash,
        "after_hash": after_hash
    }


def replace_text(
    path: str,
    old_text: str,
    new_text: str,
    expected_occurrences: int = 1,
    replace_all: bool = False
) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Replaces exact string occurrences in a file.
    Checks that the number of replaced occurrences matches expected_occurrences.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    content = target.read_text(encoding="utf-8", errors="replace")
    count = content.count(old_text)

    if count == 0:
        return {
            "error_code": "PATCH_CONFLICT",
            "message": f"Target text '{old_text[:50]}' was not found in file '{path}'"
        }

    if not replace_all and count != expected_occurrences:
        return {
            "error_code": "PATCH_CONFLICT",
            "message": f"Found {count} occurrences of target text, but expected exactly {expected_occurrences}."
        }

    updated_content = content.replace(old_text, new_text) if replace_all else content.replace(old_text, new_text, expected_occurrences)
    
    target.write_text(updated_content, encoding="utf-8")

    return {
        "success": True,
        "path": str(target),
        "occurrences_replaced": count if replace_all else expected_occurrences,
        "before_hash": _compute_hash(content.encode("utf-8")),
        "after_hash": _compute_hash(updated_content.encode("utf-8"))
    }


def insert_text(path: str, text: str, line_number: int) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Inserts text at a specific line number (1-indexed).
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    lines = target.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    idx = max(0, min(line_number - 1, len(lines)))

    insert_content = text if text.endswith('\n') else text + '\n'
    lines.insert(idx, insert_content)

    updated_content = "".join(lines)
    target.write_text(updated_content, encoding="utf-8")

    return {"success": True, "path": str(target), "inserted_line": idx + 1, "total_lines": len(lines)}


def delete_text_range(path: str, start_line: int, end_line: int) -> Dict[str, Any]:
    """
    DESTRUCTIVE WRITE.
    Deletes lines from start_line to end_line (1-indexed inclusive).
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    lines = target.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    s_idx = max(0, start_line - 1)
    e_idx = min(len(lines), end_line)

    if s_idx >= len(lines) or s_idx >= e_idx:
        return {"error_code": "INVALID_INPUT", "message": "Invalid line range specified"}

    del lines[s_idx:e_idx]
    updated_content = "".join(lines)
    target.write_text(updated_content, encoding="utf-8")

    return {"success": True, "path": str(target), "deleted_lines": e_idx - s_idx, "remaining_lines": len(lines)}
