"""Render a Schedule as the podcast feed and the landing page."""
import html
from email.utils import format_datetime
from pathlib import Path
from string import Template
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parent
ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM = "http://www.w3.org/2005/Atom"


def long_date(day):
    return f"{day:%B} {day.day}, {day.year}"


def day_name(reading):
    """'Shabbat', or 'Simchat Torah' for the one reading on another day."""
    return "Shabbat" if reading.day.weekday() == 5 else reading.holiday


def minutes(pick):
    return f"{round(pick['minutes'])} min"


def episode_title(episode):
    part = f" ({episode['part']} of {episode['parts']})" if episode["parts"] > 1 else ""
    return f"{episode['parsha']}{part}: {episode['title']}"


def episode_summary(episode, reading, plan):
    double = f"Parshat {reading.name(plan)}, a double portion. " if len(reading.portions) > 1 else ""
    return (
        f"{episode['speaker']}, {episode['source']}. About {round(episode['minutes'])} minutes. "
        f"{double}{day_name(reading)}, {long_date(reading.day)}. Original episode: {episode['link']}"
    )


def build_feed(config, plan, schedule):
    site = config["site_url"].rstrip("/")
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<rss version="2.0" xmlns:itunes="{ITUNES}" xmlns:atom="{ATOM}">',
        "<channel>",
        f"<title>{escape(config['title'])}</title>",
        f"<description>{escape(config['description'])}</description>",
        f"<language>{escape(config['language'])}</language>",
        f"<itunes:author>{escape(config['author'])}</itunes:author>",
        "<itunes:explicit>false</itunes:explicit>",
        '<itunes:category text="Religion &amp; Spirituality"><itunes:category text="Judaism"/></itunes:category>',
    ]
    if config.get("block_from_directories"):
        out.append("<itunes:block>yes</itunes:block>")
    out += [
        f"<link>{escape(site)}/</link>",
        f'<atom:link href={quoteattr(site + "/feed.xml")} rel="self" type="application/rss+xml"/>',
        f'<itunes:image href={quoteattr(site + "/cover.png")}/>',
    ]
    if schedule.released:
        out.append(f"<lastBuildDate>{format_datetime(schedule.released[0][1][0]['published'])}</lastBuildDate>")
    for reading, episodes in schedule.released:
        for episode in episodes:
            out += [
                "<item>",
                f"<title>{escape(episode_title(episode))}</title>",
                f"<description>{escape(episode_summary(episode, reading, plan))}</description>",
                f"<itunes:author>{escape(episode['speaker'])}</itunes:author>",
                f"<link>{escape(episode['link'])}</link>",
                f'<guid isPermaLink="false">{escape(episode["guid"])}</guid>',
                f"<pubDate>{format_datetime(episode['published'])}</pubDate>",
                f'<enclosure url={quoteattr(episode["audio"])} length="{int(episode.get("bytes") or 0)}"'
                f' type={quoteattr(episode.get("type", "audio/mpeg"))}/>',
                f"<itunes:duration>{round(episode['minutes'] * 60)}</itunes:duration>",
                "</item>",
            ]
    out += ["</channel>", "</rss>", ""]
    return "\n".join(out)


def escaped(episode):
    return {k: html.escape(str(v)) for k, v in episode.items()}


def player(episode):
    e = escaped(episode)
    part = f'{e["parsha"]} ({e["part"]} of {e["parts"]}): ' if episode["parts"] > 1 else ""
    return (
        f'<div class="episode"><p><strong>{part}{e["title"]}</strong><br>'
        f'<span class="faint">{e["speaker"]} &middot; {minutes(episode)} &middot; '
        f'<a href="{e["link"]}">original at {e["source"]}</a></span></p>'
        f'<audio controls preload="none" src="{e["audio"]}" aria-label="{e["title"]}"></audio></div>'
    )


def when(reading):
    return f"{day_name(reading)}, {long_date(reading.day)} &middot; {html.escape(reading.hebrew_date)}"


def notice(plan, schedule):
    """Why the newest episode is not this week's, on the days when it is not."""
    if schedule.current_is_out:
        return ""
    current = schedule.current
    following = next((r for r, episodes in schedule.upcoming if episodes), None)
    text = ""
    if not current.portions:
        text = f"{day_name(current)}, {long_date(current.day)} is {current.holiday}, so there is no weekly portion. "
    if following:
        release = following.release
        text += f"{following.name(plan)} arrives {release:%A}, {long_date(release)}."
    return f'<p class="notice">{html.escape(text)}</p>'


def build_page(config, plan, schedule):
    site = config["site_url"].rstrip("/")
    feed_url = f"{site}/feed.xml"
    hero = "<p>No episodes yet.</p>"
    if schedule.released:
        reading, episodes = schedule.released[0]
        double = " &middot; double portion" if len(reading.portions) > 1 else ""
        hero = (
            f'<h2>{"This week" if schedule.current_is_out else "Latest"}{double}</h2>'
            f'<h3>{html.escape(reading.name(plan))} <span class="faint" lang="he" dir="rtl">{reading.hebrew}</span></h3>'
            f'<p class="faint">{when(reading)}</p>{"".join(map(player, episodes))}'
        )
    rows = []
    for reading, episodes in schedule.upcoming:
        picks = "".join(
            f'<br>{html.escape(e["title"])} <span class="faint">&middot; {html.escape(e["speaker"])}, {minutes(e)}</span>'
            for e in episodes
        ) or '<br><span class="faint">Holiday reading, no episode</span>'
        rows.append(
            f'<li><strong>{html.escape(reading.name(plan))}</strong> '
            f'<time class="faint" datetime="{reading.day}">&middot; {reading.day:%b} {reading.day.day}</time>{picks}</li>'
        )
    earlier = "".join(
        f'<details><summary>{html.escape(reading.name(plan))} <span class="faint">&middot; {long_date(reading.day)}</span></summary>'
        f'{"".join(map(player, episodes))}</details>'
        for reading, episodes in schedule.released[1:]
    )
    return Template((ROOT / "page.html").read_text(encoding="utf-8")).substitute(
        title=html.escape(config["title"]),
        description=html.escape(config["description"]),
        feed_url=html.escape(feed_url),
        feed_bare=html.escape(feed_url.split("://", 1)[-1]),
        notice=notice(plan, schedule),
        hero=hero,
        upcoming="".join(rows),
        earlier=f"<h2>Earlier</h2>{earlier}" if earlier else "",
    )
