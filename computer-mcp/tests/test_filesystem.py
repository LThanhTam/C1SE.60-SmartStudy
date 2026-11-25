import pytest
import os
import tempfile
from src.tools.filesystem import get_roots, list_directory, list_tree, stat_path, path_exists


def test_get_roots():
    res = get_roots()
    assert "drives" in res
    assert res["count"] > 0
    assert any(d["exists"] for d in res["drives"])


def test_path_exists_and_stat(tmp_path):
    test_file = tmp_path / "sample.txt"
    test_file.write_text("Hello World", encoding="utf-8")

    exists_res = path_exists(str(test_file))
    assert exists_res["exists"] is True
    assert exists_res["is_file"] is True
    assert exists_res["is_directory"] is False

    stat_res = stat_path(str(test_file))
    assert stat_res["name"] == "sample.txt"
    assert stat_res["size_bytes"] == 11


def test_list_directory_and_tree(tmp_path):
    sub = tmp_path / "subdir"
    sub.mkdir()
    (sub / "f1.txt").write_text("f1")
    (sub / "f2.txt").write_text("f2")

    list_res = list_directory(str(sub))
    assert list_res["count"] == 2
    names = [e["name"] for e in list_res["entries"]]
    assert "f1.txt" in names
    assert "f2.txt" in names

    tree_res = list_tree(str(tmp_path), max_depth=2)
    assert tree_res["total_entries"] >= 3
