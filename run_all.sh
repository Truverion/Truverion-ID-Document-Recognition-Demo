#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}"
# Never request an administrator password during application runtime.
# Block plain `sudo` commands launched by an SDK child process instead of
# opening an interactive password prompt in the Streamlit terminal.
export PATH="$ROOT/runtime_guard:$PATH"
export SUDO_ASKPASS=/bin/false
export SUDO_PROMPT='TRUVERION runtime must not invoke sudo: '

PYTHON=python3
if [[ -x .venv/bin/python ]]; then
    PYTHON=.venv/bin/python
fi

# Repair a pre-existing OCR helper only when it is a regular user-owned ELF.
# A helper created later by the SDK can be repaired by the narrow sudo guard.
"$PYTHON" "$ROOT/runtime_guard/ocr_helper.py" || {
    echo 'TRUVERION: OCR helper permission check failed; see details above.' >&2
    exit 1
}

# The OCR helper runs from /tmp and inherits the launcher's native library path.
sdk_roots=()
sdk_library_dirs=()
if [[ -d "$ROOT/dependency" ]]; then
    sdk_roots+=("$ROOT/dependency")
    sdk_library_dirs+=("$ROOT/dependency")
fi
if [[ -d "$ROOT/engine" ]]; then
    sdk_roots+=("$ROOT/engine")
fi

if (( ${#sdk_roots[@]} )); then
    while IFS= read -r -d '' library_dir; do
        [[ "$library_dir" == "$ROOT/dependency" ]] || sdk_library_dirs+=("$library_dir")
    done < <(
        find "${sdk_roots[@]}" \
            \( -name 'libttv*.so*' -o -name 'libcrypto.so.1.1' -o -name 'libssl.so.1.1' \) -print0 |
            while IFS= read -r -d '' library; do
                [[ ! -f "$library" ]] || printf '%s\0' "${library%/*}"
            done | sort -zu
    )
fi
if (( ${#sdk_library_dirs[@]} )); then
    SDK_LIBRARY_PATH="$(IFS=:; printf '%s' "${sdk_library_dirs[*]}")"
    export LD_LIBRARY_PATH="$SDK_LIBRARY_PATH${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
case "${1:-}" in
    -s|--streamlit) exec "$PYTHON" -m streamlit run ui/app.py --server.headless true --server.address 0.0.0.0 --server.port "${STREAMLIT_PORT:-8501}" --browser.gatherUsageStats false ;;
    -f|--fastapi) exec "$PYTHON" -m uvicorn app:app --app-dir api --host 0.0.0.0 --port "${PORT:-8000}" ;;
    *) echo 'Usage: ./run_all.sh -s  (Streamlit) | ./run_all.sh -f  (FastAPI)'; exit 1 ;;
esac
