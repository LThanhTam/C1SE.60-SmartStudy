import time
import sys
import pytest
from src.tools.processes import (
    start_process, process_status, get_process_output,
    send_process_input, kill_process, list_processes
)


def test_process_lifecycle():
    # Start long-running python loop using sys.executable
    cmd = f'"{sys.executable}" -c "import time, sys; sys.stdout.write(\'STARTED\\n\'); sys.stdout.flush(); time.sleep(10)"'
    sp_res = start_process(cmd)
    assert "process_id" in sp_res
    pid = sp_res["process_id"]

    time.sleep(0.5)
    st_res = process_status(pid)
    assert st_res["status"] == "running"

    out_res = get_process_output(pid)
    assert "STARTED" in out_res["stdout"]

    kres = kill_process(pid)
    assert kres["success"] is True

    time.sleep(0.3)
    st_after = process_status(pid)
    assert st_after["status"] != "running"
