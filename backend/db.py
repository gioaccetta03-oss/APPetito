# -*- coding: utf-8 -*-
"""The only module that touches raw data.

Everything else calls get()/insert()/update() and never cares whether the
data actually lives in Supabase or in the demo CSV files.

- If st.secrets has SUPABASE_URL and SUPABASE_KEY, we talk to Supabase.
- Otherwise we fall back to loading data/*.csv into memory (demo mode).
  This fallback must always keep working, even with no internet connection.
"""
import csv
from datetime import datetime
from pathlib import Path

import streamlit as st

from backend.models import ID_TABLES
from backend.seed_dates import resolve_row

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _supabase_client():
    try:
        url = st.secrets.get("SUPABASE_URL")
        key = st.secrets.get("SUPABASE_KEY")
    except Exception:
        return None
    if not url or not key:
        return None
    from supabase import create_client
    return create_client(url, key)


@st.cache_resource
def _get_client():
    return _supabase_client()


@st.cache_resource
def _load_demo_store():
    """Load every data/*.csv into memory once per app process (demo mode).

    Relative dates ("now-5m", "day+1 20:00"...) are resolved here, so they are
    fixed until the app restarts or "Reset demo data" is used.
    """
    store = {}
    now = datetime.now()
    for csv_path in sorted(DATA_DIR.glob("*.csv")):
        table = csv_path.stem
        with open(csv_path, newline="", encoding="utf-8") as f:
            store[table] = [resolve_row(row, now) for row in csv.DictReader(f)]
    return store


def reset_demo_store():
    """Forget the cached in-memory CSV data so it gets reloaded fresh.

    Used by tests so each test starts from the original CSV data again.
    """
    _load_demo_store.clear()


def _matches(row, where):
    return all(str(row.get(key)) == str(value) for key, value in where.items())


def _next_id(rows):
    ids = [int(r["id"]) for r in rows if str(r.get("id", "")).strip()]
    return str(max(ids) + 1) if ids else "1"


def get(table, where=None):
    """Return the rows of `table` as a list of dicts, optionally filtered.

    `where` is an equality filter, e.g. {"status": "open"}.
    """
    client = _get_client()
    if client is not None:
        rows = client.table(table).select("*").execute().data
    else:
        rows = _load_demo_store().get(table, [])
    if where:
        rows = [row for row in rows if _matches(row, where)]
    return rows


def insert(table, row):
    """Insert one row (dict) into `table`. Returns the row that was stored."""
    row = dict(row)
    client = _get_client()
    if client is not None:
        return client.table(table).insert(row).execute().data[0]

    store = _load_demo_store()
    rows = store.setdefault(table, [])
    if table in ID_TABLES and not row.get("id"):
        row["id"] = _next_id(rows)
    rows.append(row)
    return row


def update(table, where, values):
    """Set `values` on every row of `table` matching `where`. Returns the changed rows."""
    client = _get_client()
    if client is not None:
        query = client.table(table).update(values)
        for key, value in where.items():
            query = query.eq(key, value)
        return query.execute().data

    changed = []
    for row in _load_demo_store().get(table, []):
        if _matches(row, where):
            row.update(values)
            changed.append(row)
    return changed


def delete(table, where):
    """Remove every row of `table` matching `where` (never the whole table)."""
    if not where:
        raise ValueError("delete() needs a filter.")
    client = _get_client()
    if client is not None:
        query = client.table(table).delete()
        for key, value in where.items():
            query = query.eq(key, value)
        query.execute()
        return

    rows = _load_demo_store().get(table, [])
    rows[:] = [row for row in rows if not _matches(row, where)]
