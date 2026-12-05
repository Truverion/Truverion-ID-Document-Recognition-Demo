"""SDK adapter with verified startup activation, original online/offline license fallback."""
import importlib
import json
import os
import tempfile
import threading
from contextlib import ExitStack, contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_LOCK = threading.RLock()
_READY = False
_ERROR = None
_HEADER = None
_LICENSE_MODE = None

class SDKError(RuntimeError):
    pass


def _decode(raw):
    return raw.decode('utf-8') if isinstance(raw, bytes) else raw


def _response(raw):
    if isinstance(raw, dict):
        return raw
    result = json.loads(_decode(raw))
    if not isinstance(result, dict):
        raise SDKError('Unexpected SDK response format')
    return result


def activate(force=False):
    """Call on process startup, report actual activation AND init success."""
    global _READY, _ERROR, _HEADER, _LICENSE_MODE
    with _LOCK:
        if _READY and not force:
            return status()
        _READY = False
        _ERROR = None
        _LICENSE_MODE = None
        if not (ROOT/'engine'/'header.py').is_file():
            _ERROR = 'Missing engine/header.py: add your original SDK engine files.'
            raise SDKError(_ERROR)
        if not (ROOT/'engine'/'bin').is_dir():
            _ERROR = 'Missing engine/bin: add the original SDK model data.'
            raise SDKError(_ERROR)
        try:
            _HEADER = importlib.import_module('engine.header')
            keys=[]
            if os.environ.get('LICENSE_KEY', '').strip():
                keys.append(('online',os.environ['LICENSE_KEY'].strip()))
            if (ROOT/'license.txt').is_file():
                offline=(ROOT/'license.txt').read_text(encoding='utf-8').strip()
                if offline:
                    keys.append(('offline',offline))
            if not keys:
                raise SDKError('No license configured: set LICENSE_KEY or provide license.txt.')
            failures=[]
            for mode,key in keys:
                response=_response(_HEADER.set_activation(key.encode('utf-8')))
                if response.get('errorCode') == 0:
                    _LICENSE_MODE=mode
                    break
                failures.append(f'{mode} activation errorCode={response.get("errorCode")}')
            else:
                raise SDKError('License activation failed: '+', '.join(failures))
            response=_response(_HEADER.init_sdk(str(ROOT/'engine'/'bin').encode('utf-8')))
            if response.get('errorCode') != 0:
                raise SDKError(f'SDK initialization failed: errorCode={response.get("errorCode")}')
            _READY=True
            return status()
        except Exception as exc:
            _ERROR=str(exc)
            if isinstance(exc, SDKError):
                raise
            raise SDKError('SDK startup failed: '+str(exc)) from exc


def status():
    return {'ready': _READY,
            'state': 'active' if _READY else ('error' if _ERROR else 'not_initialized'),
            'error': _ERROR,
            'license_mode': _LICENSE_MODE if _READY else None,
            'engine_present': (ROOT/'engine'/'header.py').is_file(),
            'models_present': (ROOT/'engine'/'bin').is_dir(),
            'license_configured': bool(os.environ.get('LICENSE_KEY','').strip() or (ROOT/'license.txt').is_file())}


@contextmanager
def temporary_image(data: bytes):
    if not data:
        raise ValueError('Image is empty')
    fd, path=tempfile.mkstemp(suffix='.jpg')
    try:
        with os.fdopen(fd,'wb') as file:
            file.write(data)
        yield path
    finally:
        try: os.unlink(path)
        except FileNotFoundError: pass


def recognize_document(front: bytes | None, back: bytes | None):
    if not front and not back:
        raise ValueError('Provide at least one document image')
    activate()
    with _LOCK, ExitStack() as stack:
        main=stack.enter_context(temporary_image(front or back))
        other=stack.enter_context(temporary_image(back)) if front and back else ''
        return _response(_HEADER.ocr_id_card(main.encode('utf-8'),other.encode('utf-8')))


def recognize_other(data: bytes,kind: str):
    if kind not in ('credit','barcode'):
        raise ValueError('Unsupported recognition kind')
    activate()
    with _LOCK, temporary_image(data) as path:
        handler=_HEADER.ocr_credit_card if kind=='credit' else _HEADER.ocr_barcode
        return _response(handler(path.encode('utf-8')))
