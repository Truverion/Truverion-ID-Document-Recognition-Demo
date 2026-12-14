<img src="assets/truverion-logo.svg" alt="Truverion" width="240">

# ID Document Recognition for Linux

Read supported identity documents and review extracted fields from the front and optional back.

## Download the demo

**[Truverion-ID-Document-Recognition-Demo.zip](https://drive.google.com/file/d/1zXim4300pG8r8TuJmMwOTWv8Az7Sm9o7/view?usp=sharing)**

Extract the ZIP and follow the setup steps below for Linux.

[Platform guide](https://docs.truverion.tech/id-documents/id-document-recognition-sdk/desktop-and-server/linux/sample-application) · [Requirements](#requirements) · [Setup](#setup) · [Walkthrough](#walkthrough) · [Support](#contact--support)

## Features

- Streamlit interface for trying the workflow with sample inputs.
- FastAPI service with interactive documentation and a health endpoint.
- Native SDK setup and hardware ID lookup for offline licensing.

## Requirements

- Ubuntu 22.04, sudo access for installation, and network access for system and Python packages.
- Matching native SDK files and a license valid for the target machine.

## Setup

### Add the native SDK

Extract the demo ZIP. From the extracted project folder, add the matching `engine/` and `dependency/` directories. Keep `engine/header.py`, `engine/libidsdk.so`, and `engine/data/` in their SDK locations. Place the matching native libraries under `dependency/`, including `libimutils.so_for_ubuntu22`.

### Install and activate

```bash
chmod +x install.sh run_all.sh
./install.sh
./run_all.sh --hwid
```

Run the installer as your regular user with sudo available. It creates a project-local `.venv`. Create that environment on the destination device if you move the demo to a new machine.

Use the hardware ID to request an offline license, then save the issued `license.txt` beside `run_all.sh`. Truverion provides offline licenses for Linux demos. `--hwid` is the supported spelling for this demo. Run `./run_all.sh --check-sdk` to verify loading and activation.

## Sample application

| Mode | Command | Open locally |
| --- | --- | --- |
| Streamlit | `./run_all.sh -s` | [localhost:8501](http://127.0.0.1:8501) |
| FastAPI | `./run_all.sh -f` | [localhost:8000/docs](http://127.0.0.1:8000/docs) |

Use separate terminals to run both services. The entry points are `streamlit/app.py` and `fastapi/app.py`.

Upload or capture the front of an ID and add the back when available. FastAPI provides `POST /api/read_idcard` and `POST /api/read_idcard_base64`, plus routes for barcode and credit-card reading.

### Walkthrough

![Fastapi read idcard postman](assets/fastapi-read-idcard-postman.webp)

![Streamlit document input](assets/streamlit-document-input.webp)

![Streamlit recognition results](assets/streamlit-recognition-results.webp)

## Troubleshooting

- **Python cannot start after moving the demo.** Move the copied `.venv` aside and run `./install.sh` in the extracted project on the destination machine.
- **SDK activation fails.** Confirm the license matches the target device and that `license.txt` is beside `run_all.sh`.
- **Native SDK fails to load.** If the native ID engine fails to load, check that the SDK libraries and `engine/data/` came from the same package. Run `./run_all.sh --check-sdk` for the failing stage.

## Contact & Support

### 📘 Truverion Product Documentation

<p>
  <a href="https://docs.truverion.tech/id-documents/id-document-recognition-sdk/desktop-and-server/linux/sample-application"><img src="assets/readme/product-documentation.svg" width="64" height="64" alt="Open the Truverion GitBook guide"></a>
</p>

### 🌐 Visit [Truverion](https://truverion.tech)

<p>
  <a href="https://truverion.tech"><img src="assets/contact/website-circle.svg" width="32" height="32" alt="Truverion Website"></a>
  &ensp;
  <a href="https://www.linkedin.com/company/truverion"><img src="assets/contact/linkedin-circle.svg" width="32" height="32" alt="Truverion LinkedIn"></a>
  &ensp;
  <a href="https://www.facebook.com/share/1FbpXN8z6x/"><img src="assets/contact/facebook-circle.svg" width="32" height="32" alt="Truverion Facebook"></a>
  &ensp;
  <a href="https://x.com/Truverion"><img src="assets/contact/x-circle.svg" width="32" height="32" alt="Truverion X"></a>
</p>

### ✉️ Contact us

Contact Truverion for SDK access, offline licensing, or Linux deployment support.

<p>
  <a href="mailto:contact@truverion.tech"><img src="https://img.shields.io/static/v1?label=Email&amp;message=contact%40truverion.tech&amp;logo=maildotru&amp;style=flat&amp;labelColor=343840&amp;color=17658F&amp;logoColor=white" height="20" alt="Email: contact@truverion.tech"></a>
  &ensp;
  <a href="https://wa.me/17062541372"><img src="https://img.shields.io/static/v1?label=WhatsApp&amp;message=%2B1%20%28706%29%20254-1372&amp;logo=whatsapp&amp;style=flat&amp;labelColor=343840&amp;color=17658F&amp;logoColor=white" height="20" alt="WhatsApp: +1 (706) 254-1372"></a>
  &ensp;
  <a href="https://t.me/truverion"><img src="https://img.shields.io/static/v1?label=Telegram&amp;message=%40truverion&amp;logo=telegram&amp;style=flat&amp;labelColor=343840&amp;color=17658F&amp;logoColor=white" height="20" alt="Telegram: @truverion"></a>
</p>

[Support request guide](https://docs.truverion.tech/resources-and-support/contact-and-support)
