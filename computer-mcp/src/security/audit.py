import os
import json
import time
import datetime
import logging
from typing import Dict, Any, Optional
from src.config import settings

logger = logging.getLogger("computer-mcp.audit")

SENSITIVE_KEYS = {
    "password", "secret", "token", "auth", "authorization", 
    "api_key", "apikey", "private_key", "passphrase"
}


def sanitize_payload(obj: Any) -> Any:
    """
    Recursively redacts sensitive values from log payloads.
    """
    if isinstance(obj, dict):
        sanitized = {}
        for k, v in obj.items():
            if any(s in k.lower() for s in SENSITIVE_KEYS):
                sanitized[k] = "[REDACTED]"
            else:
                sanitized[k] = sanitize_payload(v)
        return sanitized
    elif isinstance(obj, list):
        return [sanitize_payload(item) for item in obj]
    elif isinstance(obj, str):
        if len(obj) > 1000:
            return obj[:1000] + f"... [truncated {len(obj)-1000} chars]"
        return obj
    return obj


def log_audit_event(
    tool_name: str,
    params: Dict[str, Any],
    success: bool,
    duration_ms: float,
    error: Optional[str] = None
) -> None:
    """
    Logs structured audit event to file and console logger.
    """
    if not settings.audit_log_enabled:
        return

    event = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tool": tool_name,
        "params": sanitize_payload(params),
        "success": success,
        "duration_ms": round(duration_ms, 2),
        "error": error
    }

    log_line = json.dumps(event, ensure_ascii=False)
    
    if settings.audit_log_file:
        try:
            log_dir = os.path.dirname(settings.audit_log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir, exist_ok=True)
            with open(settings.audit_log_file, "a", encoding="utf-8") as f:
                f.write(log_line + "\n")
        except Exception as e:
            logger.error(f"Failed to write to audit log file: {e}")

    logger.info(f"AUDIT | Tool: {tool_name} | Success: {success} | Duration: {duration_ms:.1f}ms")
