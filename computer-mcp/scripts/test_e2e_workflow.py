import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import tempfile
from src.tools.filesystem import get_roots, list_directory
from src.tools.editing import write_file, read_file, patch_file
from src.tools.search import grep
from src.tools.commands import exec_command
from src.tools.processes import start_process, kill_process


def main():
    print("Testing get_roots...")
    roots = get_roots()
    assert len(roots["drives"]) > 0

    with tempfile.TemporaryDirectory() as tmpdir:
        fpath = os.path.join(tmpdir, "demo.txt")
        print("Testing write_file...")
        wres = write_file(fpath, "Initial line\nTarget KEYWORD line\n")
        assert wres["success"] is True

        print("Testing read_file...")
        rres = read_file(fpath)
        assert "Target KEYWORD line" in rres["content"]

        print("Testing patch_file...")
        patch_str = """@@ -1,2 +1,2 @@
 Initial line
-Target KEYWORD line
+Target MODIFIED line
"""
        pres = patch_file(fpath, patch_str)
        assert pres["success"] is True
        assert "MODIFIED line" in read_file(fpath)["content"]

        print("Testing grep...")
        gres = grep(tmpdir, "MODIFIED")
        assert gres["count"] == 1

        print("Testing exec_command...")
        cres = exec_command("python --version")
        assert cres["exit_code"] == 0

        print("Testing start_process & kill_process...")
        spres = start_process(f'"{sys.executable}" -c "import time; time.sleep(10)"')
        assert "process_id" in spres
        kres = kill_process(spres["process_id"])
        assert kres["success"] is True

    print("Direct tool workflow assertions PASSED.")


if __name__ == "__main__":
    main()
