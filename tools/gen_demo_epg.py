"""Regenerates demo/epg.xml: a repeating, made-up schedule for the fictional demo channels, from
yesterday to DAYS days ahead, so the demo playlist always shows a current guide. Run daily by
.github/workflows/demo-epg.yml. Deterministic per date, so unchanged days produce identical output."""
import datetime as dt
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

BASE = "https://maslarski-max.github.io/maxtv-player/demo"
DAYS = 8
CHANNELS = {
    "max-news": ("Max News HD", ["Morning Briefing", "World Today", "Business Hour", "Weather and Traffic", "Tech Review", "Evening News"]),
    "max-sport": ("Max Sport HD", ["Match Day Live", "Goals of the Week", "Sports Center", "Basketball Night", "Tennis Highlights"]),
    "max-sport2": ("Max Sport 2", ["Motor Weekend", "Sports Center", "Tennis Highlights", "Goals of the Week", "Basketball Night"]),
    "max-movies": ("Max Movies HD", ["Film Premiere", "Prime Movie", "Action Night", "Late Movie"]),
    "max-cinema": ("Max Cinema", ["Classic Cinema", "Late Movie", "Film Premiere", "Action Night"]),
    "max-kids": ("Max Kids", ["Cartoon Morning", "Story Time", "Fun Science", "Animal Friends", "Kids Movie"]),
    "max-toons": ("Max Toons", ["Cartoon Morning", "Puzzle Club", "Kids Movie", "Story Time"]),
    "max-music": ("Max Music", ["Music Videos", "Live Concert", "Acoustic Session", "Top 20 Countdown"]),
    "max-hits": ("Max Hits", ["Retro Hits", "Dance Mix", "Top 20 Countdown", "Music Videos"]),
    "nature-hd": ("Nature HD", ["Ocean Life", "Mountains", "Forest Secrets", "Wild Planet"]),
    "planet-docs": ("Planet Docs", ["Into Space", "Ancient Worlds", "Wild Planet", "Travel Diaries"]),
    "max-life": ("Max Life", ["Cooking Show", "Talk Show", "Quiz Night", "Home Makeover", "Lifestyle", "Comedy Hour", "Travel Diaries"]),
}
LENGTHS = [30, 60, 60, 90, 120]


def fmt(t: dt.datetime) -> str:
    return t.strftime("%Y%m%d%H%M%S +0000")


def day_schedule(channel: str, titles: list[str], day: dt.date):
    rnd = random.Random(f"{channel}-{day.isoformat()}")
    t = dt.datetime.combine(day, dt.time(), dt.timezone.utc)
    end = t + dt.timedelta(days=1)
    while t < end:
        stop = min(t + dt.timedelta(minutes=rnd.choice(LENGTHS)), end)
        yield t, stop, rnd.choice(titles)
        t = stop


def build(today: dt.date) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<tv generator-info-name="MaxTV demo">']
    for cid, (name, _) in CHANNELS.items():
        out.append(f'  <channel id={quoteattr(cid)}><display-name>{escape(name)}</display-name>'
                   f'<icon src={quoteattr(f"{BASE}/logos/{cid}.png")}/></channel>')
    for cid, (name, titles) in CHANNELS.items():
        for offset in range(-1, DAYS):
            for start, stop, title in day_schedule(cid, titles, today + dt.timedelta(days=offset)):
                out.append(f'  <programme start="{fmt(start)}" stop="{fmt(stop)}" channel={quoteattr(cid)}>'
                           f'<title>{escape(title)}</title><desc>{escape(f"{title} on {name}. Demo programme guide.")}</desc></programme>')
    out.append("</tv>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "demo/epg.xml")
    target.write_text(build(dt.datetime.now(dt.timezone.utc).date()), encoding="utf-8")
