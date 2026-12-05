"""Single persistent native SDK worker in an isolated Linux subprocess.

One worker initializes the SDK once, then serves subsequent images over a private
Unix-domain socket. A worker crash cannot directly crash Streamlit/FastAPI.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import socket
import sys
import time


def send_message(conn: socket.socket, obj: dict) -> None:
    conn.sendall((json.dumps(obj, separators=(',', ':')) + '\n').encode('utf-8'))


def main() -> int:
    address = sys.argv[1]
    try:
        os.unlink(address)
    except FileNotFoundError:
        pass
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(address)
    os.chmod(address, 0o600)
    server.listen(4)
    from core.sdk import activate, check
    t0 = time.monotonic()
    status = activate()  # the expensive initialization happens only ONCE
    init_time = time.monotonic() - t0
    while True:
        conn, _ = server.accept()
        with conn:
            conn.settimeout(10)
            try:
                request_data = bytearray()
                while b'\n' not in request_data:
                    chunk = conn.recv(8192)
                    if not chunk or len(request_data) > 65536:
                        raise ValueError('Invalid worker request')
                    request_data.extend(chunk)
                request = json.loads(request_data.split(b'\n', 1)[0])
                if request.get('op') == 'status':
                    send_message(conn, {'ok': True, 'ready': bool(status.get('ready')),
                                        'error': status.get('error'), 'startup_seconds': round(init_time, 2)})
                    continue
                if request.get('op') != 'check':
                    raise ValueError('Unknown operation')
                if not status.get('ready'):
                    raise RuntimeError(status.get('error') or 'SDK activation failed')
                file_path = Path(request['path'])
                image_data = file_path.read_bytes()
                start = time.monotonic()
                result = check(image_data, float(request['threshold']))
                send_message(conn, {'ok': True, 'result': result,
                                    'inference_seconds': round(time.monotonic() - start, 3),
                                    'startup_seconds': round(init_time, 2)})
            except Exception as exc:
                send_message(conn, {'ok': False, 'error': str(exc)})
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
