<img src="assets/truverion-logo.svg" alt="Truverion" width="240">

# ID Document Recognition for Linux

Read supported identity documents and review extracted fields from the front and optional back.

[GitBook guide](https://docs.truverion.tech/id-documents/id-document-recognition-sdk/desktop-and-server/linux/sample-application) · [Requirements](#requirements) · [Setup](#setup) · [Sample application](#sample-application) · [Contact & Support](#contact--support)

## Download the demo

[Truverion-ID-Document-Recognition-Demo.zip](https://drive.google.com/file/d/1zXim4300pG8r8TuJmMwOTWv8Az7Sm9o7/view?usp=sharing)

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

Use the hardware ID to request an offline license, then save the issued `license.txt` beside `run_all.sh`. For online activation, set `LICENSE_KEY` in the launch terminal. `--hwid` is the supported spelling for this demo. Run `./run_all.sh --check-sdk` to verify loading and activation.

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
- **SDK activation fails.** Confirm the license matches the target device and that the launch terminal has the intended license configuration.
- **Native SDK fails to load.** If the native ID engine fails to load, check that the SDK libraries and `engine/data/` came from the same package. Run `./run_all.sh --check-sdk` for the failing stage.

## Contact & Support

[🌐 Website](https://truverion.tech) · [LinkedIn](https://www.linkedin.com/company/truverion) · [Facebook](https://www.facebook.com/share/1FbpXN8z6x/) · [X](https://x.com/Truverion)

[✉️ Email](mailto:contact@truverion.tech) · [WhatsApp](https://wa.me/17062541372) · [Telegram](https://t.me/truverion) · [Support guide](https://docs.truverion.tech/resources-and-support/contact-and-support)
