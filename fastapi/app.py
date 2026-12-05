"""TRUVERION ID Document Liveness Detection REST API."""
from __future__ import annotations
import base64
import binascii
from fastapi import FastAPI, File, UploadFile, HTTPException
from pydantic import BaseModel
from core.sdk import MAX_BYTES
from core.isolated import check_isolated, sdk_configuration

app = FastAPI(title='TRUVERION ID Document Liveness Detection API', version='1.0.0',
              description='Native SDK-backed ID document spoof detection. Swagger: /docs')

class Base64Request(BaseModel):
    base64: str


def run_check(data: bytes):
    try:
        return check_isolated(data)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

@app.get('/health')
def health():
    return {'service': 'truverion-id-document-liveness', 'sdk': sdk_configuration()}

@app.post('/api/v1/check')
@app.post('/process_image')
async def upload_document(image: UploadFile = File(...)):
    if image.content_type and image.content_type not in ('image/jpeg', 'image/png', 'image/webp', 'image/bmp', 'image/tiff', 'application/octet-stream'):
        raise HTTPException(status_code=415, detail='Unsupported image content type')
    raw = await image.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(status_code=413, detail='Image exceeds 15 MB limit')
    return run_check(raw)

@app.post('/process_image_base64')
def upload_document_base64(body: Base64Request):
    try:
        encoded = body.base64.split(',', 1)[-1]
        raw = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error) as exc:
        raise HTTPException(status_code=422, detail='Invalid base64 image') from exc
    if len(raw) > MAX_BYTES:
        raise HTTPException(status_code=413, detail='Image exceeds 15 MB limit')
    return run_check(raw)
