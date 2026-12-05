"""TRUVERION ID document recognition: balanced dual-card UI and optional back image."""
import base64
import html
import io
import json
import sys
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
PREVIEW_BACKGROUND = '#F7FBF9'
sys.path.insert(0, str(ROOT))
from shared.sdk import recognize_document, status, activate, SDKError

st.set_page_config(page_title='TRUVERION · ID Document Recognition', page_icon=str(ROOT / 'assets' / 'truverion-icon.png'), layout='wide', initial_sidebar_state='collapsed')
st.markdown('''<style>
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
#MainMenu,footer,header,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"], [data-testid="stMainMenu"]{display:none!important}
html,body,.stApp,[data-testid="stAppViewContainer"]{background:#fff!important;color:var(--ink)}
.block-container{max-width:1150px!important;padding:18px 24px 34px!important}
[data-testid="stVerticalBlock"]{gap:.62rem!important}
[data-testid="stHorizontalBlock"]{align-items:stretch}
[data-testid="stImage"] img{border-radius:8px!important;object-fit:contain!important}
button[title="View fullscreen"],[data-testid="StyledFullScreenButton"]{display:none!important}

.brand{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center;padding:6px 0 17px;border-bottom:1px solid var(--line);margin-bottom:18px}
.brand-logo{display:block;width:230px;max-width:100%;height:auto}
.brandpill{border:1px solid var(--line);border-radius:20px;padding:9px 13px;background:var(--surface);color:var(--accent);font-size:9px;font-weight:800;letter-spacing:.04em}
.eyebrow{font-size:9px;letter-spacing:.18em;font-weight:850;color:var(--accent);margin:8px 0 12px}
.hero{font-size:32px;line-height:1.13;color:var(--ink-soft);font-weight:820;letter-spacing:-.045em;margin-bottom:10px}
.hero-copy{font-size:11px;color:var(--muted);max-width:635px;line-height:1.55;margin-bottom:16px}

.stat{min-height:60px;height:100%;box-sizing:border-box;background:white;border:1px solid var(--line);border-radius:10px;padding:10px 14px;box-shadow:0 3px 12px rgb(var(--accent-rgb) / 0.039);display:flex;flex-direction:column;justify-content:center}
.st-key-sdk_setup_help{padding-top:16px}
.stat.pending{background:var(--mint);border-color:var(--line)}
.stat.ok{background:#e8f8f0;border-color:#bdebd0}
.statlabel{font-size:8px;letter-spacing:.14em;color:var(--muted);font-weight:850;margin-bottom:5px}
.statvalue{overflow-wrap:anywhere;font-size:13px;font-weight:780;color:var(--ink-soft);line-height:1.25}.stat.ok .statvalue{color:#087b55}

.section-kicker{font-size:9px;letter-spacing:.16em;font-weight:800;color:var(--muted);margin:20px 0 9px}

[data-testid="stVerticalBlockBorderWrapper"]{background:white!important;border:1px solid var(--line)!important;border-radius:12px!important;box-shadow:none!important;padding:14px 14px 16px!important;overflow:visible!important}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.42rem!important}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"]{align-items:center!important}

.document-card-title{display:flex;align-items:center;gap:7px;font-size:13px;font-weight:730;color:var(--ink-soft);min-height:33px;line-height:1.4;white-space:nowrap;padding:3px 0 6px}
.document-icon{display:inline-grid;place-items:center;width:21px;height:21px;border-radius:6px;background:var(--mint);color:var(--accent);font-size:13px}
.st-key-clear_front button,.st-key-clear_back button{min-height:29px!important;height:29px!important;padding:0 8px!important;border-radius:7px!important;border:1px solid var(--line)!important;background:#fff!important;color:var(--muted)!important;font-size:11px!important;white-space:nowrap}
.st-key-clear_front button:hover,.st-key-clear_back button:hover{background:var(--surface)!important;border-color:var(--brand-green)!important;color:var(--accent)!important}

[data-testid="stImage"]{margin-top:6px!important}
[data-testid="stImage"] img{display:block!important;max-height:220px!important;object-fit:contain!important;width:100%!important}
.smallhint{padding:5px 0 0!important;line-height:1.45!important;font-size:11px;color:var(--muted);text-align:center}
/* Inline empty-state replaces the blank image without changing preview height. */
.empty-document-preview{margin-bottom:12px;box-sizing:border-box;height:220px;min-height:220px;width:100%;border-radius:9px;background:var(--surface);display:flex;align-items:center;justify-content:center;text-align:center;padding:18px;color:var(--muted)}
.empty-document-content{display:flex;align-items:center;justify-content:center;flex-direction:column;gap:8px;max-width:320px}
.empty-document-icon{width:46px;height:46px;border-radius:13px;background:var(--mint);border:1px solid var(--line);display:flex;align-items:center;justify-content:center;color:var(--muted)}
.empty-document-icon svg{height:24px;width:24px;stroke:currentColor;stroke-width:1.7;fill:none;stroke-linecap:round;stroke-linejoin:round}
.empty-document-title{font-size:13px;font-weight:700;line-height:1.3;color:var(--muted)}
.empty-document-description{font-size:11px;line-height:1.55;color:var(--muted)}


[data-testid="stFileUploader"]{height:38px!important;max-height:38px!important;overflow:hidden!important;position:relative!important}
[data-testid="stFileUploader"]>div{height:38px!important;overflow:hidden!important}
[data-testid="stFileUploader"] section{height:38px!important;min-height:38px!important;padding:0!important;border:0!important;background:transparent!important}
[data-testid="stFileUploader"] section button{position:absolute!important;inset:0!important;height:38px!important;width:100%!important;background:#fff!important;border:1px solid var(--line)!important;border-radius:8px!important;color:transparent!important;font-size:0!important;z-index:5!important}
[data-testid="stFileUploader"] section button::after{content:"⇧  Upload Image";position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:var(--ink-soft);font-size:12px;font-weight:500}
[data-testid="stFileUploader"] section>div:not(:first-child),[data-testid="stFileUploaderDropzoneInstructions"],[data-testid="stFileUploaderFile"],[data-testid="stFileUploader"] small{display:none!important}
.stButton button{min-height:38px!important;border-radius:8px!important;background:white!important;border:1px solid var(--line)!important;color:var(--ink-soft)!important;font-size:12px!important;font-weight:500!important}
.stButton button:hover{border-color:var(--accent)!important;color:var(--accent)!important}
.stButton button[kind="primary"]{background:var(--accent)!important;border-color:var(--accent)!important;color:white!important}
.stButton button[kind="primary"]:hover{background:var(--accent)!important}
.st-key-camera_front button,.st-key-camera_back button{background:var(--accent)!important;color:white!important;border-color:var(--accent)!important}
.st-key-camera_front button:hover,.st-key-camera_back button:hover{background:var(--accent)!important;color:white!important}

.st-key-sample_1 button,.st-key-sample_2 button,.st-key-sample_3 button,.st-key-sample_4 button,.st-key-sample_5 button{min-height:62px!important;max-height:75px!important;position:relative!important}

.results-head{font-size:20px;font-weight:780;color:var(--ink-soft);line-height:1.2}
.results-sub{font-size:11px;color:var(--muted);margin-top:3px}
.results-panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px 18px 16px;margin-top:4px}
.result-body{max-height:245px;overflow:auto;padding-right:4px;margin-bottom:16px}
.result-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:18px;row-gap:14px}
.result-field{border-bottom:1px solid var(--mint);padding:2px 0 10px;min-width:0}
.result-key{font-size:10px;color:var(--muted);margin-bottom:4px;overflow-wrap:anywhere}
.result-value{font-size:13px;color:var(--ink-soft);font-weight:600;overflow-wrap:anywhere;line-height:1.35}
.blank-results{background:var(--surface);border:1px dashed var(--line);border-radius:10px;padding:28px 20px;text-align:center;font-size:12px;color:var(--muted)}
.results-expander{margin-top:14px}

@media(max-width:800px){.block-container{padding:12px 16px 28px!important}.hero{font-size:24px}.brandpill{display:none}.stat{height:auto;min-height:54px}.result-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:700px){.document-card-title{white-space:normal}}
/* FINAL LAYOUT FIX: both control columns must occupy only one button row. */
div[class*="st-key-front_option_upload"],
div[class*="st-key-back_option_upload"],
div[class*="st-key-front_option_camera"],
div[class*="st-key-back_option_camera"]{
  position:relative!important;
  display:block!important;
  width:100%!important;min-width:0!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
  background:transparent!important;
}
div[class*="st-key-front_option_upload"] > div,
div[class*="st-key-back_option_upload"] > div,
div[class*="st-key-front_option_camera"] > div,
div[class*="st-key-back_option_camera"] > div{
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
}
/* Keep the uploader's real file input underneath a persistent visual button. */
div[class*="st-key-front_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-back_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-front_option_upload"] [data-testid="stFileUploader"] section,
div[class*="st-key-back_option_upload"] [data-testid="stFileUploader"] section,
div[class*="st-key-front_option_upload"] [data-testid="stFileUploaderDropzone"],
div[class*="st-key-back_option_upload"] [data-testid="stFileUploaderDropzone"]{
  position:relative!important;z-index:1!important;display:block!important;
  width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;overflow:hidden!important;
  border:0!important;background:transparent!important;box-shadow:none!important;
  gap:0!important;
}
/* The native button remains the click target, but its content is transparent. */
div[class*="st-key-front_option_upload"] [data-testid="stFileUploaderDropzone"] button,
div[class*="st-key-back_option_upload"] [data-testid="stFileUploaderDropzone"] button{
  position:absolute!important;inset:0!important;z-index:2!important;
  display:block!important;width:100%!important;min-width:100%!important;max-width:100%!important;
  height:46px!important;min-height:46px!important;max-height:46px!important;
  margin:0!important;padding:0!important;opacity:0!important;cursor:pointer!important;
  border:0!important;background:transparent!important;box-shadow:none!important;
}
/* Permanent white button face on the stable keyed container, above any transient file chip. */
div[class*="st-key-front_option_upload"]::before,
div[class*="st-key-back_option_upload"]::before{
  content:""!important;position:absolute!important;inset:0!important;z-index:20!important;
  display:block!important;box-sizing:border-box!important;border:1px solid var(--line)!important;
  border-radius:12px!important;background-color:#FFFFFF!important;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' viewBox='0 0 24 24' fill='none' stroke='%231D6656' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 16V4'/%3E%3Cpath d='m7 9 5-5 5 5'/%3E%3Cpath d='M20 16.5v2A1.5 1.5 0 0 1 18.5 20h-13A1.5 1.5 0 0 1 4 18.5v-2'/%3E%3C/svg%3E")!important;
  background-repeat:no-repeat!important;background-size:15px 15px!important;
  background-position:calc(50% - 54px) center!important;pointer-events:none!important;
}
div[class*="st-key-front_option_upload"]::after,
div[class*="st-key-back_option_upload"]::after{
  content:"Upload Image"!important;position:absolute!important;left:calc(50% - 32px)!important;
  top:50%!important;transform:translateY(-50%)!important;z-index:21!important;
  display:block!important;color:var(--ink-soft)!important;font-family:inherit!important;
  font-size:13px!important;font-weight:500!important;line-height:1!important;
  white-space:nowrap!important;pointer-events:none!important;
}
/* Hide helper text; file chips remain underneath the opaque button face and are clipped. */
div[class*="st-key-front_option_upload"] [data-testid="stFileUploadDropzoneInstructions"],
div[class*="st-key-back_option_upload"] [data-testid="stFileUploadDropzoneInstructions"],
div[class*="st-key-front_option_upload"] [data-testid="stFileUploaderDropzoneInstructions"],
div[class*="st-key-back_option_upload"] [data-testid="stFileUploaderDropzoneInstructions"],
div[class*="st-key-front_option_upload"] [data-testid="stFileUploader"] small,
div[class*="st-key-back_option_upload"] [data-testid="stFileUploader"] small{
  display:none!important;
}
/* Remove the excess gallery gap after the one-line control row. */
.gallery-heading{margin:10px 0 9px!important;}

/* Camera control sizing. */

/* FINAL CORNER POLISH: one clipped rounded surface, matching camera geometry. */
div[class*="st-key-front_option_upload"],
div[class*="st-key-back_option_upload"]{
  border-radius:11px!important;overflow:hidden!important;
  background:transparent!important;isolation:isolate!important;
}
div[class*="st-key-front_option_upload"]::before,
div[class*="st-key-back_option_upload"]::before{
  inset:0!important;border-radius:11px!important;
  background-color:#FFFFFF!important;
  border:1px solid var(--line)!important;
  box-shadow:none!important;
  clip-path:inset(0 round 11px)!important;
}
div[class*="st-key-front_option_upload"] [data-testid="stFileUploader"],
div[class*="st-key-back_option_upload"] [data-testid="stFileUploader"]{
  border-radius:11px!important;overflow:hidden!important;
}


/* V10: Hide Streamlit hover controls, including fullscreen, regardless of tooltip text. */
[data-testid="stImage"] button,
[data-testid="stImage"] [data-testid="stElementToolbar"],
[data-testid="stImage"] [data-testid="StyledFullScreenButton"],
[data-testid="stElementToolbar"]:has(button[title*="fullscreen" i]),
[data-testid="stElementToolbar"],
button[title="Fullscreen"],button[title="View fullscreen"],
button[aria-label="Fullscreen"],button[aria-label="View fullscreen"],
[data-testid="stImageFullscreenButton"] {display:none!important;visibility:hidden!important;pointer-events:none!important}
/* V10: small, plain Clear button. */
.st-key-clear_front button,.st-key-clear_back button{
 min-height:26px!important;height:26px!important;max-height:26px!important;
 padding:0 12px!important;font-size:11px!important;border-radius:7px!important;
 border:1px solid var(--line)!important;background:#FFFFFF!important;color:var(--muted)!important;
 box-shadow:none!important;
}
/* Match the adjacent control proportions. */
div[class*="st-key-front_option_camera"],div[class*="st-key-back_option_camera"]{
 position:relative!important;display:block!important;height:46px!important;min-height:46px!important;
 margin:0!important;padding:0!important;overflow:hidden!important;border-radius:11px!important;
}
div[class*="st-key-front_option_camera"] button,div[class*="st-key-back_option_camera"] button{
 display:flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;
 width:100%!important;min-height:46px!important;height:46px!important;max-height:46px!important;
 margin:0!important;border:0!important;border-radius:11px!important;
 background:var(--accent)!important;color:white!important;font-size:12px!important;
 font-weight:600!important;box-shadow:0 4px 10px rgb(var(--accent-rgb) / .12)!important;
}
div[class*="st-key-front_option_camera"] button:hover,div[class*="st-key-back_option_camera"] button:hover{
 background:var(--accent)!important;color:white!important;
}
/* Results: use a single content panel and no independent empty HTML marker blocks. */
.result-body{max-height:290px!important;overflow-y:auto!important;margin:0 0 17px!important;padding:0 3px 3px 0!important}
.result-grid{row-gap:18px!important;column-gap:20px!important}
.result-field{padding:3px 0 13px!important}
.result-value{font-size:16px!important;font-weight:650!important;line-height:1.45!important}
.results-head{font-size:18px!important}
.results-content{padding:5px 1px 4px;margin-top:4px}
/* Small separator space above expander; no fake blank panel. */
.st-key-result_details{margin-top:13px!important}


/* V11: cameras are dialogs; the document cards must never expand to contain a live feed. */
[data-testid="stDialog"] [data-testid="stCameraInput"]{width:100%!important;max-width:100%!important}
/* Smaller empty-state field panel; keep breathing room above the card's bottom border. */
.st-key-results_panel .blank-results{
  padding:13px 18px!important;
  min-height:0!important;
  margin:2px 0 10px!important;
  line-height:1.5!important;
  box-sizing:border-box!important;
}
.st-key-results_panel [data-testid="stVerticalBlockBorderWrapper"]{
  padding-bottom:18px!important;
  box-sizing:border-box!important;
}
.st-key-results_panel .results-sub{margin-bottom:2px!important}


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

.stApp :is(.st-key-front_option_camera, .st-key-back_option_camera) button[kind="primary"] {
  height: 46px !important;
  min-height: 46px !important;
  border-radius: 12px !important;
  box-shadow: none !important;
}
.stApp :is(.st-key-front_option_camera, .st-key-back_option_camera) button p,
.stApp :is(.st-key-front_option_upload, .st-key-back_option_upload)::after {
  font: 500 14px/1.2 var(--website-font) !important;
}
.stApp :is(.st-key-front_option_upload, .st-key-back_option_upload)::before {
  border-radius: 12px !important;
  background-position: calc(50% - 56px) center !important;
}
.stApp :is(.st-key-front_option_upload, .st-key-back_option_upload)::after { left: calc(50% - 34px) !important; }
.stApp .stButton button[kind="primary"]:not(:is(.st-key-front_option_camera, .st-key-back_option_camera) button):not([class*="_sample_"] button) {
  border-radius: 999px !important;
}
</style>''', unsafe_allow_html=True)

for side in ('front', 'back'):
    st.session_state.setdefault(f'{side}_img', None)
    st.session_state.setdefault(f'{side}_token', None)
    st.session_state.setdefault(f'{side}_camera', False)
    st.session_state.setdefault(f'{side}_upload_generation', 0)
    st.session_state.setdefault(f'{side}_shot_generation', 0)
st.session_state.setdefault('result', None)
st.session_state.setdefault('active_sample', None)

def update_side(side, data):
    st.session_state[f'{side}_img'] = data
    st.session_state.result = None


@st.dialog('Take a photo', width='large')
def camera_capture_dialog(side):
    """Capture a document in a separate modal, as in the Face Liveness demo.

    No camera widget is ever inserted into the front/back cards.
    """
    label = 'front side' if side == 'front' else 'back side'
    st.markdown(f'**Capture {label}**')
    st.caption('Position the document in the frame, then take a photo.')
    shot_key = f'shot_{side}_{st.session_state[f"{side}_shot_generation"]}'
    captured = st.camera_input('Camera preview', key=shot_key,
                               label_visibility='collapsed')
    accept, cancel = st.columns(2, gap='small')
    with accept:
        if st.button('Use this photo', type='primary', use_container_width=True,
                     disabled=captured is None, key=f'use_camera_{side}'):
            update_side(side, captured.getvalue())
            st.session_state[f'{side}_token'] = None
            st.session_state[f'{side}_upload_generation'] += 1
            st.session_state[f'{side}_shot_generation'] += 1
            st.session_state.active_sample = None
            st.rerun()  # full rerun closes the dialog and updates the card
    with cancel:
        if st.button('Cancel', use_container_width=True, key=f'cancel_camera_{side}'):
            st.session_state[f'{side}_shot_generation'] += 1
            st.rerun()  # close without changing either image


def store_uploaded_image(side, widget_key):
    """Use 1.py's on-change/rotating-key pattern to hide upload file chips."""
    uploaded = st.session_state.get(widget_key)
    if uploaded is None:
        return
    data = uploaded.getvalue()
    import hashlib
    st.session_state[f'{side}_token'] = hashlib.sha256(data).hexdigest()
    update_side(side, data)
    st.session_state.active_sample = None
    st.session_state[f'{side}_upload_generation'] += 1


def clear_side(side):
    """Remove one side without resurrecting an old file uploader value."""
    update_side(side, None)
    st.session_state[f'{side}_token'] = None
    st.session_state[f'{side}_camera'] = False
    st.session_state[f'{side}_upload_generation'] += 1
    st.session_state[f'{side}_shot_generation'] += 1
    st.session_state.active_sample = None


def load_sample(i):
    front = ROOT / 'examples' / f'{i}_f.jpg'
    back = ROOT / 'examples' / f'{i}_b.jpg'
    if not front.is_file():
        return
    for side, path in (('front', front), ('back', back)):
        # Reset underlying uploader even if a sample replaces an uploaded file.
        st.session_state[f'{side}_token'] = None
        st.session_state[f'{side}_upload_generation'] += 1
        st.session_state[f'{side}_shot_generation'] += 1
        st.session_state[f'{side}_camera'] = False
        update_side(side, path.read_bytes() if path.is_file() else None)
    st.session_state.active_sample = i

def fit_preview(data):
    # Consistent, wide 1.7:1 card aspect ratio; source image is never cropped.
    canvas = Image.new('RGB', (900, 410), PREVIEW_BACKGROUND)
    if data:
        try:
            pic = Image.open(io.BytesIO(data)).convert('RGB')
            pic = ImageOps.contain(pic, (892, 402))
            canvas.paste(pic, ((900-pic.width)//2, (410-pic.height)//2))
        except Exception:
            pass
    return canvas

def sample_thumb(i):
    f=ROOT/'examples'/f'{i}_f.jpg'
    b=ROOT/'examples'/f'{i}_b.jpg'
    if not f.is_file(): return None
    try:
        a=ImageOps.fit(Image.open(f).convert('RGB'),(170,105))
        pair=Image.new('RGB', (346, 105), PREVIEW_BACKGROUND)
        pair.paste(a,(0,0))
        if b.is_file(): pair.paste(ImageOps.fit(Image.open(b).convert('RGB'),(170,105)),(176,0))
        output=io.BytesIO();pair.save(output,'JPEG',quality=76)
        return base64.b64encode(output.getvalue()).decode('ascii')
    except Exception: return None

def fields(obj, prefix=''):
    if isinstance(obj,dict):
        for key,value in obj.items():
            if str(key).lower() in ('image','images','faceimage','documentimage'):continue
            label=f'{prefix}.{key}' if prefix else str(key)
            if isinstance(value,(dict,list)):
                yield from fields(value,label)
            else:
                yield label,value
    elif isinstance(obj,list):
        for i,val in enumerate(obj):yield from fields(val,f'{prefix}[{i}]')

# Verify SDK activation and model initialization before drawing the status badge.
# Module-level SDK state survives normal Streamlit script reruns.
startup_error = None
try:
    activate()
except SDKError as exc:
    startup_error = str(exc)

logo_svg = (ROOT / 'assets' / 'truverion-logo.svg').read_bytes()
logo_data = base64.b64encode(logo_svg).decode('ascii')
st.markdown(
    f'''<div class="demo-brandbar">
        <img class="demo-brand-logo" src="data:image/svg+xml;base64,{logo_data}" alt="Truverion">
        <span class="demo-brand-badge">DEVELOPER PLAYGROUND&nbsp; • &nbsp;DOCUMENT SDK</span>
    </div>
    <section class="truverion-hero" aria-labelledby="demo-title">
        <div class="truverion-eyebrow">Identity verification technology</div>
        <h1 id="demo-title">ID Document Recognition</h1>
        <p>Use one or both sides of an ID document to extract fields and review the SDK output.</p>
    </section>''',
    unsafe_allow_html=True,
)

sdk_state = status()
if sdk_state['ready']:
    engine_label = 'Recognition engine active'
    setup_message = None
elif not sdk_state['engine_present']:
    engine_label = 'SDK not detected'
    setup_message = 'Add your vendor SDK engine/ folder and its native libraries.'
elif not sdk_state['models_present']:
    engine_label = 'Model files missing'
    setup_message = 'Restore the SDK model data in engine/bin.'
elif not sdk_state['license_configured'] or (startup_error or '').startswith('No license configured'):
    engine_label = 'Activation required'
    setup_message = 'Set LICENSE_KEY or add your authorized license.txt to the project root.'
else:
    engine_label = 'SDK startup failed'
    setup_message = 'Check your SDK libraries and license, then retry initialization.'

license_label = f"Activated · {str(sdk_state['license_mode']).title()}" if sdk_state['ready'] else 'Not verified'
summary = [
    ('ENGINE STATUS', engine_label, 'ok' if sdk_state['ready'] else 'pending'),
    ('LICENSE', license_label, ''),
    ('INPUT MODE', 'One side / Both sides', ''),
    ('RUNTIME', 'Local SDK', ''),
]
for col, (label, value, card_style) in zip(st.columns(4, gap='medium'), summary):
    with col:
        st.markdown(
            f'<div class="stat {card_style}"><div class="statlabel">{label}</div>'
            f'<div class="statvalue">{value}</div></div>',
            unsafe_allow_html=True,
        )

if setup_message:
    with st.container(key='sdk_setup_help'), st.expander('SDK setup status and troubleshooting', expanded=True):
        st.markdown(setup_message)
        if startup_error and engine_label == 'SDK startup failed':
            st.caption(startup_error)
        if st.button('Retry SDK initialization', key='retry_sdk'):
            st.rerun()

st.markdown('<div class="section-kicker">01 — SELECT YOUR DOCUMENT IMAGES</div>',unsafe_allow_html=True)
front_col,back_col=st.columns(2,gap='medium',vertical_alignment='top')

def image_card(side):
    is_front = side == 'front'
    label = 'Front side' if is_front else 'Back side (optional)'
    # Keep card contents in normal document flow: no absolute-positioned headings.
    with st.container(border=True):
        heading_col, clear_col = st.columns([5, 1], gap='small', vertical_alignment='center')
        with heading_col:
            st.markdown(
                f'<div class="document-card-title">'
                f'<span class="document-icon">▧</span> {html.escape(label)}'
                f'</div>',
                unsafe_allow_html=True,
            )
        with clear_col:
            if st.button('Clear', key=f'clear_{side}', help=f'Clear {label}',
                         use_container_width=True):
                clear_side(side)
                st.rerun()

        selected_image = st.session_state[f'{side}_img']
        if selected_image:
            st.image(fit_preview(selected_image), use_container_width=True)
        else:
            empty_title = 'No front image selected' if is_front else 'No back image selected'
            empty_description = (
                'Upload an image, open the camera, or choose a sample.'
                if is_front else 'Optional — add the reverse side only if needed.'
            )
            st.markdown(
                '<div class="empty-document-preview">'
                '<div class="empty-document-content">'
                '<div class="empty-document-icon">'
                '<svg viewBox="0 0 24 24" aria-hidden="true">'
                '<rect x="3" y="4" width="18" height="16" rx="2" />'
                '<circle cx="8.5" cy="9" r="1.5" />'
                '<path d="m5 17 5-5 3.3 3.3 2.2-2.2L19 17" />'
                '</svg></div>'
                f'<div class="empty-document-title">{empty_title}</div>'
                f'<div class="empty-document-description">{empty_description}</div>'
                '</div></div>',
                unsafe_allow_html=True,
            )
        upload_col, camera_col = st.columns(2, gap='small')
        with upload_col:
            generation = st.session_state[f'{side}_upload_generation']
            widget_key = f'upload_{side}_{generation}'
            with st.container(key=f'{side}_option_upload'):
                st.file_uploader(
                    'Upload Image', type=['jpg', 'jpeg', 'png', 'webp'],
                    key=widget_key, label_visibility='collapsed',
                    accept_multiple_files=False,
                    on_change=store_uploaded_image,
                    args=(side, widget_key),
                )
        with camera_col:
            with st.container(key=f'{side}_option_camera'):
                if st.button('Open Camera', icon=':material/photo_camera:',
                             key=f'camera_{side}', use_container_width=True):
                    camera_capture_dialog(side)
        st.markdown(
            '<div class="smallhint">'
            + ('Image ready' if selected_image else '&nbsp;')
            + '</div>', unsafe_allow_html=True,
        )

with front_col:image_card('front')
with back_col:image_card('back')

st.markdown('<div class="section-kicker">02 — SAMPLE DOCUMENTS · CLICK TO LOAD</div>',unsafe_allow_html=True)
css=[]
for i in range(1,6):
    encoded=sample_thumb(i)
    if encoded:
        css.append(f'.st-key-sample_{i} button{{background-image:url("data:image/jpeg;base64,{encoded}")!important;background-position:center!important;background-size:cover!important;color:transparent!important;font-size:0!important}}')
        css.append(f'.st-key-sample_{i} button:hover{{border:2px solid var(--accent)!important;filter:brightness(.97)}}')
if css:st.markdown('<style>'+''.join(css)+'</style>',unsafe_allow_html=True)
cols=st.columns(5,gap='small')
for i,c in enumerate(cols,1):
    with c:
        source=ROOT/'examples'/f'{i}_f.jpg'
        if st.button(f'Document {i}',key=f'sample_{i}',disabled=not source.is_file(),use_container_width=True):
            load_sample(i)
            st.rerun()

st.markdown('<div class="section-kicker">03 — RECOGNITION RESULTS</div>',unsafe_allow_html=True)
with st.container(border=True, key='results_panel'):
    first,second=st.columns([3,1],vertical_alignment='center')
    with first:
        st.markdown('<div class="results-head">Recognition Results</div><div class="results-sub">Review extracted fields from one side or both sides of the selected document.</div>',unsafe_allow_html=True)
    with second:
        valid=bool(st.session_state.front_img or st.session_state.back_img)
        triggered=st.button('Recognize Document',type='primary',use_container_width=True,disabled=not valid)
    if triggered:
        try:
            with st.spinner('Recognizing document…'):
                st.session_state.result=recognize_document(st.session_state.front_img,st.session_state.back_img)
        except Exception as exc:
            st.error(f'Could not recognize document: {exc}')
    result = st.session_state.result
    if result is None:
        st.markdown('<div class="blank-results">Choose an image and click Recognize Document to view extracted fields.</div>', unsafe_allow_html=True)
    else:
        items = list(fields(result))
        priority = ('documentname','countryname','name','documentnumber','dateofbirth','dateofexpiry')
        items.sort(key=lambda x: next((i for i,k in enumerate(priority) if x[0].lower().split('.')[-1] == k), 99))
        field_html = ''.join(
            '<div class="result-field"><div class="result-key">' + html.escape(str(k)) +
            '</div><div class="result-value">' + html.escape(str(v) if v is not None else '—') +
            '</div></div>' for k,v in items
        )
        st.markdown(
            '<div class="results-content"><div class="result-body"><div class="result-grid">' +
            (field_html or '<span>No text fields returned by the SDK.</span>') +
            '</div></div></div>', unsafe_allow_html=True,
        )
        with st.container(key='result_details'):
            with st.expander('Raw JSON and extracted images'):
                st.json(result)
                st.download_button('Download JSON', json.dumps(result, indent=2, ensure_ascii=False),
                                   file_name='truverion_id_result.json', mime='application/json')
                images = result.get('image', {}) if isinstance(result, dict) else {}
                if isinstance(images, dict):
                    for name, value in images.items():
                        try:
                            st.caption(name)
                            st.image(base64.b64decode(value), width=180)
                        except Exception:
                            pass

with st.expander('SDK information'):
    st.json(status())
