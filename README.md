# TRUVERION — ID Document Liveness Detection Demo

A TRUVERION-branded Streamlit developer playground matching the Face Recognition, Face Liveness, and ID Document Recognition demo family, plus a Postman-friendly FastAPI service backed by the **original ID_Live native SDK**. This is an ID **document** liveness demo, not a face liveness or ID text-extraction demo.

## Important: SDK files missing from the uploaded ZIP

The supplied `ID_Live.zip` includes only Gradio/Flask application code and scripts. It does **not** include the `engine/` SDK code, `engine/model/`, `dependency/` native libraries, `examples/` sample JPGs, or `license.txt`. **Without them, real detection cannot run.** They are not fabricated or replaced by a dummy model.

Copy your original vendor files into this structure:

```text
Truverion-ID-Document-Liveness-Detection-Demo/
├── core/sdk.py
├── engine/               # ADD: original engine/header.py and engine/model/
├── dependency/           # ADD: original native libraries, if required
├── examples/             # ADD: 1.jpg, 2.jpg, 3.jpg, etc. (optional)
├── license.txt           # ADD: offline license (or set LICENSE_KEY)
├── streamlit/app.py
├── fastapi/app.py
├── requirements.txt
├── install.sh
└── run_all.sh
```

## Ubuntu 22.04+ setup

Vendor-recommended machine: 8 CPU cores, 8 GB RAM, 8 GB storage.

Extract the Truverion SDK's native libraries into `dependency/` before running
`install.sh`. The installer runs `sudo apt-get update -y`, installs Python,
OpenCV and the other system dependencies, then copies the contents matched by
`./dependency/*` into `/usr/lib` and refreshes the library cache. It also installs
the Python requirements. Add `engine/` and configure `LICENSE_KEY` or
`license.txt` before launching.

```bash
chmod +x install.sh run_all.sh
./install.sh
./run_all.sh -s      # Streamlit: prints the selected URL
./run_all.sh -f      # FastAPI:   http://localhost:9000/docs
```

Streamlit uses port 8501 when available and otherwise selects the next free port through 8600. Open the URL printed by the launcher. To use a specific port, run `STREAMLIT_PORT=8510 ./run_all.sh -s`. Usage statistics are disabled.

Run each mode in a separate terminal. Streamlit and FastAPI invoke the *same* `core/sdk.py` adapter, each in its own process.

### API testing (Postman)

`POST http://localhost:9000/api/v1/check` with **Body → form-data**, key `image`, type **File**. This endpoint accepts PNG/JPEG/WebP/BMP/TIFF images, max 15 MB.

For compatibility with the original Flask URLs, `POST /process_image` accepts the same form-data and `POST /process_image_base64` accepts JSON `{ "base64": "..." }` (data URI supported). All three return the **new normalized result schema** below; legacy `resultCode` wrappers are intentionally not reproduced.

`GET http://localhost:9000/health` reports SDK readiness. Use `GET /docs` for interactive testing.

Successful result example (illustrative schema, **not a real detection**):

```json
{
  "status":"ok", "result":"genuine", "threshold":0.5,
  "scores":{"screen_replay":0.92,"portrait_replacement":0.88,"printed_copy":0.95},
  "raw_sdk_result":{"status":"Ok","screenReply":0.92,"portraitReplace":0.88,"printedCopy":0.95}
}
```

As in the vendor's Gradio demo, the output is `spoof` if **any** score is below the threshold (default `0.5`). These are vendor **integrity** scores, not probabilities of fraud. Change threshold with the `ID_LIVENESS_THRESHOLD` environment variable. Image EXIF orientation is corrected before processing.

## Notes

- SDK initialization is deferred and errors are reported clearly rather than inventing detection results.
- Native SDK libraries and model files must be installed for the same Linux system/architecture as the original package.
- No document images are written to disk by the new apps.
- The original uploaded ZIP had no sample images, so the sample-photo grid appears only when you add your JPGs in `examples/`.
- This release has been syntax/API-structure checked, but **native inference cannot be tested** without the omitted engine, model, native dependencies, and license.

## Interface update

- Matches the existing TRUVERION family: blue-white styling, engine cards, matching Upload Image and Open Camera controls, preview, score bars, and technical response.
- The real native uploader remains in place; the UI hides transient filenames and file chips.
- Sample Photos appears when you add sample images to `examples/`; tiles are directly clickable. No invented samples are bundled.
- The API routes and SDK score thresholds/decision logic are unchanged.
- This version has been Python syntax-checked, but neither Ubuntu UI nor vendor inference could be executed in this environment without the native engine, models, and license.


## Native SDK crash / Linux Killed protection

The Streamlit and FastAPI processes **do not load the native SDK**. Each liveness request launches
a separate worker. If `processImage` segfaults or the Linux OOM killer terminates the worker,
the parent app should survive and report a worker failure. A system-wide OOM can still terminate
other processes. This costs worker startup time on each analysis.

To lower native memory usage, the worker limits the longest image dimension to 2048 pixels
by default **before** invoking the SDK. The uploaded image remains original in the UI.
You may change this with `ID_LIVENESS_MAX_SIDE=1600 ./run_all.sh -s` or disable resizing with
`ID_LIVENESS_MAX_SIDE=0`. Downsizing can affect SDK accuracy on small text or artifacts.

If the terminal prints `Killed`, check kernel OOM records and VM memory:

```bash
free -h
sudo dmesg -T | grep -Ei 'out of memory|killed process|oom' | tail -30
```

If no OOM record exists, the worker's exit reason and native SDK logs may help.
The status card says **SDK configured** rather than active because activation happens
in the worker, not during Streamlit startup.

## Performance update (persistent native worker)

The Streamlit interface keeps the SDK in a **persistent isolated subprocess** instead of initializing a new Python process and loading the native model for every document. Worker startup begins in the background when an image is selected, so opening the camera does not initiate model loading. The first check may still wait for native model initialization, depending on the Ubuntu VM's CPU/RAM. Later checks reuse the initialized worker. A native worker crash is isolated from Streamlit and can be restarted on the next request.

The results panel shows **Native SDK processing** separately from model initialization time. This helps distinguish one-time startup delays from actual inference time. No real native SDK performance benchmark was possible without the vendor engine/model files.

For very small VMs, close other large applications, allocate adequate RAM/CPU, and test `free -h` and `sudo dmesg -T | grep -Ei 'oom|killed process'`. Advanced: `ID_LIVENESS_TIMEOUT=120 ./run_all.sh -s` to change the timeout. The default inference image maximum side remains 2048 pixels; increasing or lowering `ID_LIVENESS_MAX_SIDE` may affect detection fidelity.
