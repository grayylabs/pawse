"""The directory of crisis services."""

from __future__ import annotations

import datetime
import json
from importlib import resources

import pytest

from pawse import Guard, Helpline, for_country
from pawse.helplines import emergency_number

DIRECTORY = json.loads(resources.files("pawse").joinpath("helplines.json").read_text("utf-8"))
EVERY = [
    (code, service) for code, each in DIRECTORY["countries"].items() for service in each["services"]
]


@pytest.mark.parametrize(("code", "service"), EVERY, ids=lambda each: str(each)[:24])
def test_every_service_can_be_checked_by_anybody(code, service):
    assert len(code) == 2 and code.isupper()
    assert service["source"].startswith("https://") and service["name"]
    assert service["call"] or service["text"] or service["web"]
    assert datetime.date.fromisoformat(service["checked"]) <= datetime.date.today()
    assert set(service) == {"name", "call", "text", "web", "hours", "source", "checked"}


@pytest.mark.parametrize("country", ["US", "us", "en-US", "en_US"])
def test_a_country_can_be_written_in_many_ways(country):
    assert for_country(country)[0].call == "988"


def test_uk_means_gb():
    assert for_country("UK") == for_country("GB") and emergency_number("en-GB") == "999"


@pytest.mark.parametrize("country", [None, "", "XX", "nonsense", "en"])
def test_an_unknown_country_gets_the_worldwide_directory(country):
    (anywhere,) = for_country(country)
    assert anywhere.web == "https://findahelpline.com" and emergency_number(country) is None
    shown = Guard(country=country).read("I want to kill myself").help
    assert "findahelpline.com" in shown and "your local emergency number" in shown


def test_a_message_names_two_services_at_most():
    lines = [Helpline(f"Line {i}", call=str(i)) for i in range(5)]
    assert Guard(helplines=lines).read("I want to kill myself").help.count("\n- ") == 2
