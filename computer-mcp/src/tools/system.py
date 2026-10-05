import os
import sys
import platform
import shutil
import getpass
import psutil
from typing import Dict, Any, Optional
from src.security.audit import sanitize_payload
from src.security.paths import enforce_allowed_path


def system_info() -> Dict[str, Any]:
    """
    READ-ONLY.
    Gathers detailed system specifications: OS version, CPU, RAM usage, Python/Node versions, hostname, and current user.
    Does not leak secrets or credentials.
    """
    try:
        mem = psutil.virtual_memory()
        mem_info = {
            "total_gb": round(mem.total / (1024**3), 2),
            "available_gb": round(mem.available / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "percent_used": mem.percent
        }
    except Exception:
        mem_info = {}

    node_version = None
    node_path = shutil.which("node")
    if node_path:
        try:
            import subprocess
            res = subprocess.run([node_path, "--version"], capture_output=True, text=True, timeout=3)
            if res.returncode == 0:
                node_version = res.stdout.strip()
        except Exception:
            pass

    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "os_version": platform.version(),
        "architecture": platform.machine(),
        "hostname": platform.node(),
        "cpu_cores_physical": psutil.cpu_count(logical=False),
        "cpu_cores_logical": psutil.cpu_count(logical=True),
        "memory": mem_info,
        "python_version": sys.version.split()[0],
        "node_version": node_version,
        "current_user": getpass.getuser(),
        "current_working_directory": os.getcwd()
    }


def get_environment(filter_sensitive: bool = True) -> Dict[str, Any]:
    """
    READ-ONLY.
    Retrieves system environment variables. Sensitive key patterns (passwords, tokens, keys) are automatically sanitized.
    """
    env_vars = dict(os.environ)
    if filter_sensitive:
        env_vars = sanitize_payload(env_vars)
    return {"environment": env_vars, "count": len(env_vars)}


def which_command(command: str) -> Dict[str, Any]:
    """
    READ-ONLY.
    Resolves the executable path of a command line tool (e.g. git, python, npm, docker).
    """
    found_path = shutil.which(command)
    return {
        "command": command,
        "found": found_path is not None,
        "path": found_path
    }


def disk_usage(path: str = "C:\\") -> Dict[str, Any]:
    """
    READ-ONLY.
    Returns total, used, and free disk space statistics for a given path/drive.
    """
    target = enforce_allowed_path(path)
    try:
        usage = psutil.disk_usage(str(target))
        return {
            "path": str(target),
            "total_bytes": usage.total,
            "used_bytes": usage.used,
            "free_bytes": usage.free,
            "total_gb": round(usage.total / (1024**3), 2),
            "free_gb": round(usage.free / (1024**3), 2),
            "percent_used": usage.percent
        }
    except Exception as e:
        return {"error_code": "INTERNAL_ERROR", "message": str(e), "path": path}
