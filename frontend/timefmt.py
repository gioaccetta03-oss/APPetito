# -*- coding: utf-8 -*-
"""Friendly, translated times: "Tonight, 8 pm", "Pick up by 6 pm", "2 h ago"."""
from frontend.i18n import t


def clock(moment):
    """8 pm / 6:30 pm (24-hour in French and Italian)."""
    if t("clock_24h") == "yes":
        return f"{moment.hour}:{moment.minute:02d}"
    hour = moment.hour % 12 or 12
    minutes = f":{moment.minute:02d}" if moment.minute else ""
    return f"{hour}{minutes} {'am' if moment.hour < 12 else 'pm'}"


def day(moment, now):
    """Today / Tonight / Tomorrow / Yesterday / weekday / date."""
    delta = (moment.date() - now.date()).days
    if delta == 0:
        return t("tonight") if moment.hour >= 18 else t("today")
    if delta == 1:
        return t("tomorrow")
    if delta == -1:
        return t("yesterday")
    if -7 < delta < 7:
        return t("weekdays").split(",")[moment.weekday()]
    return f"{moment.day}/{moment.month:02d}"


def day_time(moment, now):
    return f"{day(moment, now)}, {clock(moment)}"


def pickup_by(deadline, now):
    """"Pick up by 6 pm" (with the day only when it isn't today)."""
    when = clock(deadline) if deadline.date() == now.date() else day_time(deadline, now)
    if when.startswith(t("tomorrow")):  # mid-sentence: no capital
        when = when[0].lower() + when[1:]
    return t("pickup_by", when=when)


def ago(moment, now):
    seconds = max((now - moment).total_seconds(), 0)
    if seconds < 3600:
        return t("ago_minutes", n=max(int(seconds // 60), 1))
    if seconds < 86400:
        return t("ago_hours", n=int(seconds // 3600))
    if (now.date() - moment.date()).days <= 1:
        return t("yesterday")
    return t("ago_days", n=(now.date() - moment.date()).days)


def short_ago(moment, now):
    """The Messages list's time column: "5 min", "1 h", "Yesterday", "Sun"."""
    if moment.date() >= now.date():
        seconds = max((now - moment).total_seconds(), 0)
        if seconds < 3600:
            return f"{max(int(seconds // 60), 1)} min"
        return f"{int(seconds // 3600)} h"
    days = (now.date() - moment.date()).days
    if days == 1:
        return t("yesterday")
    if days < 7:
        return t("weekdays").split(",")[moment.weekday()]
    return f"{moment.day}/{moment.month:02d}"
