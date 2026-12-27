"""Says which helplines need a person to look at them again.

    python tools/check_helplines.py            those not checked for 90 days
    python tools/check_helplines.py --online   also those whose number is gone from its source

It changes nothing. After reading the source yourself, correct the entry and set "checked".
"""

from __future__ import annotations

import datetime
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

DAYS = 90
FILE = Path(__file__).parents[1] / "src" / "pawse" / "helplines.json"


def page(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "helpline-check"})
    with urllib.request.urlopen(request, timeout=20) as response:
        text = response.read().decode("utf-8", "ignore")
    return re.sub(r"\D", "", html.unescape(re.sub(r"<[^>]+>", " ", text)))


def main() -> int:
    online, stale = "--online" in sys.argv, 0
    for code, country in json.loads(FILE.read_text("utf-8"))["countries"].items():
        entries = [*country["services"], *filter(None, [country["emergency"]])]
        for entry in entries:
            name = f"{code} {entry.get('name', 'emergency number')}"
            age = (datetime.date.today() - datetime.date.fromisoformat(entry["checked"])).days
            if age > DAYS:
                stale += 1
                print(f"{name}: last checked {age} days ago, {entry['source']}")
            if online:
                numbers = [entry.get(way) for way in ("call", "text", "number")]
                try:
                    digits = page(entry["source"])
                except OSError as error:
                    print(f"{name}: could not read {entry['source']} ({type(error).__name__})")
                    continue
                for number in filter(None, numbers):
                    if not all(
                        part in digits
                        for part in re.findall(r"\d[\d ]*", number)
                        and [re.sub(r"\D", "", each) for each in re.findall(r"\d[\d ]*", number)]
                    ):
                        stale += 1
                        print(f"{name}: {number} is not on {entry['source']}")
    print(f"{stale} to look at")
    return min(stale, 1)


if __name__ == "__main__":
    sys.exit(main())
