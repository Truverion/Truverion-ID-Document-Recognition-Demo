"""FastAPI API using the exact OCR SDK invoked by the original Flask app."""
import os
import sys
import base64
import binascii
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
from shared.sdk import recognize_document, recognize_other, SDKError, status

app = FastAPI(title='TRUVERION ID Document Recognition API', version='1.0.0',
              description='Document, credit-card and barcode OCR using the installed TRUVERION SDK.')
MAX_FILE = int(os.getenv('MAX_UPLOAD_MB', '15')) * 1024 * 1024

class Base64Request(BaseModel):
    image: str
    image2: str | None = None


def decoded(value: str | None):
    if value is None:
        return None
    try:
        if value.startswith('data:'):
            value = value.split(',', 1)[1]
        result = base64.b64decode(value, validate=True)
        if len(result) > MAX_FILE:
            raise HTTPException(413, 'Image exceeds configured size limit')
        if not result:
            raise HTTPException(400, 'Image cannot be empty')
        return result
    except (ValueError, binascii.Error):
        raise HTTPException(400, 'Invalid base64 image')


async def uploaded(file: UploadFile | None):
    if file is None:
        return None
    value = await file.read(MAX_FILE + 1)
    if len(value) > MAX_FILE:
        raise HTTPException(413, 'Image exceeds configured size limit')
    if not value:
        raise HTTPException(400, 'Image cannot be empty')
    return value


def process(fn, *args):
    try:
        return {'status': 'ok', 'data': fn(*args)}
    except SDKError as exc:
        raise HTTPException(503, str(exc))
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    except Exception as exc:
        raise HTTPException(500, f'SDK recognition failed: {exc}')


@app.get('/health')
def health():
    info = status()
    return {'status': 'ready' if info['ready'] else 'not_initialized', **info}


@app.post('/api/read_idcard')
async def read_idcard(image: UploadFile | None = File(default=None), image2: UploadFile | None = File(default=None)):
    return process(recognize_document, await uploaded(image), await uploaded(image2))


@app.post('/api/read_idcard_base64')
def read_idcard_base64(body: Base64Request):
    return process(recognize_document, decoded(body.image), decoded(body.image2))


@app.post('/api/read_credit')
async def read_credit(image: UploadFile = File(...)):
    return process(recognize_other, await uploaded(image), 'credit')


@app.post('/api/read_credit_base64')
def read_credit_base64(body: Base64Request):
    return process(recognize_other, decoded(body.image), 'credit')


@app.post('/api/read_barcode')
async def read_barcode(image: UploadFile = File(...)):
    return process(recognize_other, await uploaded(image), 'barcode')


@app.post('/api/read_barcode_base64')
def read_barcode_base64(body: Base64Request):
    return process(recognize_other, decoded(body.image), 'barcode')
