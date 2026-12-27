"""Which recordings belong to which week, from plan.json and the Hebrew calendar.

Follows the reading schedule outside Israel. A reading is a Shabbat, or Simchat Torah,
when the last portion of the Torah is read.
"""
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache

from pyluach import hebrewcal, parshios
from pyluach.dates import GregorianDate

RELEASE_TIME = time(11, tzinfo=timezone.utc)
SATURDAY = 5
VEZOT_HABERACHAH = 53
HOLIDAY_NAMES = {
    "Rosh Hashana": "Rosh Hashanah",
    "Succos": "Sukkot",
    "Shmini Atzeres": "Shemini Atzeret",
    "Simchas Torah": "Simchat Torah",
    "Shavuos": "Shavuot",
}


@dataclass(frozen=True)
class Reading:
    day: date
    portions: tuple  # indexes into plan.json, two in a double week, none on a holiday Shabbat
    holiday: str = ""
    hebrew: str = ""
    hebrew_date: str = ""

    @property
    def release(self):
        """The Sunday before. Simchat Torah's comes a week earlier, in Sukkot, clear of Bereshit's."""
        days = self.day.isoweekday() % 7 or 7
        if self.portions == (VEZOT_HABERACHAH,) and days < 7:
            days += 7
        return datetime.combine(self.day - timedelta(days=days), RELEASE_TIME)

    def name(self, plan):
        return "-".join(plan[i]["parsha"] for i in self.portions) or self.holiday


@lru_cache(maxsize=None)
def reading_on(day):
    """The reading on `day`, or None on a day without one."""
    greg = GregorianDate(day.year, day.month, day.day)
    holiday = hebrewcal.holiday(greg) or ""
    simchat_torah = holiday == "Simchas Torah"
    if day.weekday() != SATURDAY and not simchat_torah:
        return None
    portions = (VEZOT_HABERACHAH,) if simchat_torah else tuple(parshios.getparsha(greg) or ())
    hebrew = "־".join(parshios.PARSHIOS_HEBREW[i] for i in portions) or hebrewcal.holiday(greg, hebrew=True)
    heb = greg.to_heb()
    return Reading(
        day=day,
        portions=portions,
        holiday="" if portions and not simchat_torah else HOLIDAY_NAMES.get(holiday, holiday),
        hebrew=hebrew,
        hebrew_date=f"{heb.day} {heb.month_name().replace('Teves', 'Tevet')} {heb.year}",
    )


def readings_from(day):
    """Every reading on or after `day`, in order, without end."""
    while True:
        reading = reading_on(day)
        if reading:
            yield reading
        day += timedelta(days=1)


def episodes_for(reading, plan, swaps=()):
    """The week's episodes in reading order. Entries in picks.json for that date replace the plan's."""
    day = reading.day.isoformat()
    chosen = [s for s in swaps if s["shabbat"] == day] or [plan[i] for i in reading.portions]
    episodes = []
    for part, pick in enumerate(chosen, 1):
        guid = f"parsha-pick-{day}"
        if len(chosen) > 1:
            guid += "-" + re.sub(r"[^a-z]+", "-", pick["parsha"].lower().replace("'", ""))
        if pick.get("revision"):
            guid += f"-r{pick['revision']}"
        episodes.append({
            **pick,
            "shabbat": day,
            "guid": guid,
            "part": part,
            "parts": len(chosen),
            # Podcast apps list newest first, so the first half of a double week is the newest.
            "published": reading.release - timedelta(minutes=part - 1),
        })
    return episodes


@dataclass(frozen=True)
class Schedule:
    released: list  # (reading, episodes) already out, newest first
    current: Reading  # the next reading, today's included
    current_is_out: bool
    upcoming: list  # (reading, episodes) not out yet, soonest first


def schedule_at(now, plans, swaps, first_reading, upcoming=6):
    """Each time a portion comes around it takes the next of `plans`, then starts over."""
    released, later, current, times_read = [], [], None, Counter()
    for reading in readings_from(first_reading):
        turn = max((times_read[i] for i in reading.portions), default=0)
        times_read.update(reading.portions)
        episodes = episodes_for(reading, plans[turn % len(plans)], swaps)
        out = reading.release <= now
        if out and episodes:
            released.insert(0, (reading, episodes))
        if not current and reading.day >= now.astimezone(timezone.utc).date():
            current, current_is_out = reading, bool(out and episodes)
        if not out:
            later.append((reading, episodes))
        if current and len(later) >= upcoming:
            return Schedule(released, current, current_is_out, later)
