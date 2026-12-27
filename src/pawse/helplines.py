"""The crisis services Pawse can name, and nothing else: never ask an AI model for a number.

``helplines.json`` says where each detail was read and when. An app can use its own instead:
``Guard(helplines=[Helpline("Campus line", call="555 0100")])``.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from importlib import resources
from typing import Any

MOST = 2  # services in one message: more is too much to take in


@dataclass(frozen=True, slots=True)
class Helpline:
    """One service. ``checked`` is the day its details were last read at ``source``."""

    name: str
    call: str | None = None
    text: str | None = None
    web: str | None = None
    hours: str | None = None  # None: the source does not say
    source: str | None = None
    checked: str | None = None

    def __str__(self) -> str:
        if self.call and self.call == self.text:
            ways = [f"call or text {self.call}"]
        else:
            ways = [f"call {self.call}"] if self.call else []
            ways += [f"text {self.text}"] if self.text else []
        ways += [self.web] if self.web else []
        hours = f" ({self.hours})" if self.hours else ""
        return f"{self.name}: {', '.join(ways)}{hours}"


@cache
def _directory() -> dict[str, Any]:
    text = resources.files(__package__).joinpath("helplines.json").read_text("utf-8")
    directory: dict[str, Any] = json.loads(text)
    return directory


def _entry(country: str | None) -> dict[str, Any]:
    """``country`` as "US", "us" or in a locale, "en-US". An unknown one is no error."""

    code = (country or "").replace("_", "-").split("-")[-1].upper()
    entry: dict[str, Any] = _directory()["countries"].get({"UK": "GB"}.get(code, code), {})
    return entry


def for_country(country: str | None) -> tuple[Helpline, ...]:
    """The services of a country, best first. Without one: a directory for the whole world."""

    known = _entry(country).get("services", ())
    return tuple(Helpline(**each) for each in known) or (Helpline(**_directory()["anywhere"]),)


def emergency_number(country: str | None) -> str | None:
    number: str | None = (_entry(country).get("emergency") or {}).get("number")
    return number


def as_lines(helplines: Sequence[Helpline]) -> str:
    return "\n".join(f"- {each}" for each in helplines[:MOST])
