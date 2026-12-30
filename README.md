<img src="assets/truverion-logo.svg" alt="Truverion" width="240">

# ID Document Recognition SDK for Linux

Truverion ID Document Recognition SDK for Linux provides identity document OCR, ID card scanning, passport recognition and automated data extraction for digital identity verification and eKYC applications.

Extract structured information from supported identity documents using offline processing, on-premises deployment and Python integration.

[ID Document Recognition SDK](https://truverion.tech/id-document-recognition-sdk/) · [Online Demo](https://truverion.tech/id-document-verification-lab/) · [Developer Documentation](https://docs.truverion.tech/id-documents/id-document-recognition-sdk)

## Download the demo

Demo downloads are available by request.

1. **[Request access](mailto:contact@truverion.tech?subject=Demo%20access%20request%20%E2%80%94%20Truverion-ID-Document-Recognition-Demo.zip).** Include the email address associated with the Google account you’ll use to download the demo.
2. **[Download Truverion-ID-Document-Recognition-Demo.zip](https://drive.google.com/file/d/1zXim4300pG8r8TuJmMwOTWv8Az7Sm9o7/view?usp=sharing).** Once access is granted, sign in with that account, extract the ZIP, and follow the [setup instructions](#setup).

[Platform guide](https://docs.truverion.tech/id-documents/id-document-recognition-sdk/desktop-and-server/linux/sample-application) · [Requirements](#requirements) · [Setup](#setup) · [Walkthrough](#walkthrough) · [Support](#contact--support)

## Features

- ID document recognition and OCR
- National ID card recognition
- Passport and driver's license OCR
- Machine-readable zone (MRZ) extraction
- Barcode reading
- Front and back document processing
- Structured identity data extraction
- Offline document recognition
- On-premises deployment
- Python integration
- Streamlit demonstration interface
- FastAPI REST endpoints with file and Base64 inputs
- Hardware-based offline license activation

## How ID Document Liveness Detection Works

Document liveness detection assesses whether an identity
document is physically present during capture. It helps
identify potential presentation attacks during remote
identity verification and digital onboarding.

### Document Presentation Attack Detection

The SDK evaluates document images for indicators of:

- Screen replay attacks
- Printed document copies
- Digital document reproductions

### Document Recognition vs. Document Liveness Detection

| Capability | Document Recognition | Document Liveness Detection |
|---|---|---|
| Primary purpose | Extract identity data | Assess document presentation |
| Technology | OCR and computer vision | AI-based anti-spoofing |
| Output | Structured document data | Liveness assessment |
| Screen replay detection | Outside its primary scope | Supported |
| Printed copy detection | Outside its primary scope | Supported |
| Offline deployment | Supported | Supported |

### Recommended Identity Verification Workflow

1. Capture an identity document.
2. Assess document liveness.
3. Extract document information using OCR.
4. Capture a selfie and assess facial liveness.
5. Compare the selfie with the document portrait.
6. Apply the application's verification policy.

A successful document liveness check alone does not
establish document authenticity.

### Related SDKs

- [ID Document Recognition SDK](https://truverion.tech/id-document-recognition-sdk/)
- [Face Recognition SDK](https://truverion.tech/face-recognition-sdk/)
- [Face Liveness Detection SDK](https://truverion.tech/face-liveness-detection-sdk/)

### Technical Resources

- [Document Liveness Detection SDK](https://truverion.tech/id-document-liveness-detection-sdk/)
- [Developer Documentation](https://docs.truverion.tech/id-documents/id-document-liveness-detection-sdk)
- [Can a Genuine ID Fail a Document Liveness Check?](https://truverion.tech/blogs/genuine-id-fail-document-liveness-check/)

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

## ID Document Liveness Detection

Optical character recognition (OCR) extracts information from
identity documents. Document liveness detection provides an
additional layer of protection by assessing how a document
is presented during capture.

Truverion's ID Document Liveness Detection SDK helps identify
potential presentation attacks involving printed copies and
documents displayed on electronic screens.

Both SDKs can be integrated into offline and on-premises
identity verification workflows.

### Related Resources

- [ID Document Liveness Detection SDK](https://truverion.tech/id-document-liveness-detection-sdk/)
- [Linux Demo and Integration Guide](https://github.com/Truverion/Truverion-ID-Document-Liveness-Detection-Demo)
- [Developer Documentation](https://docs.truverion.tech/id-documents/id-document-liveness-detection-sdk)
- [Can a Genuine ID Fail a Document Liveness Check?](https://truverion.tech/blogs/genuine-id-fail-document-liveness-check/)

## Licensing and Evaluation

The Truverion ID Document Recognition SDK is available for evaluation and commercial deployment.

- 30-day free evaluation license
- Perpetual commercial license
- One-time payment
- Unlimited document recognition within licensed deployments
- No per-document processing fees

[View Pricing and Licensing](https://truverion.tech/pricing/) · [Request a Free Trial](https://truverion.tech/contact-us/)

## Contact & Support

Contact us for SDK access, offline licensing, or Linux integration help.

<p>
  <img src="https://api.iconify.design/material-symbols/mail-rounded.svg?color=%23526473" width="16" height="16" alt="Email"> : <a href="mailto:contact@truverion.tech">contact@truverion.tech</a><br>
  <img src="https://api.iconify.design/logos/whatsapp-icon.svg" width="16" height="16" alt="WhatsApp"> : <a href="https://wa.me/17062541372">+1 (706) 254-1372</a><br>
  <img src="https://api.iconify.design/logos/telegram.svg" width="16" height="16" alt="Telegram"> : <a href="https://t.me/truverion">@truverion</a>
</p>

[Demo documentation](https://docs.truverion.tech/id-documents/id-document-recognition-sdk/desktop-and-server/linux/sample-application) · [Support request guide](https://docs.truverion.tech/resources-and-support/contact-and-support)

<p>
  <a href="https://truverion.tech"><img src="https://raw.githubusercontent.com/Truverion/.github/75998e612f209fe737915818ab7ba93ee8af9c24/profile/assets/contact/truverion-mark.svg" width="24" height="24" alt="Truverion website"></a>
  &emsp;
  <a href="https://www.linkedin.com/company/truverion"><img src="https://api.iconify.design/devicon/linkedin.svg" width="24" height="24" alt="Truverion on LinkedIn"></a>
  &emsp;
  <a href="https://www.facebook.com/truverion"><img src="https://api.iconify.design/logos/facebook.svg" width="24" height="24" alt="Truverion on Facebook"></a>
  &emsp;
  <a href="https://x.com/Truverion"><img src="https://api.iconify.design/fa6-brands/square-x-twitter.svg" width="24" height="24" alt="Truverion on X"></a>
</p>
