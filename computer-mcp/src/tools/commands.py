import os
import sys
import time
import subprocess
from typing import Dict, Any, Optional
from src.config import settings
from src.security.paths import enforce_allowed_path


def exec_command(
    command: str,
    cwd: Optional[str] = None,
    shell: Optional[str] = None,
    timeout: Optional[int] = None,
    env: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    COMMAND EXECUTION.
    Executes a shell command on the local computer under the permissions of the current user.
    Supports PowerShell, CMD, Python, Node, npm, git, docker, pytest, etc.
    Returns exit_code, stdout, stderr, and duration_ms.
    """
    target_cwd = enforce_allowed_path(cwd) if cwd else os.getcwd()
    exec_timeout = timeout if timeout is not None else settings.command_timeout_seconds
    max_output_bytes = settings.max_command_output_mb * 1024 * 1024

    full_env = os.environ.copy()
    if env:
        full_env.update(env)

    # Determine shell wrapper
    if os.name == 'nt':
        shell_choice = (shell or "powershell").lower()
        if shell_choice in ("powershell", "pwsh"):
            cmd_args = ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command]
        elif shell_choice in ("cmd", "cmd.exe"):
            cmd_args = ["cmd.exe", "/c", command]
        else:
            cmd_args = [command]
    else:
        cmd_args = ["/bin/sh", "-c", command]

    start_time = time.perf_counter()

    try:
        proc = subprocess.Popen(
            cmd_args,
            cwd=str(target_cwd),
            env=full_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        try:
            stdout_str, stderr_str = proc.communicate(timeout=exec_timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            duration_ms = (time.perf_counter() - start_time) * 1000
            return {
                "error_code": "COMMAND_TIMEOUT",
                "message": f"Command timed out after {exec_timeout} seconds",
                "exit_code": -1,
                "duration_ms": round(duration_ms, 2)
            }

        duration_ms = (time.perf_counter() - start_time) * 1000

        # Cap output size if necessary
        if len(stdout_str) > max_output_bytes:
            stdout_str = stdout_str[:max_output_bytes] + f"\n... [stdout truncated at {settings.max_command_output_mb}MB]"
        if len(stderr_str) > max_output_bytes:
            stderr_str = stderr_str[:max_output_bytes] + f"\n... [stderr truncated at {settings.max_command_output_mb}MB]"

        return {
            "exit_code": proc.returncode,
            "stdout": stdout_str,
            "stderr": stderr_str,
            "duration_ms": round(duration_ms, 2),
            "command": command,
            "cwd": str(target_cwd)
        }

    except Exception as e:
        duration_ms = (time.perf_counter() - start_time) * 1000
        return {
            "error_code": "INTERNAL_ERROR",
            "message": str(e),
            "exit_code": -1,
            "duration_ms": round(duration_ms, 2)
        }
