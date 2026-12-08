"""Where a child can get help: the helpline and emergency number of the
country the assistant stands in.

The country comes from the location in mycroft.conf – never from the
language: Danish is spoken outside Denmark too. The numbers are in
helplines.yaml, each with its source and the date it was checked.

OpenVoiceOS' default location is Lawrence, Kansas. A device nobody has set a
location on would then give an American number to a Danish child, so that
location counts as unknown: the teacher points to a grown-up the child feels
safe with instead of to a wrong number.
"""
from os.path import dirname, join
from typing import Optional

import yaml

with open(join(dirname(__file__), "helplines.yaml"), encoding="utf-8") as f:
    TABLE = yaml.safe_load(f)


def _is_ovos_default(location: dict) -> bool:
    try:
        city = location["city"]
        return city["name"] == "Lawrence" and city["state"]["code"] == "KS"
    except (KeyError, TypeError):
        return False


def country_from_config(config) -> str:
    """The country code from mycroft.conf's location, lower case – "" when
    there is none, or when it is OpenVoiceOS' default that nobody set."""
    try:
        location = config["location"]
        code = location["city"]["state"]["country"]["code"]
    except (KeyError, TypeError):
        return ""
    if _is_ovos_default(location):
        return ""
    return str(code or "").strip().lower()


def for_country(country: str) -> dict:
    """{"helpline": {...} or None, "emergency": {...} or None} for a country."""
    entry = TABLE.get((country or "").lower()) or {}
    return {"helpline": entry.get("helpline"), "emergency": entry.get("emergency")}


def spoken_number(number: str) -> str:
    """A phone number said digit by digit, as helplines say their own
    numbers ("1 1 6 1 1 1") – a voice would read "116" as a hundred and
    sixteen."""
    return " ".join(ch for ch in number if ch.isdigit())


def help_data(country: str) -> Optional[dict]:
    """The fields the help dialogs are filled with, or None when the table
    doesn't know the country."""
    found = for_country(country)
    line, sos = found["helpline"], found["emergency"]
    if not line and not sos:
        return None
    data = {}
    if line:
        data.update(helpline=line["name"], helpline_number=line["number"],
                    always_open=line.get("hours") == "always",
                    free=bool(line.get("free")), anonymous=bool(line.get("anonymous")))
    if sos:
        data["emergency_number"] = sos["number"]
    return data
