import pytest
import os
from src.tools.commands import exec_command


def test_exec_command_echo():
    res = exec_command("echo 'Hello MCP'", shell="powershell")
    assert res["exit_code"] == 0
    assert "Hello MCP" in res["stdout"]


def test_exec_command_python():
    res = exec_command("python --version")
    assert res["exit_code"] == 0
    assert "Python" in res["stdout"] or "Python" in res["stderr"]


def test_exec_command_timeout():
    res = exec_command("python -c \"import time; time.sleep(10)\"", timeout=1)
    assert res["error_code"] == "COMMAND_TIMEOUT"
    assert res["exit_code"] == -1
