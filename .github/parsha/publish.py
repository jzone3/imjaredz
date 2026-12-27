#!/usr/bin/env python3
"""Copy this week's files, already written by prebuild.py, into the public folder. Needs only Python.

Usage: python3 publish.py weeks parshot    # copy only
       python3 publish.py --live           # in a checkout of jzone3/imjaredz: copy, push to gh-pages, wait for the live site
Fails without touching the public folder when no week covers today.
"""
import shutil
import subprocess
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

FILES = ("index.html", "feed.xml")
RELEASE_HOUR = 11  # UTC, as in schedule.py
BRANCH = "gh-pages"
LIVE = "https://imjaredz.com/parshot/"
WAIT = 15 * 60  # seconds for GitHub Pages to serve a push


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


def copy_week(weeks, public):
    week = week_for(weeks, release_day())
    if not week:
        sys.exit(f"{weeks} has nothing for today")
    for name in FILES:
        shutil.copyfile(week / name, public / name)
    print(f"{public}: week of {week.name}")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


def fetch(url):
    # The query string gets past the CDN's ten minute cache.
    request = urllib.request.Request(f"{url}?{time.time_ns()}", headers={"Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read()
    except OSError:
        return None


def wait_for_live(public, pause=15):
    """True once the live site serves exactly the files in the public folder."""
    deadline = time.monotonic() + WAIT
    while True:
        stale = [name for name in FILES if fetch(LIVE + name) != (public / name).read_bytes()]
        if not stale:
            return True
        if time.monotonic() >= deadline:
            print(f"still not live after {WAIT} seconds: {', '.join(stale)}", file=sys.stderr)
            return False
        time.sleep(pause)


def go_live(repo):
    """Publish this week from a checkout of the site: commit to gh-pages only when something changed, then check the live site."""
    public = repo / "parshot"
    if git(repo, "status", "--porcelain"):
        sys.exit(f"{repo} has uncommitted changes")
    git(repo, "fetch", "origin", BRANCH)
    git(repo, "checkout", "--detach", f"origin/{BRANCH}")
    copy_week(repo / ".github" / "parsha" / "weeks", public)
    git(repo, "add", "parshot")
    if git(repo, "status", "--porcelain"):
        git(repo, "commit", "-m", "Weekly parsha: update page and feed")
        git(repo, "push", "origin", f"HEAD:{BRANCH}")
        print(f"pushed {git(repo, 'rev-parse', '--short', 'HEAD')} to {BRANCH}")
    else:
        print(f"{BRANCH} already has this week")
    if not wait_for_live(public):
        sys.exit(1)
    print(f"live: {LIVE} and {LIVE}feed.xml match")


if __name__ == "__main__":
    if sys.argv[1:] == ["--live"]:
        go_live(Path(__file__).resolve().parents[2])
    else:
        copy_week(*map(Path, sys.argv[1:3]))
