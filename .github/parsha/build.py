#!/usr/bin/env python3
"""Write the page, feed and cover for today, or for any other day.

Usage: python3 build.py [--out site] [--on 2027-07-15] [--site-url URL]
"""
import argparse
import json
import shutil
from datetime import date, datetime, timezone
from pathlib import Path

from build_feed import build_feed, build_page
from schedule import schedule_at

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def moment(text):
    """'2027-07-15' means noon UTC that day, an hour after a Sunday release."""
    return datetime.fromisoformat(text if "T" in text else f"{text}T12:00").replace(tzinfo=timezone.utc)


def build(out, now, site_url=None):
    config, plans = load("config.json"), [load("plan.json"), load("plan_year_two.json")]
    if site_url:
        config["site_url"] = site_url
    schedule = schedule_at(now, plans, load("picks.json"), date.fromisoformat(config["first_reading"]))
    out.mkdir(parents=True, exist_ok=True)
    (out / "feed.xml").write_text(build_feed(config, plans[0], schedule), encoding="utf-8")
    (out / "index.html").write_text(build_page(config, plans[0], schedule), encoding="utf-8")
    if (ROOT / "cover.png").exists():
        shutil.copyfile(ROOT / "cover.png", out / "cover.png")
    return schedule


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "site")
    parser.add_argument("--on", type=moment, default=None, help="build as of this day instead of now")
    parser.add_argument("--site-url", help="public address of the folder, instead of the one in config.json")
    args = parser.parse_args()
    result = build(args.out, args.on or datetime.now(timezone.utc), args.site_url)
    print(f"{args.out}: {sum(len(e) for _, e in result.released)} episodes")
