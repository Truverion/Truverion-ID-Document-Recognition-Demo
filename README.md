# Truverion ID Document Recognition SDK

**Linux developer demo for ID document field extraction.** Submit one or both sides of a supported document and review the OCR and machine-readable zone (MRZ) fields returned by the SDK. Streamlit and FastAPI share the same native OCR adapter.

[⬇️ Download Linux SDK engine](https://drive.google.com/file/d/1b-nq2fNM8jgTIXJpWo_VbobXvZ4VqL9J/view?usp=sharing) · [📚 Developer documentation](https://docs.truverion.tech) · [✉️ SDK and licensing support](mailto:contact@truverion.tech)

[Quick start](#quick-start) · [API reference](#api-reference)

## Demo options

| Demo | Use it to | Local address |
| :--- | :--- | :--- |
| 🖥️ **Streamlit** | Upload or capture document images, inspect the extracted fields, and open the raw JSON. | [localhost:8501](http://localhost:8501) |
| 🔌 **FastAPI + Postman** | Submit document images and inspect the SDK response as JSON. | [localhost:8000/docs](http://localhost:8000/docs) |

## Quick start

Clone the public demo repository and enter the project directory:

```bash
git clone https://github.com/Truverion/Truverion-ID-Document-Recognition-Demo.git
cd Truverion-ID-Document-Recognition-Demo
```

1. On Ubuntu 22.04, [download the SDK engine](https://drive.google.com/file/d/1b-nq2fNM8jgTIXJpWo_VbobXvZ4VqL9J/view?usp=sharing) and extract `engine/` and `dependency/` into the project root.
2. Run the [installer](#install-on-ubuntu-2204) and configure `LICENSE_KEY` or your authorized local `license.txt`.
3. From the project root, run the demo you want to use:

   ```bash
   ./run_all.sh -s  # Streamlit
   ./run_all.sh -f  # FastAPI
   ```

## Install on Ubuntu 22.04

[Download the ID Document Recognition SDK engine archive](https://drive.google.com/file/d/1b-nq2fNM8jgTIXJpWo_VbobXvZ4VqL9J/view?usp=sharing) and extract its `engine/` and `dependency/` folders into the demo root, then run `./install.sh`. It checks the required files before requesting sudo and runs these system setup commands:

```bash
sudo apt-get update -y
sudo apt-get install -y python3 python3-pip python3-venv libcurl4-openssl-dev libssl-dev libopencv-dev libpcsclite-dev
sudo cp -f dependency/libimutils.so_for_ubuntu22 /usr/lib/libimutils.so
```

The installer creates `.venv` and installs the Python requirements for both apps. The launcher uses that environment automatically and loads native OCR libraries from `dependency/` and `engine/`, including vendor subdirectories.

Set your license using the existing `LICENSE_KEY` environment variable or a local `license.txt` file. Never publish license values.

## Demo walkthrough

### Streamlit · Select document images

Upload or capture the front of the document. Add the back when available, or load a sample pair from the gallery.

![Streamlit document input with front and optional back previews](assets/streamlit-document-input.webp)

### Streamlit · Review extracted fields

The results show the recognized document type and country along with available OCR and MRZ fields. Expand **Raw JSON and extracted images** to inspect the SDK output.

![Streamlit recognition results with OCR and MRZ fields](assets/streamlit-recognition-results.webp)

### FastAPI · Send a request in Postman

Send `POST http://localhost:8000/api/read_idcard`. In **Body → form-data**, add the front image as an `image` field of type **File**. Add the optional back image as `image2`. The example shows an HTTP 200 response containing structured MRZ fields.

![Postman multipart ID document request and recognition response](assets/fastapi-read-idcard-postman.webp)

## API reference

| Method and route | Input or purpose |
| :--- | :--- |
| `POST /api/read_idcard` | Multipart `image` file and optional `image2` file. |
| `POST /api/read_idcard_base64` | JSON with Base64 `image` and optional `image2`. |
| `POST /api/read_credit` or `POST /api/read_barcode` | Multipart `image` file. |
| `POST /api/read_credit_base64` or `POST /api/read_barcode_base64` | JSON with Base64 `image`. |
| `GET /health` | Read SDK configuration status without initializing the SDK. |

```bash
curl --request POST http://localhost:8000/api/read_idcard \
  --form 'image=@front.jpg' \
  --form 'image2=@back.jpg'
```

## Project files

- `ui/app.py` — side-by-side front and optional back cards, camera, sample pairs, compact results
- `api/app.py` — OCR API and Swagger documentation
- `shared/sdk.py` — shared activation, SDK calls, image cleanup
- `examples/` — add `1_f.jpg`, `1_b.jpg`, …, `5_f.jpg`, `5_b.jpg`
- `engine/` — **add your original** `engine/header.py`, `engine/bin/` and any other SDK engine files
- `dependency/` — **add your original** native `.so` dependencies
- `license.txt` (optional) — proprietary SDK license (or set `LICENSE_KEY`)

## Notes

- Exact original SDK functions retained: `set_activation`, `init_sdk`, `ocr_id_card`, `ocr_credit_card`, `ocr_barcode`.
- Images are processed with temporary local files and removed immediately after recognition. Results contain data returned by the SDK.
- SDK access is locked to avoid unsafe concurrent calls into the native shared library.
- Recognition **cannot be tested end-to-end** without the original SDK engine/models, native dependencies, license and example images, none of which were in `ID_SDK.zip`.
- Do not expose the API publicly without authentication, TLS, rate limiting and a privacy/data retention review. Identity documents contain sensitive information.


### Streamlit first-run prompt
The launcher starts Streamlit with `--server.headless true` so the first-run email signup prompt is skipped. Open http://localhost:8501 in your browser.

The ZIP intentionally omits empty `engine/`, `dependency/`, and `examples/` directories. Add your SDK assets and sample images to those paths when available.

## Password-free runtime policy

The Streamlit and FastAPI launchers never install system packages or request
administrator privileges. Native SDK libraries can be supplied in the existing
project-local `dependency/` folder, loaded via `LD_LIBRARY_PATH`. The runtime
prepends `runtime_guard/` to `PATH` so a child process that calls `sudo` by name
blocks all administrative operations. One narrowly scoped exception handles an SDK request to mark its own existing `/tmp/ttvocrsrv` ELF executable (owned by the current user) executable without granting sudo privileges.
This guard does not change system settings and does not affect commands
outside this app. It cannot override absolute `/usr/bin/sudo` calls, polkit,
or administrative requirements buried in binary SDK components. If the SDK
requires privileged operations, they must be removed or configured as a
separate one-time administrator setup; no application should attempt them
during a recognition request.

Check local configuration **before launch** and contact the SDK vendor if
recognition still requires root access. A truly zero-install deployment
across all Ubuntu systems is not guaranteed without the SDK native dependencies
and all required runtime libraries.

## SDK startup status (V7)

Startup attempts activation (online LICENSE_KEY, then offline license.txt) and initialization. Engine active only appears after both succeed. Missing engine or invalid license shows an error and Retry. Normal runtime does not need sudo, but proprietary dependencies must already work.

## V10 UI changes

- Front side and **Back side (optional)** use normal-flow headings; no overlap with previews.
- Each card has its own always-visible **× Clear** button; clearing either card does not affect the other.
- Clearing a side also resets its uploader, camera, and stale results; the old upload cannot reappear on rerun.
- Sample selection resets both upload controls and loads the matching sample pair.
- Recognition supports one image on either side or both images, as before.
- No SDK, license, native dependencies, or example images are bundled.


## V10 interface updates

- Upload Image and Open Camera controls use the same button implementation/styling approach as the supplied Face Recognition `1.py`, including a persistent opaque uploader face.
- Hover fullscreen image toolbar is hidden.
- Front and Back (optional) have independent, compact text-only Clear controls.
- Recognition result fields appear immediately beneath the header without an extra blank panel.
- SDK activation/runtime behavior remains unchanged from the previous release.

## V11 interface update

- **Open Camera** opens a separate Streamlit dialog for the selected document side.
- **Use this photo** updates that side and closes the dialog; **Cancel** closes without changing the document.
- Camera widgets are never embedded in the main image cards.
- The empty recognition-results message uses a shorter panel with bottom padding.
- The `Front side` and `Back side (optional)` cards, independent Clear buttons, and optional reverse-side behavior remain unchanged.
- The dialog requires Streamlit 1.35 or newer (`st.dialog`).

## V12 interface refinement
Empty Front/Back previews now show a centered, unobtrusive image icon and clear no-image instructions. The empty preview uses the same height as a loaded preview, so controls and card alignment stay stable. The Back image remains optional.

## V13 UI adjustment

Recognition field values are now 16px semibold for improved readability. Field keys retain their small 10px typography; no SDK or API behavior was changed.

## OCR helper permission reliability

The SDK has been observed to create `/tmp/ttvocrsrv` without an execute bit and then attempt to call `sudo chmod +x /tmp/ttvocrsrv`. A general sudo blocker made OCR fail with `Permission denied`. The launcher now checks for an existing OCR helper on startup, and the `runtime_guard/sudo` shim safely handles **only** an exact `chmod +x` (or `chmod u+x`) request for `/tmp/ttvocrsrv`, without escalating privileges.

The repair verifies the file is a regular non-symlink ELF, owned by the current user, with a reasonable size, and uses an open file descriptor to set the owner execute bit only. It does not modify `/tmp` mount options, install sudo access, grant root rights, or execute untrusted files. All other sudo requests remain blocked.

If an SDK release changes its helper filename, extraction method, or requested command, the runtime will refuse unexpected actions and the vendor may need to provide a corrected SDK. In container deployments, the container must provide a writable/executable temp area.

**First run:** `chmod +x *.sh && ./install.sh && ./run_all.sh -s`. FastAPI: `./run_all.sh -f`.

**Security:** This is a mitigation for the observed permissions mismatch, not a guarantee that proprietary SDK initialization will succeed on every computer. Never distribute license keys or proprietary libraries without authorization.

### OCR helper cannot find OpenSSL 1.1

If `ttvocrsrv` reports that `libcrypto.so.1.1` is missing, use the matching
native runtime supplied for your SDK build and CPU architecture. Keep it under
`dependency/`. The launcher adds directories containing `libcrypto.so.1.1`
or `libssl.so.1.1` to its library search path, including vendor subfolders.
If your vendor package lacks these libraries, request its compatible runtime
or an SDK build for your Ubuntu release.

### OCR helper cannot find libttvcore.so

Keep the matching SDK copy of `libttvcore.so` under `dependency/` or `engine/`.
Both launcher modes add directories containing the Truverion OCR libraries
to `LD_LIBRARY_PATH` before starting the app, so the helper launched from
`/tmp` can resolve them. If your SDK ships symlinks, preserve them when
extracting the SDK. If the library is missing entirely, obtain the matching
native runtime from your SDK package.

[Truverion website](https://truverion.tech)
