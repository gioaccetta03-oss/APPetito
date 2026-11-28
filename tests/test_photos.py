# -*- coding: utf-8 -*-
import csv
from pathlib import Path

from backend import photos as backend_photos
from frontend import photos as frontend_photos

REPO_ROOT = Path(__file__).resolve().parent.parent


class _FakeUploadedFile:
    def __init__(self, name, content):
        self.name = name
        self._content = content

    def getvalue(self):
        return self._content


def test_resolve_falls_back_when_empty():
    assert frontend_photos.resolve(None, "fallback.png") == "fallback.png"
    assert frontend_photos.resolve("", "fallback.png") == "fallback.png"


def test_resolve_passes_through_http_urls():
    url = "https://example.supabase.co/storage/v1/object/public/photos/x.png"
    assert frontend_photos.resolve(url, "fallback.png") == url


def test_resolve_turns_relative_path_into_absolute():
    resolved = frontend_photos.resolve("assets/avatars/user_1.png", "fallback.png")
    assert resolved == str(REPO_ROOT / "assets" / "avatars" / "user_1.png")


def test_save_photo_returns_none_for_no_upload():
    assert backend_photos.save_photo(None, prefix="test") is None


def test_save_photo_writes_to_local_uploads_in_csv_mode(tmp_path, monkeypatch):
    monkeypatch.setattr(backend_photos, "UPLOAD_DIR", tmp_path)
    uploaded = _FakeUploadedFile("photo.jpg", b"fake-image-bytes")

    path = backend_photos.save_photo(uploaded, prefix="post_1")

    assert path.startswith("assets/uploads/post_1_")
    saved_file = tmp_path / Path(path).name
    assert saved_file.read_bytes() == b"fake-image-bytes"


def test_seed_photo_paths_exist_on_disk():
    """A blank photo is fine (initials / illustration are shown); a path must exist."""
    found = 0
    for table, column in (("users", "photo_url"), ("posts", "photo_url"), ("reviews", "photos"),
                          ("post_photos", "url")):
        with open(REPO_ROOT / "data" / f"{table}.csv", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                for path in filter(None, (row.get(column) or "").split(";")):
                    assert (REPO_ROOT / path).is_file(), path
                    found += 1
    assert found >= 9
