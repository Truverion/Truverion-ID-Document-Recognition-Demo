"""Child-process entrypoint: all native SDK initialization happens here."""
from __future__ import annotations
import json
from pathlib import Path
import sys

def main() -> int:
    try:
        from core.sdk import check
        data = Path(sys.argv[1]).read_bytes()
        result = check(data, float(sys.argv[2]))
        print(json.dumps({'ok': True, 'result': result}), flush=True)
        return 0
    except Exception as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}), flush=True)
        return 0

if __name__ == '__main__':
    raise SystemExit(main())
