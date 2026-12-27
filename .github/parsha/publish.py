#!/usr/bin/env python3
"""Copy this week's files, already written by prebuild.py, into the public folder. Needs only Python.

Usage: python3 publish.py weeks parshot
Fails without touching the public folder when no week covers today.
"""
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

FILES = ("index.html", "feed.xml")
RELEASE_HOUR = 11  # UTC, as in schedule.py


def release_day(now=None):
    """Today, or yesterday before the release hour."""
    return ((now or datetime.now(timezone.utc)) - timedelta(hours=RELEASE_HOUR)).date()


def week_for(weeks, day):
    started = [d for d in weeks.iterdir() if d.name <= day.isoformat()] if weeks.is_dir() else []
    week = max(started, default=None)
    # The page changes every Sunday, so an older folder means the prepared weeks have run out.
    if not week or day - date.fromisoformat(week.name) >= timedelta(days=7):
        return None
    return week


if __name__ == "__main__":
    weeks, public = map(Path, sys.argv[1:3])
    week = week_for(weeks, release_day())
    if not week:
        sys.exit(f"{weeks} has nothing for today")
    for name in FILES:
        shutil.copyfile(week / name, public / name)
    print(f"{public}: week of {week.name}")
