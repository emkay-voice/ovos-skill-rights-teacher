"""Who a child can call: the helpline and emergency number of the country the
assistant stands in.

The numbers are teacher-core's (helplines.json, each line with its source and
the date it was checked) – the same the safety layer uses, so a talk and the
safety layer never give a child two different numbers. The country comes from
the location in mycroft.conf, never from the language.

OpenVoiceOS' default location is Lawrence, Kansas. On a device nobody has set
a location on, that would give a Danish child an American helpline, so that
location counts as unknown here: no helpline, a grown-up the child feels safe
with, and the emergency number teacher-core uses when it doesn't know the
country.
"""
from os.path import dirname, join
from typing import List, Optional

import yaml
from ovos_teacher_core.safety import country_of, line_for

with open(join(dirname(__file__), "facts.yaml"), encoding="utf-8") as _f:
    FACTS = yaml.safe_load(_f)


def facts(country_code: Optional[str], topic: str) -> List[str]:
    """The dialogs that say a topic's facts for a country ([] when the table
    doesn't know the country, or the topic has none there)."""
    entry = FACTS["countries"].get((country_code or "").upper()) or {}
    return [f["say"] for f in entry.get(topic) or []]


def grown_up_help(country_code: Optional[str]) -> dict:
    """For grown-ups: the advice line and what to do in the country, and the
    emergency number. {"emergency_number": …} only, for a country the table
    doesn't know."""
    _, emergency = line_for(country_code, "hurt")
    data = {"emergency_number": emergency}
    entry = (FACTS["countries"].get((country_code or "").upper()) or {}).get("grown_ups")
    if entry:
        data.update(say=entry["say"], advice_line=entry["line"]["name"], advice_number=entry["line"]["number"])
    return data


def is_ovos_default(location: Optional[dict]) -> bool:
    try:
        city = location["city"]
        return city["name"] == "Lawrence" and city["state"]["code"] == "KS"
    except (KeyError, TypeError):
        return False


def country(location: Optional[dict]) -> Optional[str]:
    """"DK" from the location – None when there is none, or when it is
    OpenVoiceOS' default that nobody chose."""
    return None if is_ovos_default(location) else country_of(location)


def help_data(country_code: Optional[str]) -> dict:
    """The fields the help dialogs are filled with: always the emergency
    number, and the children's helpline when the country has one."""
    line, emergency = line_for(country_code, "hurt")
    data = {"emergency_number": emergency}
    if line:
        data.update(helpline=line["name"], helpline_number=line["number"],
                    always_open=line.get("hours") == "24/7")
    return data
