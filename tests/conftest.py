# -*- coding: utf-8 -*-
"""Shared pytest fixtures."""
import sys
from pathlib import Path

import pytest

# so `import backend...` works no matter where pytest is invoked from
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend import db  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_demo_store():
    """Reload data/*.csv fresh before every test, so tests never leak state into each other."""
    db.reset_demo_store()
    yield
    db.reset_demo_store()
