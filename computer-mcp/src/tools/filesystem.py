import os
import datetime
from typing import Dict, Any, List, Optional
from src.security.paths import enforce_allowed_path, discover_windows_drives


def get_roots() -> Dict[str, Any]:
    """
    READ-ONLY.
    Lists all accessible filesystem drive roots (e.g. C:\\, D:\\, E:\\) on the computer with capacity stats.
    Use this tool to inspect available drives before navigating paths.
    """
    drives = discover_windows_drives()
    return {"drives": drives, "count": len(drives)}


def path_exists(path: str) -> Dict[str, Any]:
    """
    READ-ONLY.
    Checks whether a file or directory exists at the target path.
    """
    target = enforce_allowed_path(path)
    exists = target.exists()
    is_dir = target.is_dir() if exists else False
    is_file = target.is_file() if exists else False
    return {
        "path": str(target),
        "exists": exists,
        "is_directory": is_dir,
        "is_file": is_file
    }


def stat_path(path: str) -> Dict[str, Any]:
    """
    READ-ONLY.
    Retrieves detailed metadata stats for a file or directory.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "FILE_NOT_FOUND", "message": f"Path '{path}' does not exist", "path": path}
    
    st = target.stat()
    created_at = datetime.datetime.fromtimestamp(st.st_ctime, datetime.timezone.utc).isoformat()
    modified_at = datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).isoformat()
    accessed_at = datetime.datetime.fromtimestamp(st.st_atime, datetime.timezone.utc).isoformat()

    return {
        "path": str(target),
        "name": target.name,
        "is_directory": target.is_dir(),
        "is_file": target.is_file(),
        "is_symlink": target.is_symlink(),
        "size_bytes": st.st_size,
        "created_at": created_at,
        "modified_at": modified_at,
        "accessed_at": accessed_at,
        "permissions_octal": oct(st.st_mode)[-4:]
    }


def list_directory(path: str, include_hidden: bool = False) -> Dict[str, Any]:
    """
    READ-ONLY.
    Lists items inside a directory at the given path.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Directory '{path}' does not exist", "path": path}
    if not target.is_dir():
        return {"error_code": "INVALID_PATH", "message": f"Path '{path}' is a file, not a directory", "path": path}

    entries = []
    try:
        with os.scandir(target) as it:
            for entry in it:
                if not include_hidden and entry.name.startswith('.'):
                    continue
                try:
                    st = entry.stat(follow_symlinks=False)
                    entries.append({
                        "name": entry.name,
                        "path": entry.path,
                        "is_directory": entry.is_dir(),
                        "is_file": entry.is_file(),
                        "size_bytes": st.st_size
                    })
                except OSError:
                    entries.append({
                        "name": entry.name,
                        "path": entry.path,
                        "is_directory": entry.is_dir(),
                        "is_file": entry.is_file(),
                        "size_bytes": 0
                    })
    except PermissionError:
        return {"error_code": "ACCESS_DENIED", "message": f"Access denied to directory '{path}'", "path": path}

    # Sort directories first, then files
    entries.sort(key=lambda x: (not x["is_directory"], x["name"].lower()))
    return {"path": str(target), "entries": entries, "count": len(entries)}


def list_tree(path: str, max_depth: int = 3, max_entries: int = 500, include_hidden: bool = False) -> Dict[str, Any]:
    """
    READ-ONLY.
    Recursively builds a tree listing of files and directories up to max_depth to prevent infinite loops.
    """
    target = enforce_allowed_path(path)
    if not target.exists() or not target.is_dir():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Directory '{path}' invalid or not found", "path": path}

    tree_entries = []
    count = 0

    def _walk(curr_path, depth):
        nonlocal count
        if depth > max_depth or count >= max_entries:
            return
        try:
            with os.scandir(curr_path) as it:
                sorted_entries = sorted(list(it), key=lambda e: (not e.is_dir(), e.name.lower()))
                for entry in sorted_entries:
                    if count >= max_entries:
                        break
                    if not include_hidden and entry.name.startswith('.'):
                        continue
                    
                    count += 1
                    item_info = {
                        "name": entry.name,
                        "path": entry.path,
                        "depth": depth,
                        "is_directory": entry.is_dir(),
                        "is_file": entry.is_file()
                    }
                    tree_entries.append(item_info)
                    if entry.is_dir():
                        _walk(entry.path, depth + 1)
        except (PermissionError, OSError):
            pass

    _walk(target, 1)
    return {
        "root": str(target),
        "max_depth": max_depth,
        "entries": tree_entries,
        "total_entries": len(tree_entries),
        "truncated": count >= max_entries
    }
