import pytest
from src.tools.search import search_files, grep, find_text
from src.tools.editing import write_file


def test_search_files(tmp_path):
    (tmp_path / "a.py").write_text("print(1)")
    (tmp_path / "b.txt").write_text("hello")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.py").write_text("print(2)")

    sres = search_files(str(tmp_path), name_pattern="*.py", recursive=True)
    assert sres["count"] == 2
    fnames = [r["name"] for r in sres["results"]]
    assert "a.py" in fnames
    assert "c.py" in fnames


def test_grep(tmp_path):
    (tmp_path / "file1.txt").write_text("Target KEYWORD present\nAnother line")
    (tmp_path / "file2.txt").write_text("No match here")

    gres = grep(str(tmp_path), pattern="KEYWORD", case_sensitive=True)
    assert gres["count"] == 1
    assert "file1.txt" in gres["results"][0]["file"]
    assert gres["results"][0]["line"] == 1

    fres = find_text(str(tmp_path), text="keyword", case_sensitive=False)
    assert fres["count"] == 1
