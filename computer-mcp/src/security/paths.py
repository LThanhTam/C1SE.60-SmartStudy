import os
import string
import pathlib
from typing import List, Dict, Any, Optional
from src.config import settings


def normalize_path(path_str: str) -> pathlib.Path:
    """
    Normalizes a path string to an absolute resolved pathlib.Path object on Windows.
    """
    if not path_str or not path_str.strip():
        raise ValueError("Invalid path: path string cannot be empty")
    
    # Clean quotes
    cleaned = path_str.strip('"\' ')
    path_obj = pathlib.Path(cleaned).expanduser()
    
    try:
        resolved = path_obj.resolve(strict=False)
    except Exception as e:
        resolved = path_obj.absolute()
        
    return resolved


def is_path_allowed(path_str: str) -> bool:
    """
    Checks if a target path is allowed under current configuration rules.
    If ALLOWED_ROOTS is set, path must reside within one of the specified allowed root directories.
    If ALLOWED_ROOTS is empty, any path accessible by the current OS user process is permitted.
    """
    target = normalize_path(path_str)
    allowed_roots = settings.get_allowed_roots_list()
    
    if not allowed_roots:
        return True
        
    for root in allowed_roots:
        root_path = normalize_path(root)
        try:
            target.relative_to(root_path)
            return True
        except ValueError:
            continue
            
    return False


def enforce_allowed_path(path_str: str) -> pathlib.Path:
    """
    Enforces path restrictions. Raises PermissionError if not allowed.
    """
    target = normalize_path(path_str)
    if not is_path_allowed(path_str):
        raise PermissionError(f"Access Denied: Path '{path_str}' is outside allowed root directories.")
    return target


def discover_windows_drives() -> List[Dict[str, Any]]:
    r"""
    Discovers all available drive letters on Windows (e.g., C:\, D:\, E:\) with system drive information.
    """
    drives = []
    if os.name == 'nt':
        import ctypes
        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        for letter in string.ascii_uppercase:
            if bitmask & 1:
                drive_path = f"{letter}:\\"
                drive_info = {"drive": drive_path, "letter": letter, "exists": os.path.exists(drive_path)}
                try:
                    import psutil
                    usage = psutil.disk_usage(drive_path)
                    drive_info.update({
                        "total_bytes": usage.total,
                        "free_bytes": usage.free,
                        "used_bytes": usage.used,
                        "percent_used": usage.percent
                    })
                except Exception:
                    drive_info.update({"total_bytes": 0, "free_bytes": 0, "used_bytes": 0, "percent_used": 0.0})
                drives.append(drive_info)
            bitmask >>= 1
    else:
        # Posix fallback
        drives.append({
            "drive": "/",
            "letter": "/",
            "exists": True,
            "total_bytes": 0,
            "free_bytes": 0,
            "used_bytes": 0,
            "percent_used": 0.0
        })
    return drives


def is_zip_slip(target_dir: str, archive_member_path: str) -> bool:
    """
    Protects against Zip-Slip vulnerabilities by verifying extracted target paths stay within target directory.
    """
    base_dir = normalize_path(target_dir)
    extracted_path = (base_dir / archive_member_path).resolve(strict=False)
    try:
        extracted_path.relative_to(base_dir)
        return False
    except ValueError:
        return True
