#!/usr/bin/env python3
"""Convenience wrapper delegating to backend/scripts/check_data_consistency.py."""

import sys
from pathlib import Path

BACKEND_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "backend" / "scripts"
if str(BACKEND_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_SCRIPTS_DIR))

from check_data_consistency import audit_and_repair, main  # noqa: E402, F401


if __name__ == "__main__":
    raise SystemExit(main())
