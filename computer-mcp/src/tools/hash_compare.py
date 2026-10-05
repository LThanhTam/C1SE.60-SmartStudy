import hashlib
import difflib
from typing import Dict, Any
from src.security.paths import enforce_allowed_path
from src.security.validation import is_binary_content


def file_hash(path: str, algorithm: str = "sha256") -> Dict[str, Any]:
    """
    READ-ONLY.
    Computes cryptographic checksum (SHA256, MD5, SHA1) of a file.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}

    algo = algorithm.lower()
    if algo == "sha256":
        hasher = hashlib.sha256()
    elif algo == "md5":
        hasher = hashlib.md5()
    elif algo == "sha1":
        hasher = hashlib.sha1()
    else:
        return {"error_code": "INVALID_INPUT", "message": f"Unsupported hash algorithm '{algorithm}'"}

    with open(target, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)

    return {
        "path": str(target),
        "algorithm": algo,
        "hash": hasher.hexdigest(),
        "file_size_bytes": target.stat().st_size
    }


def compare_files(file1: str, file2: str) -> Dict[str, Any]:
    """
    READ-ONLY.
    Compares two files and reports whether they are identical, size differences, hashes, and line diffs.
    """
    t1 = enforce_allowed_path(file1)
    t2 = enforce_allowed_path(file2)

    if not t1.exists() or not t1.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File 1 '{file1}' not found"}
    if not t2.exists() or not t2.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File 2 '{file2}' not found"}

    s1 = t1.stat().st_size
    s2 = t2.stat().st_size

    h1 = file_hash(str(t1), "sha256")["hash"]
    h2 = file_hash(str(t2), "sha256")["hash"]

    identical = (h1 == h2)

    text_diff = None
    if not identical and s1 < 5 * 1024 * 1024 and s2 < 5 * 1024 * 1024:
        raw1 = t1.read_bytes()
        raw2 = t2.read_bytes()
        if not is_binary_content(raw1) and not is_binary_content(raw2):
            lines1 = raw1.decode("utf-8", errors="replace").splitlines(keepends=True)
            lines2 = raw2.decode("utf-8", errors="replace").splitlines(keepends=True)
            diff = difflib.unified_diff(
                lines1, lines2,
                fromfile=t1.name, tofile=t2.name,
                n=3
            )
            text_diff = "".join(diff)

    return {
        "file1": str(t1),
        "file2": str(t2),
        "identical": identical,
        "size1_bytes": s1,
        "size2_bytes": s2,
        "size_difference": abs(s1 - s2),
        "hash1_sha256": h1,
        "hash2_sha256": h2,
        "unified_diff": text_diff
    }
