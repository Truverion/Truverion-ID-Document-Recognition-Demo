#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

. /etc/os-release
if [[ "${ID:-}" != ubuntu || "${VERSION_ID:-}" != 22.04 ]]; then
  echo "This native SDK installer targets Ubuntu 22.04. Detected: ${PRETTY_NAME:-unknown}." >&2
  exit 1
fi

imutils=dependency/libimutils.so_for_ubuntu22
missing=()
[[ -f engine/header.py ]] || missing+=(engine/header.py)
[[ -d engine/bin ]] || missing+=(engine/bin/)
[[ -r "$imutils" && -f "$imutils" ]] || missing+=("$imutils")
if (( ${#missing[@]} )); then
  printf 'Missing SDK path: %s\n' "${missing[@]}" >&2
  echo "Extract the Truverion SDK engine/ and dependency/ folders into $ROOT." >&2
  exit 2
fi

sudo apt-get update -y
sudo apt-get install -y python3 python3-pip python3-venv libcurl4-openssl-dev libssl-dev libopencv-dev libpcsclite-dev
sudo cp -f "$imutils" /usr/lib/libimutils.so

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

if [[ -z "${LICENSE_KEY:-}" && ! -f license.txt ]]; then
  echo "For SDK activation, export LICENSE_KEY before launching the demo or add your authorized license.txt."
fi
echo "Run ./run_all.sh -s for Streamlit or ./run_all.sh -f for FastAPI."
