#!/usr/bin/env python3
"""Scrape https://killedbygoogle.com/ into a CSV.

Columns: Name, Start date, End date, Type
Entries that do not show both a start and an end date on the page
(e.g. products only "scheduled to be killed", like ChromeOS) are skipped.

Usage:
    python3 scrape_killedbygoogle.py [output.csv]
"""
import csv
import sys
import urllib.request
from html.parser import HTMLParser

URL = "https://killedbygoogle.com/"


class GraveyardParser(HTMLParser):
    """Collects one record per <li> card: name (h2 text), <time> dates, type badge."""

    def __init__(self):
        super().__init__()
        self.items = []
        self._card = None      # current card being parsed
        self._li_depth = 0     # nesting depth of <li> inside the card
        self._in_h2 = False
        self._in_badge = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "li":
            if self._card is None:
                self._card = {"name": "", "dates": [], "type": ""}
                self._li_depth = 1
            else:
                self._li_depth += 1
            return
        if self._card is None:
            return
        if tag == "h2":
            self._in_h2 = True
        elif tag == "time" and attrs.get("datetime"):
            self._card["dates"].append(attrs["datetime"])
        elif tag == "span" and "bg-badge-bg" in (attrs.get("class") or ""):
            self._in_badge = True

    def handle_endtag(self, tag):
        if self._card is None:
            return
        if tag == "h2":
            self._in_h2 = False
        elif tag == "span":
            self._in_badge = False
        elif tag == "li":
            self._li_depth -= 1
            if self._li_depth == 0:
                if self._card["name"].strip():
                    self.items.append(self._card)
                self._card = None

    def handle_data(self, data):
        if self._card is None:
            return
        if self._in_h2:
            self._card["name"] += data
        elif self._in_badge:
            self._card["type"] += data


def fetch(url=URL):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (kbg-stats scraper)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "killedbygoogle.csv"

    parser = GraveyardParser()
    parser.feed(fetch())

    rows, skipped = [], []
    for item in parser.items:
        name = " ".join(item["name"].split())
        if len(item["dates"]) != 2:  # no start/end range shown (e.g. scheduled kills)
            skipped.append(name)
            continue
        start, end = item["dates"]
        rows.append([name, start, end, item["type"].strip().capitalize()])

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Start date", "End date", "Type"])
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {out_path}")
    if skipped:
        print(f"Skipped {len(skipped)} without a start/end date: {', '.join(skipped)}")


if __name__ == "__main__":
    main()
