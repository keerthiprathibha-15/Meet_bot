# backend/app/utils.py
import base64

def b64_to_bytes(b64str):
    return base64.b64decode(b64str)
