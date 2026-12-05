#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if [[ "$(uname -s)" != Linux ]]; then
  echo 'This Truverion SDK targets Ubuntu Linux.' >&2
  exit 1
fi

shopt -s nullglob
native_libraries=(./dependency/*)
if (( ${#native_libraries[@]} == 0 )); then
  echo 'Add the native libraries from your Truverion SDK to dependency/ before running this installer.' >&2
  exit 2
fi

sudo apt-get update -y
sudo apt-get install -y binutils python3 python3-pip python3-opencv python3-venv libgl1 libglib2.0-0
sudo cp -rf "${native_libraries[@]}" /usr/lib
sudo ldconfig

python3 -m pip install -r requirements.txt
echo 'Installation complete. Add engine/ and your authorized license.txt or set LICENSE_KEY before running detection.'
