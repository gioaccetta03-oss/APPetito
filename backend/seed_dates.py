# -*- coding: utf-8 -*-
"""Relative dates for the demo data, so "tonight" is still tonight on demo day.

The demo CSVs may write a timestamp as:

    now-5m / now-2h          minutes or hours before the data is loaded
    day-1 19:30 / day+3 10:00   days before or after today
    next(13:30) 20:00        today, but TOMORROW if it is already 13:30 or later

The `next(...)` form exists because of the meal deadline rule: a host must
accept at least 6 hours before the meal. A 20:00 meal seeded as "tonight"
could no longer be accepted after 14:00, so from 13:30 it moves to tomorrow.

Any other value (including an ordinary timestamp) is returned unchanged.
Pure functions: no database, no Streamlit.
"""
import re
from datetime import datetime, time, timedelta

TS_FORMAT = "%Y-%m-%d %H:%M:%S"

_NOW = re.compile(r"^now-(\d+)([mh])$")
_DAY = re.compile(r"^day([+-]\d+) (\d{1,2}):(\d{2})$")
_NEXT = re.compile(r"^next\((\d{1,2}):(\d{2})\) (\d{1,2}):(\d{2})$")


def _at(day, hour, minute):
    return datetime.combine(day, time(int(hour), int(minute)))


def resolve(value, now):
    """The timestamp string a token stands for at `now`."""
    if not isinstance(value, str):
        return value

    match = _NOW.match(value)
    if match:
        amount, unit = int(match.group(1)), match.group(2)
        delta = timedelta(minutes=amount) if unit == "m" else timedelta(hours=amount)
        return (now - delta).strftime(TS_FORMAT)

    match = _DAY.match(value)
    if match:
        day = now.date() + timedelta(days=int(match.group(1)))
        return _at(day, match.group(2), match.group(3)).strftime(TS_FORMAT)

    match = _NEXT.match(value)
    if match:
        cutoff = _at(now.date(), match.group(1), match.group(2))
        day = now.date() if now < cutoff else now.date() + timedelta(days=1)
        return _at(day, match.group(3), match.group(4)).strftime(TS_FORMAT)

    return value


def resolve_row(row, now):
    """A copy of a CSV row with every date column resolved."""
    return {
        key: resolve(value, now) if str(key).endswith(("_at", "_start", "_end")) else value
        for key, value in row.items()
    }
