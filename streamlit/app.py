"""TRUVERION — ID Document Liveness Detection, Streamlit developer playground."""
from __future__ import annotations

import base64
import hashlib
import html
import io
import sys
import time
from pathlib import Path

from PIL import Image, ImageOps
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.sdk import THRESHOLD, MAX_BYTES
from core.isolated import check_isolated_timed, sdk_configuration, prewarm_sdk

st.set_page_config(page_title="TRUVERION | ID Document Liveness", page_icon=str(ROOT / "assets" / "truverion-icon.png"), layout="wide", initial_sidebar_state="collapsed")

st.markdown(r'''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400..800&display=swap');
:root{
  --brand-green:#34B197;
  --accent:#187561;
  --accent-dark:#105B4B;
  --accent-rgb:24 117 97;
  --ink:#0B1110;
  --ink-soft:#203D36;
  --muted:#4E675F;
  --surface:#F7FBF9;
  --mint:#E9F7F2;
  --line:#D2E4DD;
}
html,body,.stApp{font-family:var(--website-font)!important;color:var(--ink)!important}
.stApp{background:#fff!important}
header[data-testid="stHeader"]{background:transparent}
header[data-testid="stHeader"] [data-testid="stToolbar"],header[data-testid="stHeader"] [data-testid="stDecoration"],header[data-testid="stHeader"] [data-testid="stStatusWidget"],.stDeployButton,#MainMenu,footer{display:none!important}
[data-testid="stMainBlockContainer"],.block-container{max-width:1250px!important;padding:26px 38px 55px!important}
[data-testid="stVerticalBlock"]{gap:.72rem}
.brand{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:21px;margin-bottom:13px}
.brand-logo{display:block;width:230px;max-width:100%;height:auto}
.brand-pill{background:var(--surface);color:var(--accent);border:1px solid var(--mint);border-radius:30px;padding:10px 14px;font-size:10px;font-weight:800;letter-spacing:.6px}
.eyebrow{font-size:10px;letter-spacing:2px;font-weight:800;color:var(--accent);margin-top:14px;margin-bottom:11px}
.hero-title{font:800 clamp(31px,3.1vw,42px)/1.15 var(--website-font);letter-spacing:-1.2px;margin:0 0 14px;color:var(--ink)}
.hero-desc{font-size:13px;color:var(--muted);line-height:1.8;max-width:730px;margin-bottom:20px}
.status-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:5px 0 24px}
.status-grid.needs-setup{margin-bottom:0}
.st-key-sdk_setup_help{padding-top:16px}
.st-key-document_input_controls{padding-top:12px}
.status-box{min-width:0;min-height:79px;box-sizing:border-box;border:1px solid var(--line);border-radius:12px;background:#fff;padding:14px 16px;box-shadow:0 4px 13px rgb(var(--accent-rgb) / 0.063)}
.status-box.active{background:#e7f6ee;border-color:#c5ecd7}.status-box.inactive{background:var(--mint);border-color:var(--line)}
.status-label{font-size:9px;letter-spacing:1.5px;font-weight:800;color:var(--muted);margin-bottom:7px}.status-value{font:800 16px var(--website-font);color:var(--ink-soft);overflow-wrap:anywhere}.status-box.active .status-value{color:#108450}.status-box.inactive .status-value{color:var(--muted)}
.step-label{font-size:10px;font-weight:800;letter-spacing:1.8px;color:var(--muted);margin:10px 0 13px}
.panel-title{display:flex;align-items:center;gap:10px;font:800 16px var(--website-font);color:var(--ink-soft);margin-bottom:4px}.panel-icon{display:inline-grid;place-items:center;height:29px;width:29px;border-radius:9px;color:var(--accent);background:var(--surface);font-size:14px}.panel-description{font-size:12px;color:var(--muted);margin-bottom:14px}
[data-testid="stVerticalBlockBorderWrapper"]{border:1px solid var(--line)!important;background:#fff!important;border-radius:14px!important;box-shadow:0 7px 22px rgb(var(--accent-rgb) / .035)!important}
[data-testid="stVerticalBlockBorderWrapper"]>div{padding:19px!important}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.88rem!important}
/* Keep a real native uploader, with all Streamlit file chips out of view. */
[data-testid="stFileUploader"]>label{display:none!important}
[data-testid="stFileUploader"]{height:45px!important;overflow:hidden!important;min-height:45px!important}
[data-testid="stFileUploaderDropzone"]{height:45px!important;min-height:45px!important;padding:0!important;border:1px solid var(--line)!important;background:#fff!important;border-radius:9px!important;overflow:hidden!important}
[data-testid="stFileUploaderDropzone"]>div{height:100%!important;display:flex!important;align-items:center!important;justify-content:center!important;width:100%!important}
[data-testid="stFileUploaderDropzoneInstructions"]{display:none!important}
[data-testid="stFileUploaderDropzone"] button{display:block!important;height:43px!important;min-height:43px!important;width:100%!important;margin:0!important;border:0!important;border-radius:8px!important;background:#fff!important;color:var(--ink-soft)!important;font:700 0px 'DM Sans',sans-serif!important;box-shadow:none!important}
[data-testid="stFileUploaderDropzone"] button::after{content:'↥  Upload Image';font:700 12px 'DM Sans',sans-serif;color:var(--ink-soft);pointer-events:none!important}
[data-testid="stFileUploaderDropzone"] button *{display:none!important}
[data-testid="stFileUploaderDropzone"] button:hover{background:var(--surface)!important}
[data-testid="stFileUploaderFile"],[data-testid="stFileUploader"] ul{display:none!important}
[data-testid="stPopoverButton"] button{width:100%!important;min-height:45px!important;border:1px solid var(--accent)!important;background:var(--accent)!important;border-radius:9px!important;color:white!important;font-size:12px!important;font-weight:700!important;box-shadow:0 4px 12px rgb(var(--accent-rgb) / 0.125)!important}
[data-testid="stPopoverButton"] button:hover{background:var(--accent-dark)!important}
[data-testid="stPopover"] [data-testid="stCameraInput"]{min-width:270px}
[data-testid="stButton"] button[kind="primary"]{background:var(--accent)!important;color:white!important;border:1px solid var(--accent)!important;font-weight:800!important;border-radius:10px!important;min-height:45px!important}
[data-testid="stButton"] button[kind="primary"]:hover{background:var(--accent-dark)!important}
[class*="st-key-doc_sample_"] button{height:94px!important;min-height:94px!important;border-radius:10px!important;border:1px solid var(--line)!important;background-color:var(--surface)!important;background-position:center!important;background-repeat:no-repeat!important;background-size:cover!important;width:100%!important;box-shadow:none!important;font-size:0!important;color:transparent!important;padding:0!important}
[class*="st-key-doc_sample_"] button p{font-size:0!important;color:transparent!important}
[class*="st-key-doc_sample_"] button:hover{border:2px solid var(--brand-green)!important}
.sample-caption{font-size:10px;color:var(--muted);text-align:center;font-weight:800;letter-spacing:.5px;margin-top:3px}
.selected-frame{height:312px;display:flex;align-items:center;justify-content:center;padding:11px;background:var(--surface);border:1px solid var(--line);border-radius:11px;overflow:hidden;margin-bottom:12px}
.selected-frame img{height:100%;max-width:100%;object-fit:contain;border-radius:7px;display:block}.selected-empty{text-align:center;font-size:12px;line-height:1.8;color:var(--muted)}
.result-empty{height:312px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:var(--muted);font-size:12px;line-height:1.8;background:var(--surface);border:1px dashed var(--mint);border-radius:11px;margin-bottom:12px}
.verdict{border-radius:11px;padding:13px 16px;margin:0 0 17px 0;font:800 16px var(--website-font)}.verdict.good{color:#138051;background:#e9f8f0;border:1px solid #c7eed9}.verdict.bad{color:#c34e46;background:#fff0ee;border:1px solid #f4d3ce}
.score-row{margin:11px 0 15px}.score-head{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:var(--muted)}.score-head b{font:800 12px var(--website-font);color:var(--ink-soft)}.track{height:7px;border-radius:8px;background:var(--mint);overflow:hidden;margin-top:8px}.fill{height:100%;background:var(--accent);border-radius:8px}.threshold-line{margin:14px 0 10px 0;font-size:11px;color:var(--muted);line-height:1.55}
.meta-line{display:flex;justify-content:space-between;gap:12px;font-size:11px;color:var(--muted);margin-top:0;padding-top:2px;padding-bottom:4px;min-height:22px}.meta-line strong{color:var(--ink-soft)}
.note{font-size:11px;line-height:1.6;color:var(--muted)}/* Equalize bordered preview/results panels and reserve a clean bottom inset. */
[data-testid="stVerticalBlockBorderWrapper"]:has(.preview-panel-marker),
[data-testid="stVerticalBlockBorderWrapper"]:has(.results-panel-marker){min-height:440px!important;box-sizing:border-box!important}
[data-testid="stVerticalBlockBorderWrapper"]:has(.preview-panel-marker)>div,
[data-testid="stVerticalBlockBorderWrapper"]:has(.results-panel-marker)>div{padding-bottom:22px!important}
.footer-note{color:var(--muted);text-align:center;font-size:10px;letter-spacing:.7px;padding-top:28px}
@media(max-width:700px){[data-testid="stMainBlockContainer"],.block-container{padding:18px 15px 40px!important}.status-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.brand-pill{font-size:8px;padding:8px}.hero-title{font-size:30px}}
/* Button styles ported from uploaded 1.py, scoped to this project's controls. */
.st-key-doc_option_upload,.st-key-doc_option_camera{
 position:relative!important;display:block!important;width:100%!important;
 height:46px!important;min-height:46px!important;max-height:46px!important;
 padding:0!important;margin:0!important;overflow:hidden!important;
 border-radius:11px!important;background:transparent!important;isolation:isolate!important;
}
.st-key-doc_option_upload > div,.st-key-doc_option_camera > div{height:46px!important;min-height:46px!important;margin:0!important;padding:0!important;overflow:hidden!important}
.st-key-doc_option_upload [data-testid="stFileUploader"],
.st-key-doc_option_upload [data-testid="stFileUploader"] section,
.st-key-doc_option_upload [data-testid="stFileUploaderDropzone"]{
 position:relative!important;display:block!important;width:100%!important;
 height:46px!important;min-height:46px!important;max-height:46px!important;
 margin:0!important;padding:0!important;overflow:hidden!important;
 border:0!important;background:transparent!important;box-shadow:none!important;
}
/* Keep Streamlit's native browse button as the functional click target. */
.st-key-doc_option_upload [data-testid="stFileUploaderDropzone"] button{
 position:absolute!important;inset:0!important;z-index:2!important;
 display:block!important;width:100%!important;height:46px!important;min-height:46px!important;
 margin:0!important;padding:0!important;opacity:0!important;cursor:pointer!important;
 border:0!important;background:transparent!important;box-shadow:none!important;
}
.st-key-doc_option_upload::before{
 content:"";position:absolute;inset:0;z-index:20;display:block;pointer-events:none;
 border-radius:11px;border:1px solid var(--line);box-sizing:border-box;background-color:#fff;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%231D6656' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 16V4'/%3E%3Cpath d='m7 9 5-5 5 5'/%3E%3Cpath d='M20 16.5v2A1.5 1.5 0 0 1 18.5 20h-13A1.5 1.5 0 0 1 4 18.5v-2'/%3E%3C/svg%3E");
 background-repeat:no-repeat;background-size:15px 15px;background-position:calc(50% - 54px) center;
}
.st-key-doc_option_upload::after{
 content:"Upload Image";position:absolute;left:calc(50% - 32px);top:50%;transform:translateY(-50%);
 z-index:21;pointer-events:none;color:var(--ink-soft);font-size:13px;font-weight:500;white-space:nowrap;line-height:1;
}
.st-key-doc_option_upload [data-testid="stFileUploaderFile"],
.st-key-doc_option_upload [data-testid="stFileUploaderFileName"],
.st-key-doc_option_upload [data-testid="stFileUploaderDropzoneInstructions"],
.st-key-doc_option_upload [data-testid="stFileUploader"] ul,
.st-key-doc_option_upload [data-testid="stFileUploader"] small{display:none!important}
.st-key-doc_option_camera button{
 display:flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;
 width:100%!important;height:46px!important;min-height:46px!important;max-height:46px!important;
 margin:0!important;border:0!important;border-radius:11px!important;
 background:var(--accent)!important;color:#fff!important;font-size:13px!important;font-weight:500!important;
 white-space:nowrap!important;box-shadow:0 4px 10px rgb(var(--accent-rgb) / .12)!important;
}
.st-key-doc_option_camera button:hover{background:var(--accent-dark)!important;color:#fff!important}

/* Visual tokens drawn from the Truverion website. */
:root {
  --website-mint: #e3efeb;
  --website-teal: #32b194;
  --website-lime: #e1fe3a;
  --website-font: "DM Sans", "Segoe UI", Arial, sans-serif;
  --ink: #080a09;
  --ink-soft: #222826;
  --muted: #52525c;
  --accent: #12705d;
  --accent-dark: #0b5647;
  --brand-green: var(--website-teal);
  --accent-rgb: 18 112 93;
  --surface: #f5faf8;
  --mint: #edf6f2;
  --line: #cbdcd5;
  --line-soft: #dce8e3;
}

html body .stApp,
html body [data-testid="stAppViewContainer"],
html body [data-testid="stMain"] {
  background: var(--website-mint) !important;
  font-family: var(--website-font) !important;
  color: var(--ink);
}
.stApp :is(.stMarkdown, button, label, input, textarea) {
  font-family: var(--website-font);
}


.stApp .demo-brandbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 4px 0 24px;
  border-bottom: 1px solid var(--line);
}
.stApp .demo-brand-logo { display: block; width: 230px; max-width: 100%; height: auto; }
.stApp .demo-brand-badge {
  padding: 8px 13px;
  border: 1px solid var(--line-soft);
  border-radius: 99px;
  background: var(--mint);
  color: var(--accent);
  font: 700 11px/1.4 var(--website-font);
  letter-spacing: .5px;
}

.truverion-hero {
  padding: clamp(26px, 4.5vw, 56px) 0 clamp(18px, 3vw, 30px);
}
.truverion-eyebrow {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font: 500 11px/1.4 var(--website-font);
  text-transform: uppercase;
}
.truverion-eyebrow::before {
  content: "";
  width: 11px;
  height: 11px;
  flex: 0 0 11px;
  background:
    linear-gradient(var(--website-teal), var(--website-teal)) right top / 5px 5px no-repeat,
    linear-gradient(var(--website-teal), var(--website-teal)) right bottom / 5px 5px no-repeat,
    linear-gradient(var(--website-teal), var(--website-teal)) left bottom / 5px 5px no-repeat;
}
.stApp .truverion-hero h1 {
  margin: 9px 0 12px;
  padding: 0;
  color: var(--ink);
  font: 400 clamp(34px, 5.3vw, 66px)/1.02 var(--website-font);
  letter-spacing: -.055em;
  text-wrap: balance;
}
.stApp .truverion-hero p {
  margin: 0;
  max-width: 60ch;
  color: var(--muted);
  font: 400 clamp(15px, 1.6vw, 17px)/1.45 var(--website-font);
}


.stApp .truverion-hero h1 { font-weight: 650; letter-spacing: -.045em; }
.stApp :is(.status-label, .statlabel, .step-label, .section-kicker,
           .divider-label, .details-heading, .sample-caption) {
  font: 650 12px/1.4 var(--website-font) !important;
  letter-spacing: .04em !important;
  color: var(--muted) !important;
  overflow-wrap: anywhere;
}
.stApp :is(.panel-title, .document-card-title) {
  font: 650 18px/1.25 var(--website-font);
}
.stApp :is(.panel-description, .details-copy) { font-size: 13px; line-height: 1.45; }
.stApp :is(.panel-icon, .panel-title-icon) {
  background: var(--mint);
  color: var(--accent);
}

.stApp :is(.st-key-doc_option_camera) button[kind="primary"] {
  height: 46px !important;
  min-height: 46px !important;
  border-radius: 12px !important;
  box-shadow: none !important;
}
.stApp :is(.st-key-doc_option_camera) button p,
.stApp :is(.st-key-doc_option_upload)::after {
  font: 500 14px/1.2 var(--website-font) !important;
}
.stApp :is(.st-key-doc_option_upload)::before {
  border-radius: 12px !important;
  background-position: calc(50% - 56px) center !important;
}
.stApp :is(.st-key-doc_option_upload)::after { left: calc(50% - 34px) !important; }
.stApp .stButton button[kind="primary"]:not(:is(.st-key-doc_option_camera) button):not([class*="_sample_"] button) {
  border-radius: 999px !important;
}
</style>''', unsafe_allow_html=True)


@st.cache_data(show_spinner=False, max_entries=64, ttl=3600)
def as_jpeg_uri(raw: bytes, bound: tuple[int, int] = (1250, 850), quality: int = 85) -> str:
    with Image.open(io.BytesIO(raw)) as src:
        pic = ImageOps.exif_transpose(src).convert('RGB')
        pic.thumbnail(bound)
        buf = io.BytesIO()
        pic.save(buf, 'JPEG', quality=quality)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def validate_image(raw: bytes) -> None:
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError('Invalid image size (maximum 15 MB).')
    with Image.open(io.BytesIO(raw)) as im:
        if im.width * im.height > 25_000_000:
            raise ValueError('Image dimensions are too large.')
        im.verify()


@st.cache_data(show_spinner=False, max_entries=4, ttl=3600)
def load_samples(directory: str):
    sample_dir = Path(directory)
    items = []
    if not sample_dir.is_dir():
        return items
    files = [p for p in sample_dir.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp', '.bmp')]
    files.sort(key=lambda p: (0, int(p.stem)) if p.stem.isdigit() else (1, p.name.lower()))
    for p in files[:12]:
        raw = p.read_bytes()
        items.append({
            'path': str(p),
            'stem': p.stem,
            'raw': raw,
            'thumb_uri': as_jpeg_uri(raw, (240, 180), 70),
        })
    return items


def set_image(raw: bytes, source: str) -> None:
    if len(raw) > MAX_BYTES:
        raise ValueError('Image exceeds the 15 MB limit.')
    validate_image(raw)
    st.session_state.image_bytes = raw
    st.session_state.image_source = source
    st.session_state.result = None
    st.session_state.result_hash = None
    st.session_state.analysis_seconds = None
    st.session_state.startup_seconds = None
    prewarm_sdk()  # starts the isolated model once, without waiting for activation


state = sdk_configuration()
for key, default in [
    ('image_bytes', None), ('image_source', None), ('result', None), ('result_hash', None),
    ('upload_error', None), ('analysis_seconds', None), ('last_upload_digest', None), ('startup_seconds', None),
]:
    if key not in st.session_state:
        st.session_state[key] = default

logo_svg = (ROOT / "assets" / "truverion-logo.svg").read_bytes()
logo_data = base64.b64encode(logo_svg).decode("ascii")
st.markdown(
    f'''<div class="demo-brandbar">
        <img class="demo-brand-logo" src="data:image/svg+xml;base64,{logo_data}" alt="Truverion">
        <span class="demo-brand-badge">DEVELOPER PLAYGROUND&nbsp; • &nbsp;DOCUMENT SDK</span>
    </div>
    <section class="truverion-hero" aria-labelledby="demo-title">
        <div class="truverion-eyebrow">Identity verification technology</div>
        <h1 id="demo-title">ID Document Liveness Detection</h1>
        <p>Check an ID photo for signs of screen replay, portrait replacement, or a printed copy.</p>
    </section>''',
    unsafe_allow_html=True,
)

ready = bool(state.get('ready'))
if ready:
    engine_text = 'SDK configured'
    setup_message = None
elif not any((ROOT / 'engine' / name).is_file() for name in ('header.py', 'header.so')):
    engine_text = 'SDK not detected'
    setup_message = 'Add the vendor SDK engine/ folder to the project.'
elif not (ROOT / 'engine' / 'model').is_dir():
    engine_text = 'Model files missing'
    setup_message = 'Restore the SDK model files in engine/model.'
else:
    engine_text = 'Activation required'
    setup_message = 'Set LICENSE_KEY or add your authorized license.txt to the project root.'
cards = [
    ('ENGINE STATUS', engine_text, 'active' if ready else 'inactive'),
    ('SDK', 'Native ID liveness', ''),
    ('DEFAULT THRESHOLD', f'{THRESHOLD:.2f}', ''),
    ('RUNTIME', 'Linux / CPU', ''),
]
card_html = ''.join(f'<div class="status-box {css}"><div class="status-label">{html.escape(label)}</div><div class="status-value">{html.escape(value)}</div></div>' for label, value, css in cards)
status_grid_class = 'status-grid' if ready else 'status-grid needs-setup'
st.markdown(f'<div class="{status_grid_class}">{card_html}</div>', unsafe_allow_html=True)
if setup_message:
    with st.container(key='sdk_setup_help'), st.expander('SDK setup status and troubleshooting', expanded=True):
        st.markdown(setup_message)


@st.dialog('Take a photo', width='large')
def document_camera_dialog():
    st.markdown('**Capture an ID document**')
    st.caption('Position the full document in the camera frame, then take the photo.')
    captured = st.camera_input('Camera preview', key='document_camera_dialog', label_visibility='collapsed')
    use, cancel = st.columns(2)
    with use:
        if st.button('Use this photo', type='primary', use_container_width=True,
                     disabled=captured is None, key='use_document_camera_photo'):
            try:
                set_image(captured.getvalue(), 'camera')
                st.rerun()
            except Exception as exc:
                st.error(f'Unable to read camera photo: {exc}')
    with cancel:
        if st.button('Cancel', use_container_width=True, key='cancel_document_camera'):
            st.rerun()

st.markdown('<div class="step-label">01 &nbsp; / &nbsp; SELECT DOCUMENT IMAGE</div>', unsafe_allow_html=True)
with st.container(border=True):
    st.markdown('<div class="panel-title"><span class="panel-icon">▣</span> Document input</div><div class="panel-description">Choose an ID image to analyze.</div>', unsafe_allow_html=True)
    with st.container(key='document_input_controls'):
        c_upload, c_camera = st.columns(2, gap='small')
        with c_upload:
            with st.container(key='doc_option_upload'):
                uploaded = st.file_uploader(
                    'Upload image', type=['png', 'jpg', 'jpeg', 'webp', 'bmp', 'tiff'],
                    label_visibility='collapsed', key='document_upload',
                    accept_multiple_files=False,
                )
        with c_camera:
            with st.container(key='doc_option_camera'):
                if st.button('Open Camera', icon=':material/photo_camera:',
                             type='primary', use_container_width=True, key='doc_open_camera'):
                    document_camera_dialog()

    if uploaded is not None:
        try:
            raw = uploaded.getvalue()
            digest = hashlib.sha256(raw).hexdigest()
            if digest != st.session_state.last_upload_digest:
                set_image(raw, 'upload')
                st.session_state.last_upload_digest = digest
            st.session_state.upload_error = None
        except Exception as exc:
            st.session_state.upload_error = str(exc)
    if st.session_state.upload_error:
        st.error(f'Unable to read uploaded image: {st.session_state.upload_error}')

    samples = load_samples(str(ROOT / 'examples'))
    if samples:
        style_bits = []
        for i, item in enumerate(samples):
            style_bits.append(f'[class*="st-key-doc_sample_{i}"] button{{background-image:url("{item["thumb_uri"]}")!important}}')
        st.markdown('<style>' + ''.join(style_bits) + '</style>', unsafe_allow_html=True)
        with st.expander('Sample Photos  ·  Click a photo to select', expanded=False):
            for offset in range(0, len(samples), 6):
                cols = st.columns(6, gap='small')
                for i, (col, item) in enumerate(zip(cols, samples[offset:offset+6])):
                    key = 'doc_sample_' + str(offset + i)
                    with col:
                        if st.button('Select sample ' + item['stem'], key=key, use_container_width=True):
                            try:
                                set_image(item['raw'], 'sample')
                            except Exception as exc:
                                st.error(str(exc))
                        st.markdown('<div class="sample-caption">SAMPLE ' + html.escape(item['stem']) + '</div>', unsafe_allow_html=True)

st.markdown('<div class="step-label">02 &nbsp; / &nbsp; DOCUMENT PREVIEW &amp; ANALYSIS</div>', unsafe_allow_html=True)
left, right = st.columns(2, gap='medium')
with left:
    with st.container(border=True):
        st.markdown('<div class="preview-panel-marker"></div><div class="panel-title"><span class="panel-icon">▧</span> Document preview</div><div class="panel-description">Selected image · original file is used for inference</div>', unsafe_allow_html=True)
        raw = st.session_state.image_bytes
        if raw:
            try:
                uri = as_jpeg_uri(raw)
                st.markdown('<div class="selected-frame"><img src="' + uri + '" alt="Selected document image"></div>', unsafe_allow_html=True)
                st.markdown('<div class="meta-line"><span>IMAGE READY</span><strong>' + html.escape(st.session_state.image_source or 'selected').title() + '</strong></div>', unsafe_allow_html=True)
            except Exception as exc:
                st.error(f'Could not render preview: {exc}')
        else:
            st.markdown('<div class="selected-frame"><div class="selected-empty">No image selected<br>Upload, open your camera, or choose a sample.</div></div>', unsafe_allow_html=True)
            st.markdown('<div class="meta-line"><span>&nbsp;</span><strong>&nbsp;</strong></div>', unsafe_allow_html=True)
with right:
    with st.container(border=True):
        st.markdown('<div class="results-panel-marker"></div><div class="panel-title"><span class="panel-icon">✓</span> Detection results</div><div class="panel-description">SDK presentation-integrity measurements</div>', unsafe_allow_html=True)
        result = st.session_state.result
        if result and st.session_state.result_hash == hashlib.sha256(st.session_state.image_bytes).hexdigest():
            good = result['result'] == 'genuine'
            output = '<div class="verdict ' + ('good' if good else 'bad') + '">' + ('✓  Genuine document' if good else '⚠  Potential spoof detected') + '</div>'
            for key, label in [('screen_replay', 'Screen replay integrity'), ('portrait_replacement', 'Portrait replacement integrity'), ('printed_copy', 'Printed copy integrity')]:
                val = float(result['scores'][key])
                pc = max(0, min(100, val * 100))
                output += f'<div class="score-row"><div class="score-head"><span>{label}</span><b>{val:.3f}</b></div><div class="track"><div class="fill" style="width:{pc:.1f}%"></div></div></div>'
            output += f'<div class="threshold-line">Decision threshold: {float(result["threshold"]):.2f} · All three scores must meet the threshold.</div>'
            st.markdown(output, unsafe_allow_html=True)
            if st.session_state.analysis_seconds is not None:
                st.caption(f'Native SDK processing: {st.session_state.analysis_seconds:.2f} seconds · Model initialized once in background ({st.session_state.startup_seconds:.1f} seconds)')
        else:
            st.markdown('<div class="result-empty"><span style="font-size:28px;color:var(--muted)">◇</span><br>No analysis yet.<br>Run the liveness check to view the SDK response.</div>', unsafe_allow_html=True)
            st.markdown('<div class="meta-line"><span>&nbsp;</span><strong>&nbsp;</strong></div>', unsafe_allow_html=True)

st.markdown('<div class="step-label">03 &nbsp; / &nbsp; RUN LIVENESS CHECK</div>', unsafe_allow_html=True)
col_action, col_info = st.columns([1.1, 2.1], gap='medium')
with col_action:
    clicked = st.button('Run liveness check', type='primary', use_container_width=True, disabled=not bool(st.session_state.image_bytes))
with col_info:
    st.markdown('<p class="note">The SDK analyzes three document-integrity signals. A score below the configured threshold on any signal produces a potential-spoof verdict.</p>', unsafe_allow_html=True)
if clicked:
    if not ready:
        st.error('The native SDK is not active. Install the original vendor engine, model files, dependencies and license before running detection.')
    else:
        current_raw = st.session_state.image_bytes
        current_hash = hashlib.sha256(current_raw).hexdigest() if current_raw else None
        if current_hash and st.session_state.result_hash == current_hash and st.session_state.result is not None:
            st.info('Using the existing analysis result for the current image.')
        else:
            try:
                with st.spinner('Analyzing the document…'):
                    start = time.perf_counter()
                    result, inference_seconds, startup_seconds = check_isolated_timed(current_raw)
                    st.session_state.result = result
                    st.session_state.analysis_seconds = inference_seconds
                    st.session_state.startup_seconds = startup_seconds
                    st.session_state.result_hash = current_hash
                st.rerun()
            except Exception as exc:
                st.session_state.result = None
                st.session_state.result_hash = None
                st.error('Unable to complete analysis: ' + str(exc))
if st.session_state.result:
    with st.expander('Technical response · Raw SDK JSON', expanded=False):
        st.json(st.session_state.result)
st.markdown('<div class="footer-note">TRUVERION · ID DOCUMENT LIVENESS PLAYGROUND · POWERED BY YOUR INSTALLED SDK</div>', unsafe_allow_html=True)
