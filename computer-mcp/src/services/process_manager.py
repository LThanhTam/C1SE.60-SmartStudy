import os
import sys
import uuid
import time
import subprocess
import threading
import datetime
from collections import deque
from typing import Dict, Any, List, Optional


class ManagedProcess:
    def __init__(self, process_id: str, command: str, cwd: str, popen_proc: subprocess.Popen, max_buffer_bytes: int = 2 * 1024 * 1024):
        self.process_id = process_id
        self.command = command
        self.cwd = cwd
        self.proc = popen_proc
        self.pid = popen_proc.pid
        self.start_time = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        self._stdout_buffer = deque()
        self._stderr_buffer = deque()
        self._buffer_lock = threading.Lock()
        self.max_buffer_bytes = max_buffer_bytes
        self.current_buffer_bytes = 0

        # Reader threads
        self.stdout_thread = threading.Thread(target=self._read_stream, args=(self.proc.stdout, "stdout"), daemon=True)
        self.stderr_thread = threading.Thread(target=self._read_stream, args=(self.proc.stderr, "stderr"), daemon=True)
        self.stdout_thread.start()
        self.stderr_thread.start()

    def _read_stream(self, stream, stream_type: str):
        if not stream:
            return
        while True:
            line = stream.readline()
            if not line:
                break
            text = line.decode('utf-8', errors='replace')
            with self._buffer_lock:
                entry = (stream_type, text)
                entry_len = len(text)
                self._stdout_buffer.append(entry) if stream_type == "stdout" else self._stderr_buffer.append(entry)
                self.current_buffer_bytes += entry_len

                # Evict old logs if exceeding buffer limit
                while self.current_buffer_bytes > self.max_buffer_bytes and (self._stdout_buffer or self._stderr_buffer):
                    if self._stdout_buffer:
                        removed = self._stdout_buffer.popleft()
                    else:
                        removed = self._stderr_buffer.popleft()
                    self.current_buffer_bytes -= len(removed[1])

    def get_status(self) -> Dict[str, Any]:
        return_code = self.proc.poll()
        if return_code is None:
            status_str = "running"
        else:
            status_str = "completed" if return_code == 0 else f"failed (exit code {return_code})"

        return {
            "process_id": self.process_id,
            "pid": self.pid,
            "command": self.command,
            "cwd": self.cwd,
            "status": status_str,
            "exit_code": return_code,
            "started_at": self.start_time
        }

    def get_output(self, clear_read: bool = False) -> Dict[str, str]:
        with self._buffer_lock:
            stdout_text = "".join(item[1] for item in self._stdout_buffer)
            stderr_text = "".join(item[1] for item in self._stderr_buffer)
            if clear_read:
                self._stdout_buffer.clear()
                self._stderr_buffer.clear()
                self.current_buffer_bytes = 0
        return {"stdout": stdout_text, "stderr": stderr_text}

    def send_input(self, input_str: str) -> bool:
        if self.proc.poll() is not None:
            return False
        try:
            if self.proc.stdin:
                self.proc.stdin.write(input_str.encode('utf-8'))
                if not input_str.endswith('\n'):
                    self.proc.stdin.write(b'\n')
                self.proc.stdin.flush()
                return True
        except Exception:
            return False
        return False

    def kill(self) -> bool:
        if self.proc.poll() is not None:
            return True
        try:
            self.proc.terminate()
            time.sleep(0.2)
            if self.proc.poll() is None:
                self.proc.kill()
            return True
        except Exception:
            return False


class ProcessManager:
    def __init__(self):
        self._processes: Dict[str, ManagedProcess] = {}
        self._lock = threading.Lock()

    def start_process(self, command: str, cwd: str, env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        process_id = f"proc-{uuid.uuid4().hex[:8]}"
        
        target_cwd = cwd if cwd else os.getcwd()
        full_env = os.environ.copy()
        if env:
            full_env.update(env)

        # On Windows, execute via shell=True or direct args
        if os.name == 'nt':
            popen_proc = subprocess.Popen(
                command,
                cwd=target_cwd,
                env=full_env,
                shell=True,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=-1
            )
        else:
            popen_proc = subprocess.Popen(
                ["/bin/sh", "-c", command],
                cwd=target_cwd,
                env=full_env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=-1
            )

        managed = ManagedProcess(process_id, command, target_cwd, popen_proc)
        with self._lock:
            self._processes[process_id] = managed

        return managed.get_status()

    def get_status(self, process_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            managed = self._processes.get(process_id)
            if not managed:
                return None
            return managed.get_status()

    def get_output(self, process_id: str, clear_read: bool = False) -> Optional[Dict[str, str]]:
        with self._lock:
            managed = self._processes.get(process_id)
            if not managed:
                return None
            return managed.get_output(clear_read=clear_read)

    def send_input(self, process_id: str, input_str: str) -> bool:
        with self._lock:
            managed = self._processes.get(process_id)
            if not managed:
                return False
            return managed.send_input(input_str)

    def kill_process(self, process_id: str) -> bool:
        with self._lock:
            managed = self._processes.get(process_id)
            if not managed:
                return False
            return managed.kill()

    def list_processes(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [proc.get_status() for proc in self._processes.values()]

    def shutdown_all(self):
        with self._lock:
            for proc in self._processes.values():
                proc.kill()


process_manager = ProcessManager()
