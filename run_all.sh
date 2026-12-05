#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
case "${1:-}" in
  -s|--streamlit)
    port="${STREAMLIT_PORT:-}"
    if [[ -z "$port" ]]; then
      port="$(python3 - <<'PORT_CHECK'
from socket import AF_INET, SOCK_STREAM, socket

for port in range(8501, 8601):
    with socket(AF_INET, SOCK_STREAM) as listener:
        try:
            listener.bind(("0.0.0.0", port))
        except OSError:
            continue
    print(port)
    break
else:
    raise SystemExit("No free Streamlit port found from 8501 to 8600. Set STREAMLIT_PORT to a free port.")
PORT_CHECK
)"
    fi
    echo "Streamlit URL: http://localhost:$port"
    exec python3 -m streamlit run streamlit/app.py --server.address 0.0.0.0 \
      --server.port "$port" --server.headless true --browser.gatherUsageStats false
    ;;
  -f|--fastapi) exec python3 -m uvicorn app:app --app-dir fastapi --host 0.0.0.0 --port "${PORT:-9000}" ;;
  *) echo 'Usage: ./run_all.sh -s  (Streamlit UI) | ./run_all.sh -f  (FastAPI /docs)' ; exit 2 ;;
esac
