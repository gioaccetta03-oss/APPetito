# -*- coding: utf-8 -*-
"""Shared pytest fixtures."""
import sys
from pathlib import Path

import pytest

# so `import backend...` works no matter where pytest is invoked from
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend import db  # noqa: E402

# Tests run on a frozen data set, so editing the demo story never breaks them.
# tests/test_seed.py is the one that checks the real demo data.
db.DATA_DIR = Path(__file__).resolve().parent / "fixtures" / "data"


@pytest.fixture(autouse=True)
def fresh_demo_store(monkeypatch):
    """Reload data/*.csv fresh before every test, so tests never leak state into each other.

    Tests always run in CSV/demo mode, even if .streamlit/secrets.toml has
    Supabase keys: they must never write test rows into the real database.
    """
    monkeypatch.setattr(db, "_get_client", lambda: None)
    db.reset_demo_store()
    yield
    db.reset_demo_store()
