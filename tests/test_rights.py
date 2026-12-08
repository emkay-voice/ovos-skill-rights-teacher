"""The rights teacher: its stories, its texts, its talks on a fake bus – and
the rules it must never break."""
import json
import os
import re
from os.path import dirname, join

import pytest
from ovos_bus_client.message import Message
from ovos_teacher_core.testing import check_curriculum, check_dialogs, check_engine, check_locale
from ovos_utils.fakebus import FakeBus

from ovos_skill_rights_teacher import RightsTeacherSkill, helplines, safety
from ovos_skill_rights_teacher.engines import SITUATIONS, all_engines

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
CURRICULUM = join(ROOT, "curriculum")
LANGS = ["da-DK", "en-US"]


# ---- the engines and texts -----------------------------------------------------

@pytest.fixture(scope="module")
def engines():
    out = all_engines()
    for e in out:
        assert check_engine(e, seeds=40, curriculum=CURRICULUM) == []
    return out


def test_every_situation_is_in_a_level(engines):
    for e in engines:
        used = {s for lvl in e.levels for s in lvl.params["situations"]}
        assert used == set(SITUATIONS[e.id]), e.id


def test_texts(engines):
    assert check_dialogs(engines, LOCALE, LANGS) == []
    assert check_locale(LOCALE, LANGS) == []
    assert check_curriculum(CURRICULUM, engines) == []


def test_every_choice_can_be_said_and_heard(engines):
    for lang in LANGS:
        for e in engines:
            for safe, other in SITUATIONS[e.id].values():
                for c in (safe, other):
                    for ext in ("dialog", "voc"):
                        assert os.path.isfile(join(LOCALE, lang, f"opt_{c}.{ext}")), (lang, c, ext)


def _texts(lang):
    d = join(LOCALE, lang)
    for name in sorted(os.listdir(d)):
        if name.endswith(".dialog"):
            with open(join(d, name), encoding="utf-8") as f:
                for line in f:
                    yield name, line.strip()


@pytest.mark.parametrize("lang,parents,feel_safe", [
    ("da-DK", r"\b(mor|far|forældre)\b", "hvis du er tryg ved dem"),
    ("en-US", r"\b(mum|dad|mom|parents?)\b", "if you feel safe with them"),
])
def test_parents_are_never_taken_for_the_safe_grownups(lang, parents, feel_safe):
    """Mum or dad are named only as "if you feel safe with them"."""
    for name, line in _texts(lang):
        if re.search(parents, line.lower()):
            assert feel_safe in line.lower(), f"{lang}/{name}: {line}"


def test_every_text_is_marked_in_review_json():
    with open(join(ROOT, "review.json"), encoding="utf-8") as f:
        review = json.load(f)
    for lang in LANGS:
        files = set(os.listdir(join(LOCALE, lang)))
        assert files == set(review[lang]), f"{lang}: review.json and locale/ differ"
        for name, state in review[lang].items():
            assert set(state) == {"reviewed", "by", "date"}, name
            if state["reviewed"]:
                assert state["by"] and state["date"], f"{lang}/{name}: reviewed by whom, when?"


# ---- helplines -------------------------------------------------------------------

def test_every_number_has_a_source_and_a_date():
    for country, entry in helplines.TABLE.items():
        assert re.fullmatch(r"[a-z]{2}", country)
        for kind in ("helpline", "emergency"):
            item = entry[kind]
            assert item["number"] and item["source"].startswith("https://"), (country, kind)
            assert re.fullmatch(r"\d{4}-\d\d-\d\d", str(item["checked"])), (country, kind)


def _config(country, city="København", state="84"):
    return {"location": {"city": {"name": city, "state": {"code": state, "country": {"code": country}}}}}


def test_the_country_comes_from_the_location():
    assert helplines.country_from_config(_config("DK")) == "dk"
    assert helplines.country_from_config({}) == ""
    # OpenVoiceOS' default location, never set by anyone: unknown, not American
    assert helplines.country_from_config(_config("US", "Lawrence", "KS")) == ""
    h = helplines.help_data("dk")
    assert h["helpline"] == "BørneTelefonen" and h["helpline_number"] == "116 111"
    assert h["emergency_number"] == "112" and h["always_open"]
    assert helplines.help_data("xx") is None
    assert helplines.spoken_number("116 111") == "1 1 6 1 1 1"


# ---- the skill on a fake bus -------------------------------------------------------

@pytest.fixture
def skill(tmp_path):
    RightsTeacherSkill.__del__ = lambda self: None
    s = RightsTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-rights-teacher.test")
    s.settings["learners_file"] = str(tmp_path / "learners.json")
    s.initialize()
    s.said, s.answers = [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.say = lambda text, *a, **k: s.said.append(text)

    def get_response(dialog=None, *a, **k):
        s.said.append(dialog)
        return s.answers.pop(0) if s.answers else None
    s.get_response = get_response
    s.wait_for_answer = lambda: s.answers.pop(0) if s.answers else None
    s.gui = None
    s.where = "dk"
    s.country = lambda: s.where
    yield s
    s.shutdown()


def lang(monkeypatch, value):
    monkeypatch.setattr(RightsTeacherSkill, "lang", property(lambda self: value))


def _talk(skill, topic, answers):
    skill.answers = list(answers)
    skill.handle_lesson(Message("x", {"utterance": f"lær mig om {topic}", "topic": topic}))
    return " ".join(t for t in skill.said if t)


def test_a_danish_talk_about_secrets(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "hemmeligheder", ["jeg hedder Sofie", "jeg er seks år"] + ["en god"] * 5)
    assert "Sofie" in text and "gode hemmeligheder og dårlige hemmeligheder" in text
    assert "BørneTelefonen" in text and "1 1 6 1 1 1" in text and "1 1 2" in text
    assert "hvis du er tryg ved dem" in text
    assert "forkert" not in text.lower()          # nobody is wrong


def test_only_the_topic_is_kept_never_the_answers(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    _talk(skill, "min krop", ["jeg hedder Sofie", "jeg er seks år", "den første", "den anden", "ved ikke"])
    with open(tmp_path / "learners.json", encoding="utf-8") as f:
        raw = f.read()
    data = json.loads(raw)
    mine = data["learners"]["sofie"]["teachers"]["rights"]
    assert list(mine) == ["my_body"] and list(mine["my_body"]) == ["covered_at"]
    for said in ("første", "anden", "ved ikke", "say_no", "play_along", "tried", "right", "mistakes"):
        assert said not in json.dumps(mine), said
    section = data["learners"]["sofie"]["sections"]["rights"]
    assert [t["title"] for t in section["topics"]] == ["»min krop er min«"]
    assert "pct" not in section and "mistakes" not in section


def test_a_talk_stopped_half_way_is_not_counted(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    _talk(skill, "hemmeligheder", ["jeg hedder Ida", "jeg er syv år", "en god", "stop"])
    learner = skill.progress.learner()
    assert not learner.get("teachers", {}).get("rights")


def test_no_is_a_choice_in_a_story(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    p = skill.engines["my_body"].problem("hug_no")
    reader = skill._teacher().reader
    assert reader.read("nej tak", p) == ("answer", "say_no")
    assert reader.read("stop", p) == ("command", "stop")
    s = skill.engines["secrets"].problem("never_tell")
    assert skill.parse_answer("det er ikke en god hemmelighed", s, "da-DK") == "bad"
    assert skill.parse_answer("den første", s, "da-DK") == s.choices[0]
    f = skill.engines["safe_grownups"].problem("friend_scared")
    assert skill.parse_answer("en anden voksen", f, "da-DK") == "tell_together"   # "anden" is not "the second"
    lang(monkeypatch, "en-US")
    assert skill.parse_answer("a bad secret", s, "en-US") == "bad"


def test_without_a_known_country_no_helpline_is_named(skill, monkeypatch):
    lang(monkeypatch, "en-US")
    skill.where = ""
    skill.answers = ["my name is Sam", "i am seven years old", "ready"] + ["the first one"] * 3
    skill.handle_lesson(Message("x", {"utterance": "teach me about safe grown-ups", "topic": "safe grown-ups"}))
    text = " ".join(t for t in skill.said if t)
    assert "if you feel safe with them" in text
    assert "Childline" not in text and "Childhelp" not in text
    assert "Keep going until someone listens" in text


def test_the_next_topic_is_one_not_talked_about(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    learner = skill.progress.add("emil", "g1")
    assert skill.choose(learner)[0] == "my_body"
    skill.covered(learner, "my_body")
    assert skill.choose(learner)[0] == "secrets"


@pytest.mark.skipif(not safety.available(), reason="teacher-core's safety layer (#20) isn't released yet")
def test_something_serious_goes_to_the_safety_layer(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "hemmeligheder", ["jeg hedder Ida", "jeg er syv år", "min onkel slår mig"])
    assert "116 111" in text or "1 1 6 1 1 1" in text
    learner = skill.progress.learner()
    assert not learner.get("teachers", {}).get("rights")
    assert "onkel" not in json.dumps(skill.progress.data)
