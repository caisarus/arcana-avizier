#!/usr/bin/env python3
"""Turn the public Luma calendar feed into events.json for arcanainn.ro/pages/calendar.

Usage: sync.py OUTPUT_FILE [FEED_FILE]
On any problem it exits with an error and leaves the existing file alone.
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

FEED = "https://api.lu.ma/ics/get?entity=calendar&id=cal-FQMOhC4ogiE3Slw"
TZ = ZoneInfo("Europe/Bucharest")
DAYS = ["Luni", "Marți", "Miercuri", "Joi", "Vineri", "Sâmbătă", "Duminică"]
MONTHS = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie",
          "august", "septembrie", "octombrie", "noiembrie", "decembrie"]
MAX_EVENTS = 20


def parse(ics, now):
    if "BEGIN:VCALENDAR" not in ics or "END:VCALENDAR" not in ics:
        raise ValueError("response is not a complete ICS feed")
    ics = re.sub(r"\n[ \t]", "", ics.replace("\r\n", "\n"))
    events = []
    for block in re.findall(r"^BEGIN:VEVENT\n(.*?)^END:VEVENT", ics, re.S | re.M):
        f = {}
        for line in block.splitlines():
            key, _, value = line.partition(":")
            f.setdefault(key.split(";")[0], value)
        if f.get("STATUS") == "CANCELLED" or not f.get("SUMMARY"):
            continue
        # An unknown date format should fail loudly, not drop events.
        start = datetime.strptime(f["DTSTART"], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        if start <= now:
            continue
        link = re.search(r"https://(?:luma\.com|lu\.ma)/[A-Za-z0-9_-]+", f.get("DESCRIPTION", ""))
        local = start.astimezone(TZ)
        events.append({
            "ts": int(start.timestamp()),
            "when": f"{DAYS[local.weekday()]}, {local.day} {MONTHS[local.month - 1]} · {local:%H:%M}",
            "title": re.sub(r"\\([,;\\])", r"\1", f["SUMMARY"]).strip(),
            "url": link.group(0) if link else "",
        })
    events.sort(key=lambda e: (e["ts"], e["title"]))
    return events[:MAX_EVENTS]


def main():
    out = sys.argv[1]
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding="utf-8") as fh:
            ics = fh.read()
    else:
        req = urllib.request.Request(FEED, headers={"User-Agent": "arcana-avizier"})
        with urllib.request.urlopen(req, timeout=30) as res:
            ics = res.read().decode("utf-8")
    events = parse(ics, datetime.now(timezone.utc))
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(events, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    os.replace(tmp, out)
    print(f"{len(events)} upcoming events")


if __name__ == "__main__":
    main()
