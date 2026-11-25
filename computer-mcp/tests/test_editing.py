import pytest
import os
from src.tools.editing import (
    write_file, read_file, read_file_range, tail_file, append_file,
    patch_file, replace_text, insert_text, delete_text_range, read_binary_metadata
)


def test_write_and_read_file(tmp_path):
    fpath = tmp_path / "test.txt"
    wres = write_file(str(fpath), "Line 1\nLine 2\nLine 3\n")
    assert wres["success"] is True
    assert "after_hash" in wres

    rres = read_file(str(fpath))
    assert rres["content"] == "Line 1\nLine 2\nLine 3\n"

    rrange = read_file_range(str(fpath), start_line=2, end_line=2)
    assert rrange["content"] == "Line 2\n"

    rtail = tail_file(str(fpath), num_lines=1)
    assert rtail["content"] == "Line 3\n"


def test_append_and_replace_text(tmp_path):
    fpath = tmp_path / "test.txt"
    write_file(str(fpath), "Hello World")
    append_file(str(fpath), " Again")
    
    rres = read_file(str(fpath))
    assert rres["content"] == "Hello World Again"

    rrep = replace_text(str(fpath), "World", "MCP", expected_occurrences=1)
    assert rrep["success"] is True
    assert read_file(str(fpath))["content"] == "Hello MCP Again"


def test_patch_file(tmp_path):
    fpath = tmp_path / "code.py"
    write_file(str(fpath), "def foo():\n    return 42\n")

    # Unified diff patch
    patch_str = """@@ -1,2 +1,2 @@
 def foo():
-    return 42
+    return 100
"""
    pres = patch_file(str(fpath), patch_str)
    assert pres["success"] is True
    assert "return 100" in read_file(str(fpath))["content"]


def test_insert_and_delete_lines(tmp_path):
    fpath = tmp_path / "lines.txt"
    write_file(str(fpath), "Line A\nLine C\n")

    insert_text(str(fpath), "Line B", line_number=2)
    assert read_file(str(fpath))["content"] == "Line A\nLine B\nLine C\n"

    delete_text_range(str(fpath), start_line=2, end_line=2)
    assert read_file(str(fpath))["content"] == "Line A\nLine C\n"
