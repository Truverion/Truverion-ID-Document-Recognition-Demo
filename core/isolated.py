"""Fast, crash-isolated native SDK access with a reused worker process."""
from __future__ import annotations

import atexit
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

from .sdk import MAX_BYTES, THRESHOLD

ROOT = Path(__file__).resolve().parent.parent
_shared = None
_shared_lock = threading.RLock()


def sdk_configuration() -> dict:
    license_present = bool(os.getenv('LICENSE_KEY', '').strip()) or (ROOT / 'license.txt').is_file()
    engine_present = (ROOT / 'engine' / 'header.py').is_file() or (ROOT / 'engine' / 'header.so').is_file()
    model_present = (ROOT / 'engine' / 'model').is_dir()
    return {'ready': license_present and engine_present and model_present,
            'error': None if license_present and engine_present and model_present else 'SDK installation is incomplete',
            'isolation': 'persistent subprocess', 'activated': False}


class PersistentSDK:
    def __init__(self):
        self.lock = threading.RLock()
        self.directory = tempfile.mkdtemp(prefix='truverion_sdk_')
        os.chmod(self.directory, 0o700)
        self.socket_path = str(Path(self.directory) / 'worker.sock')
        self.process = None
        self.log = None
        self.start()

    def start(self):
        if self.process is not None and self.process.poll() is None:
            return
        self.log = open(Path(self.directory) / 'worker.log', 'ab', buffering=0)
        env = os.environ.copy()
        env['PYTHONPATH'] = str(ROOT) + os.pathsep + env.get('PYTHONPATH', '')
        # Cap auxiliary numerical-library threads in small Ubuntu VMs.
        for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
            env.setdefault(key, '1')
        self.process = subprocess.Popen(
            [sys.executable, '-m', 'core.persistent_worker', self.socket_path],
            cwd=str(ROOT), env=env, stdin=subprocess.DEVNULL,
            stdout=self.log, stderr=self.log, start_new_session=True,
        )

    def communicate(self, request: dict, timeout: float):
        deadline = time.monotonic() + timeout
        while True:
            if self.process.poll() is not None:
                code = self.process.returncode
                hint = (' (possible out-of-memory kill)' if code == -9 else
                        ' (possible native SDK crash)' if code == -11 else '')
                raise RuntimeError(f'Native SDK worker stopped with code {code}{hint}. The UI is still running.')
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RuntimeError(f'Native SDK timed out after {timeout:.0f} seconds. The UI remains available.')
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
                    conn.settimeout(min(remaining, 1.0))
                    conn.connect(self.socket_path)
                    conn.sendall((json.dumps(request) + '\n').encode('utf-8'))
                    conn.settimeout(max(0.1, deadline - time.monotonic()))
                    response = bytearray()
                    while b'\n' not in response:
                        chunk = conn.recv(65536)
                        if not chunk:
                            raise RuntimeError('Native SDK worker closed the connection.')
                        response.extend(chunk)
                        if len(response) > 2_000_000:
                            raise RuntimeError('Oversized SDK response')
                    return json.loads(response.split(b'\n', 1)[0])
            except (FileNotFoundError, ConnectionRefusedError, ConnectionResetError, socket.timeout) as exc:
                if isinstance(exc, socket.timeout) and Path(self.socket_path).exists():
                    if self.process.poll() is not None:
                        continue
                    raise RuntimeError(f'Native SDK did not respond within {timeout:.0f} seconds') from exc
                time.sleep(min(0.12, max(0, deadline - time.monotonic())))
            except OSError as exc:
                raise RuntimeError(f'Native SDK connection failed: {exc}') from exc

    def check(self, raw: bytes, threshold: float) -> dict:
        timeout = max(5, int(os.getenv('ID_LIVENESS_TIMEOUT', '120')))
        with self.lock:
            if self.process.poll() is not None:
                self.start()  # one restart attempt on next request after a crash
            image_file = Path(self.directory) / 'input.bin'
            try:
                image_file.write_bytes(raw)
                response = self.communicate({'op': 'check', 'path': str(image_file),
                                             'threshold': threshold}, timeout)
            finally:
                image_file.unlink(missing_ok=True)
            if not response.get('ok'):
                raise RuntimeError(str(response.get('error') or 'Native SDK returned an error'))
            return response

    def close(self):
        if self.process is not None and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.process.kill()
        if self.log:
            self.log.close()
        shutil.rmtree(self.directory, ignore_errors=True)


def get_worker() -> PersistentSDK:
    global _shared
    with _shared_lock:
        if _shared is None:
            _shared = PersistentSDK()
            atexit.register(_shared.close)
        return _shared


def prewarm_sdk() -> None:
    """Launch the worker immediately without blocking page rendering."""
    if sdk_configuration()['ready']:
        get_worker()


def check_isolated(raw: bytes, threshold: float = THRESHOLD) -> dict:
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError('Invalid image size (maximum 15 MB).')
    if not 0 <= threshold <= 1:
        raise ValueError('Threshold must be between 0 and 1')
    return get_worker().check(raw, threshold)['result']


def check_isolated_timed(raw: bytes, threshold: float = THRESHOLD) -> tuple[dict, float, float]:
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError('Invalid image size (maximum 15 MB).')
    if not 0 <= threshold <= 1:
        raise ValueError('Threshold must be between 0 and 1')
    response = get_worker().check(raw, threshold)
    return response['result'], float(response['inference_seconds']), float(response['startup_seconds'])
