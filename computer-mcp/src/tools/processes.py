from typing import Dict, Any, List, Optional
from src.services.process_manager import process_manager
from src.security.paths import enforce_allowed_path


def start_process(command: str, cwd: Optional[str] = None, env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """
    PROCESS MANAGER.
    Launches a long-running background process (e.g. 'npm run dev', 'python server.py', build watchers).
    Returns process_id, pid, and status.
    """
    target_cwd = str(enforce_allowed_path(cwd)) if cwd else ""
    return process_manager.start_process(command=command, cwd=target_cwd, env=env)


def process_status(process_id: str) -> Dict[str, Any]:
    """
    PROCESS MANAGER.
    Queries the current running status and exit code of a long-running process.
    """
    res = process_manager.get_status(process_id)
    if not res:
        return {"error_code": "PROCESS_NOT_FOUND", "message": f"Process ID '{process_id}' not found"}
    return res


def get_process_output(process_id: str, clear_read: bool = False) -> Dict[str, Any]:
    """
    PROCESS MANAGER.
    Reads captured incremental stdout and stderr output logs from a background process.
    Set clear_read=True to purge read buffer for streaming logs.
    """
    res = process_manager.get_output(process_id, clear_read=clear_read)
    if not res:
        return {"error_code": "PROCESS_NOT_FOUND", "message": f"Process ID '{process_id}' not found"}
    return {"process_id": process_id, **res}


def send_process_input(process_id: str, input_data: str) -> Dict[str, Any]:
    """
    PROCESS MANAGER.
    Sends standard input (stdin) text to an active interactive background process.
    """
    success = process_manager.send_input(process_id, input_data)
    if not success:
        return {"error_code": "PROCESS_NOT_FOUND", "message": f"Failed to send input to process '{process_id}' (process closed or not found)"}
    return {"success": True, "process_id": process_id}


def kill_process(process_id: str) -> Dict[str, Any]:
    """
    DESTRUCTIVE PROCESS MANAGER.
    Terminates or kills an active background process.
    """
    success = process_manager.kill_process(process_id)
    if not success:
        return {"error_code": "PROCESS_NOT_FOUND", "message": f"Process ID '{process_id}' not found"}
    return {"success": True, "process_id": process_id, "message": "Process terminated successfully"}


def list_processes() -> Dict[str, Any]:
    """
    PROCESS MANAGER.
    Lists all background processes currently tracked by the server.
    """
    procs = process_manager.list_processes()
    return {"processes": procs, "count": len(procs)}
