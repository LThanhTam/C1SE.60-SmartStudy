import pytest
from src.security.paths import normalize_path, is_zip_slip, is_path_allowed
from src.security.validation import is_binary_content
from src.security.auth import verify_bearer_token
from src.security.audit import sanitize_payload


def test_zip_slip_detection():
    assert is_zip_slip("C:\\target\\dir", "../outside.txt") is True
    assert is_zip_slip("C:\\target\\dir", "sub/valid.txt") is False


def test_binary_detection():
    assert is_binary_content(b"Hello World\nLine 2") is False
    assert is_binary_content(b"\x00\x01\x02\xff\xfe") is True


def test_sanitize_audit_payload():
    payload = {"user": "admin", "password": "supersecretpassword123", "token": "Bearer abc"}
    sanitized = sanitize_payload(payload)
    assert sanitized["user"] == "admin"
    assert sanitized["password"] == "[REDACTED]"
    assert sanitized["token"] == "[REDACTED]"
