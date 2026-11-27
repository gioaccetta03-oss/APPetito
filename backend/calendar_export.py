# -*- coding: utf-8 -*-
"""A minimal .ics calendar file for a meal or a pick-up. Pure function.

Times are written as "floating" local times (no time zone), matching how the
app stores them.
"""
from datetime import datetime

_FORMAT = "%Y%m%dT%H%M%S"


def _escape(text):
    return (str(text).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace("\r", "").replace("\n", "\\n"))


def build_ics(uid, title, start, end, location="", description="", now=None):
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//appetito//EN",
        "BEGIN:VEVENT",
        f"UID:{_escape(uid)}@appetito",
        f"DTSTAMP:{(now or datetime.now()).strftime(_FORMAT)}",
        f"DTSTART:{start.strftime(_FORMAT)}",
        f"DTEND:{end.strftime(_FORMAT)}",
        f"SUMMARY:{_escape(title)}",
    ]
    if location:
        lines.append(f"LOCATION:{_escape(location)}")
    if description:
        lines.append(f"DESCRIPTION:{_escape(description)}")
    lines += ["END:VEVENT", "END:VCALENDAR", ""]
    return "\r\n".join(lines)
