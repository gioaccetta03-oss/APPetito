# -*- coding: utf-8 -*-
"""One-off script: load data/*.csv into a fresh Supabase project.

Usage (from the repo root, with the project's virtualenv active):

    # PowerShell
    $env:SUPABASE_URL = "https://your-project.supabase.co"
    $env:SUPABASE_KEY = "your-service-or-anon-key"
    python scripts/seed_supabase.py

Run supabase/schema.sql in the Supabase SQL editor first, and
supabase/after_seed.sql right after this script finishes.
"""
import csv
import os
import sys
from datetime import datetime
from pathlib import Path

from supabase import create_client

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
sys.path.insert(0, str(ROOT))

from backend.seed_dates import resolve_row  # noqa: E402

# A table that references another one (via a foreign key) must be seeded
# after the table it points to -- this order respects that.
TABLE_ORDER = [
    "users", "ingredients", "posts", "food", "meals",
    "post_ingredient", "matches", "reviews", "views",
    "conversations", "messages", "review_likes", "follows", "post_photos",
]


PHOTO_PREFIX = "assets/photos/"
BUCKET = "photos"


def upload_photos(client, rows):
    """Upload the dish photos named in these rows to the public bucket and point
    the rows at their public URLs. If an upload fails, the repo path is kept
    (it still works, because the files ship with the app)."""
    urls = {}

    def public_url(path):
        if not path.startswith(PHOTO_PREFIX) or not (ROOT / path).is_file():
            return path
        if path not in urls:
            name = Path(path).name
            try:
                client.storage.from_(BUCKET).upload(
                    name, (ROOT / path).read_bytes(),
                    {"content-type": "image/jpeg", "upsert": "true"})
                urls[path] = client.storage.from_(BUCKET).get_public_url(name)
            except Exception as error:  # e.g. the bucket doesn't exist yet
                print(f"  could not upload {name}: {error}")
                urls[path] = path
        return urls[path]

    for row in rows:
        for column in ("photo_url", "url", "photos"):
            if row.get(column):
                row[column] = ";".join(public_url(part) for part in row[column].split(";"))


def load_csv_rows(table):
    path = DATA_DIR / f"{table}.csv"
    with open(path, newline="", encoding="utf-8") as f:
        now = datetime.now()
        rows = [resolve_row(row, now) for row in csv.DictReader(f)]
    # Drop empty optional fields so Postgres falls back to the column's own
    # default instead of inserting an empty string into a number/timestamp.
    for row in rows:
        for key in list(row):
            if row[key] == "":
                del row[key]
    return rows


def main():
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        sys.exit("Set the SUPABASE_URL and SUPABASE_KEY environment variables first.")

    client = create_client(url, key)
    for table in TABLE_ORDER:
        rows = load_csv_rows(table)
        if not rows:
            print(f"{table}: nothing to seed")
            continue
        upload_photos(client, rows)
        # a bulk insert needs the same keys in every row: group rows by shape
        shapes = {}
        for row in rows:
            shapes.setdefault(tuple(sorted(row)), []).append(row)
        for group in shapes.values():
            client.table(table).insert(group).execute()
        print(f"{table}: inserted {len(rows)} rows")

    print("Done. Now run supabase/after_seed.sql in the Supabase SQL editor.")


if __name__ == "__main__":
    main()
