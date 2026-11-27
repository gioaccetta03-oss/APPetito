# -*- coding: utf-8 -*-
"""Photo storage: a public Supabase Storage bucket ("photos") in Supabase
mode, a local assets/uploads/ folder in CSV/demo mode. Either way, callers
get back a string to store on a `photo_url` column -- a public URL in
Supabase mode, a repo-relative path in CSV mode.
"""
import time
from pathlib import Path

from backend.db import _get_client

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "assets" / "uploads"
BUCKET_NAME = "photos"


def save_photo(uploaded_file, prefix):
    """Save an `st.file_uploader` result. Returns None if `uploaded_file` is None."""
    if uploaded_file is None:
        return None

    suffix = Path(uploaded_file.name).suffix or ".jpg"
    filename = f"{prefix}_{int(time.time() * 1000)}{suffix}"
    data = uploaded_file.getvalue()

    client = _get_client()
    if client is not None:
        client.storage.from_(BUCKET_NAME).upload(filename, data)
        return client.storage.from_(BUCKET_NAME).get_public_url(filename)

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / filename).write_bytes(data)
    return f"assets/uploads/{filename}"
