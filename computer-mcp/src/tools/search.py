import os
import re
import fnmatch
import shutil
import subprocess
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor
from src.security.paths import enforce_allowed_path
from src.security.validation import is_binary_content


def search_files(
    root: str,
    name_pattern: str = "*",
    extension: Optional[str] = None,
    recursive: bool = True,
    max_results: int = 200
) -> Dict[str, Any]:
    """
    READ-ONLY.
    Searches for files matching a filename pattern or extension in a directory tree.
    """
    target_root = enforce_allowed_path(root)
    if not target_root.exists() or not target_root.is_dir():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Directory '{root}' not found"}

    ext = extension.strip(".") if extension else None
    matched_files = []

    pattern = name_pattern.lower()

    if recursive:
        for dirpath, _, filenames in os.walk(target_root):
            if len(matched_files) >= max_results:
                break
            for fname in filenames:
                if ext and not fname.lower().endswith(f".{ext}"):
                    continue
                if fnmatch.fnmatch(fname.lower(), pattern):
                    full_path = os.path.join(dirpath, fname)
                    matched_files.append({"name": fname, "path": full_path})
                    if len(matched_files) >= max_results:
                        break
    else:
        for fname in os.listdir(target_root):
            full_path = os.path.join(target_root, fname)
            if os.path.isfile(full_path):
                if ext and not fname.lower().endswith(f".{ext}"):
                    continue
                if fnmatch.fnmatch(fname.lower(), pattern):
                    matched_files.append({"name": fname, "path": full_path})
                    if len(matched_files) >= max_results:
                        break

    return {
        "root": str(target_root),
        "pattern": name_pattern,
        "extension": extension,
        "results": matched_files,
        "count": len(matched_files),
        "truncated": len(matched_files) >= max_results
    }


def grep(
    root: str,
    pattern: str,
    file_glob: str = "*",
    regex: bool = False,
    case_sensitive: bool = False,
    max_results: int = 200
) -> Dict[str, Any]:
    """
    READ-ONLY.
    Searches file contents for a pattern or regular expression across multiple files.
    Tries ripgrep CLI first if installed, with fast Python multithreaded fallback.
    """
    target_root = enforce_allowed_path(root)
    if not target_root.exists() or not target_root.is_dir():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Directory '{root}' not found"}

    # Attempt ripgrep fast path if available
    rg_path = shutil.which("rg")
    if rg_path:
        cmd = [rg_path, "--line-number", "--column", "--max-count", str(max_results)]
        if not case_sensitive:
            cmd.append("-i")
        if not regex:
            cmd.append("-F")
        if file_glob != "*":
            cmd.extend(["-g", file_glob])
        cmd.extend([pattern, str(target_root)])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if res.returncode in (0, 1):
                results = []
                for line in res.stdout.splitlines():
                    parts = line.split(":", 3)
                    if len(parts) >= 4:
                        results.append({
                            "file": parts[0],
                            "line": int(parts[1]),
                            "column": int(parts[2]),
                            "matching_text": parts[3].strip()
                        })
                        if len(results) >= max_results:
                            break
                return {
                    "engine": "ripgrep",
                    "root": str(target_root),
                    "pattern": pattern,
                    "results": results,
                    "count": len(results)
                }
        except Exception:
            pass  # Fallback to Python search engine

    # Python search engine implementation
    flags = 0 if case_sensitive else re.IGNORECASE
    try:
        compiled_re = re.compile(pattern if regex else re.escape(pattern), flags)
    except Exception as e:
        return {"error_code": "INVALID_REGEX", "message": f"Regex compilation failed: {e}"}

    # Collect candidate files
    candidate_files = []
    for dirpath, _, filenames in os.walk(target_root):
        for fname in filenames:
            if fnmatch.fnmatch(fname, file_glob):
                candidate_files.append(os.path.join(dirpath, fname))

    results = []

    def _search_file(filepath):
        file_results = []
        try:
            with open(filepath, "rb") as f:
                header = f.read(2048)
                if is_binary_content(header):
                    return []
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                for line_idx, line in enumerate(f, 1):
                    match = compiled_re.search(line)
                    if match:
                        file_results.append({
                            "file": filepath,
                            "line": line_idx,
                            "column": match.start() + 1,
                            "matching_text": line.strip()
                        })
        except Exception:
            pass
        return file_results

    with ThreadPoolExecutor(max_workers=min(32, (os.cpu_count() or 4) * 4)) as executor:
        futures = [executor.submit(_search_file, fp) for fp in candidate_files]
        for fut in futures:
            if len(results) >= max_results:
                break
            res_list = fut.result()
            for item in res_list:
                results.append(item)
                if len(results) >= max_results:
                    break

    return {
        "engine": "python",
        "root": str(target_root),
        "pattern": pattern,
        "results": results,
        "count": len(results),
        "truncated": len(results) >= max_results
    }


def find_text(root: str, text: str, file_glob: str = "*", case_sensitive: bool = False) -> Dict[str, Any]:
    """
    READ-ONLY.
    Searches for literal text string matches across project files.
    """
    return grep(root=root, pattern=text, file_glob=file_glob, regex=False, case_sensitive=case_sensitive)
