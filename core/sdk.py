"""Shared adapter around the original ID_Live native SDK.

The vendor engine/model and native dependencies are not distributed in the supplied ZIP.
This adapter deliberately preserves the vendor's processImage arguments and fields.
"""
from __future__ import annotations
import importlib
import json
import os
from pathlib import Path
from threading import RLock
from typing import Any
import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 15 * 1024 * 1024
MAX_PIXELS = 25_000_000
# Reduce peak memory before sending pixels to the native library.
# Set ID_LIVENESS_MAX_SIDE=0 to use original resolution.
MAX_SIDE = max(0, int(os.getenv('ID_LIVENESS_MAX_SIDE', '2048')))
Image.MAX_IMAGE_PIXELS = MAX_PIXELS
THRESHOLD = float(os.getenv('ID_LIVENESS_THRESHOLD', '0.5'))
_lock = RLock()
_sdk = None
_state = {'ready': False, 'error': 'SDK not initialized', 'device_id': None}


def get_state() -> dict:
    return dict(_state)


def activate() -> dict:
    global _sdk
    with _lock:
        if _state['ready']:
            return get_state()
        try:
            header = importlib.import_module('engine.header')
            try:
                _state['device_id'] = header.get_deviceid().decode('utf-8', errors='replace')
            except Exception:
                pass
            keys = []
            online = os.getenv('LICENSE_KEY', '').strip()
            if online:
                keys.append(online)
            file = ROOT / 'license.txt'
            if file.is_file():
                offline = file.read_text(encoding='utf-8').strip()
                if offline:
                    keys.append(offline)
            if not keys:
                raise RuntimeError('SDK license missing: set LICENSE_KEY or add license.txt')
            if all(header.set_activation(key.encode('utf-8')) != 0 for key in keys):
                raise RuntimeError('SDK activation failed; check your license and native dependencies')
            model = ROOT / 'engine' / 'model'
            if not model.is_dir():
                raise RuntimeError('SDK model directory missing: engine/model')
            init_code = header.init_sdk(str(model).encode('utf-8'))
            if init_code != 0:
                raise RuntimeError(f'SDK initialization failed (code {init_code})')
            _sdk = header
            _state.update(ready=True, error=None)
        except Exception as exc:
            _sdk = None
            _state.update(ready=False, error=str(exc))
        return get_state()


def decode_image(data: bytes) -> Image.Image:
    if not data:
        raise ValueError('No image provided')
    if len(data) > MAX_BYTES:
        raise ValueError('Image exceeds 15 MB limit')
    import io
    try:
        with Image.open(io.BytesIO(data)) as source:
            if source.width * source.height > MAX_PIXELS:
                raise ValueError('Image dimensions too large')
            image = ImageOps.exif_transpose(source)
            if MAX_SIDE and max(image.size) > MAX_SIDE:
                image.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
            image = image.convert('RGB')
            image.load()
            return image
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError('Invalid or unsupported image file') from exc


def check(data: bytes, threshold: float = THRESHOLD) -> dict[str, Any]:
    if not 0 <= threshold <= 1:
        raise ValueError('Threshold must be between 0 and 1')
    image = decode_image(data)
    if not _state['ready']:
        activate()
    if not _state['ready']:
        raise RuntimeError(_state['error'] or 'SDK unavailable')
    pixels = np.ascontiguousarray(np.asarray(image, dtype=np.uint8))
    with _lock:
        response = _sdk.processImage(pixels, pixels.shape[1], pixels.shape[0])
    if not response:
        raise RuntimeError('SDK returned no result')
    try:
        vendor = json.loads(response.decode('utf-8') if isinstance(response, bytes) else response)
    except (ValueError, AttributeError, TypeError) as exc:
        raise RuntimeError('SDK returned invalid JSON') from exc
    if vendor.get('status') != 'Ok':
        raise ValueError(vendor.get('message') or 'Document not found or not readable')
    try:
        scores = {
            'screen_replay': float(vendor['screenReply']),
            'portrait_replacement': float(vendor['portraitReplace']),
            'printed_copy': float(vendor['printedCopy']),
        }
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError('SDK returned incomplete integrity scores') from exc
    # Original demo: lower-than-threshold on ANY integrity score => spoof.
    result = 'genuine' if all(s >= threshold for s in scores.values()) else 'spoof'
    return {'status': 'ok', 'result': result, 'threshold': threshold,
            'scores': scores, 'raw_sdk_result': vendor}
