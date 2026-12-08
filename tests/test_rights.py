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

from ovos_skill_rights_teacher import RightsTeacherSkill, where
from ovos_skill_rights_teacher.engines import SITUATIONS, all_engines

ROOT = dirname(dirname(__file__))
LOCALE = join(ROOT, "locale")
CURRICULUM = join(ROOT, "curriculum")
LANGS = sorted(os.listdir(LOCALE))   # all 14 – Danish and English by hand, the rest from tools/translations/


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


# Per language: words for mum, dad or parents, the word in "feel safe", and the
# "if you feel safe with them" that has to follow them.
PARENTS = {
    "da-DK": (r"\b(mor|far|forældre)\b", "tryg", "hvis du er tryg ved dem"),
    "en-US": (r"\b(mum|dad|mom|parents?)\b", "feel safe", "if you feel safe with them"),
    "ca-ES": (r"\b(mare|pare|pares)\b", "segur", "si et sents segur amb ells"),
    "de-DE": (r"\b(mama|papa|eltern)\b", "sicher fühlst", "wenn du dich bei ihnen sicher fühlst"),
    "es-ES": (r"\b(mamá|papá|padres)\b", "seguro", "si te sientes seguro con ellos"),
    "eu-ES": (r"\b(ama|aita|guraso)", "seguru", "haiekin seguru sentitzen bazara"),
    "fr-FR": (r"\b(maman|papa|parents)\b", "en sécurité", "si tu te sens en sécurité avec eux"),
    "gl-ES": (r"\b(nai|pai|pais)\b", "seguro", "se te sentes seguro con eles"),
    "it-IT": (r"\b(mamma|papà|genitori)\b", "al sicuro", "se con loro ti senti al sicuro"),
    "nb-NO": (r"\b(mamma|pappa|foreldre)\b", "trygg", "hvis du er trygg på dem"),
    "nl-NL": (r"\b(mama|papa|ouders)\b", "veilig", "als je je bij hen veilig voelt"),
    "pt-BR": (r"\b(mãe|pai|pais)\b", "seguro", "se você se sente seguro com eles"),
    "pt-PT": (r"\b(mãe|pai|pais)\b", "seguro", "se te sentires seguro com eles"),
    "sv-SE": (r"\b(mamma|pappa|föräldrar)\b", "trygg", "om du känner dig trygg med dem"),
}


def test_every_language_has_the_parents_rule():
    assert set(PARENTS) == set(LANGS)


@pytest.mark.parametrize("lang", sorted(PARENTS))
def test_parents_are_never_taken_for_the_safe_grownups(lang):
    """Where the safe grown-ups are named, mum or dad come only "if you feel
    safe with them" (a story may still be about parents who divorce)."""
    parents, safe, feel_safe = PARENTS[lang]
    named = 0
    for name, line in _texts(lang):
        if re.search(parents, line.lower()) and safe in line.lower():
            assert feel_safe in line.lower(), f"{lang}/{name}: {line}"
            named += 1
    assert named >= 2, f"{lang}: the safe grown-ups are never named with mum or dad"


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


# ---- where help is ----------------------------------------------------------------

def _location(country, city="København", state="84"):
    return {"city": {"name": city, "state": {"code": state, "country": {"code": country}}}}


def test_the_country_comes_from_the_location():
    assert where.country(_location("DK")) == "DK"
    assert where.country({}) is None
    # OpenVoiceOS' default location, never set by anyone: unknown, not American
    assert where.country(_location("US", "Lawrence", "KS")) is None
    h = where.help_data("DK")
    assert h["helpline"] == "BørneTelefonen" and h["helpline_number"] == "116 111"
    assert h["emergency_number"] == "112" and h["always_open"]
    assert where.help_data(None) == {"emergency_number": "112"}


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
    yield s
    s.shutdown()


def lang(monkeypatch, value, country="DK"):
    monkeypatch.setattr(RightsTeacherSkill, "lang", property(lambda self: value))
    monkeypatch.setattr(RightsTeacherSkill, "location",
                        property(lambda self: _location(country) if country else {}))


def _talk(skill, topic, answers):
    skill.answers = list(answers)
    skill.handle_lesson(Message("x", {"utterance": f"lær mig om {topic}", "topic": topic}))
    return " ".join(t for t in skill.said if t)


def test_a_danish_talk_about_secrets(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "hemmeligheder", ["jeg hedder Sofie", "jeg er seks år"] + ["en god"] * 5)
    assert "Sofie" in text and "gode hemmeligheder og dårlige hemmeligheder" in text
    assert "BørneTelefonen" in text and "1 1 6, 1 1 1" in text and "1 1 2" in text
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


@pytest.mark.parametrize("lang_", LANGS)
def test_every_choice_said_back_is_heard_in_every_language(skill, monkeypatch, lang_):
    """Saying a choice the way the teacher says it must pick that choice."""
    lang(monkeypatch, lang_)
    for eid, situations in SITUATIONS.items():
        for sid in situations:
            p = skill.engines[eid].problem(sid)
            for c in p.choices:
                with open(join(LOCALE, lang_, f"opt_{c}.dialog"), encoding="utf-8") as f:
                    said = f.readline().strip().lower()
                said = said.replace("»", "").replace("«", "")
                assert skill.parse_answer(said, p, lang_) == c, (lang_, eid, sid, said)


def test_without_a_known_country_no_helpline_is_named(skill, monkeypatch):
    lang(monkeypatch, "en-US", country=None)
    skill.answers = ["my name is Sam", "i am seven years old", "ready"] + ["the first one"] * 3
    skill.handle_lesson(Message("x", {"utterance": "teach me about safe grown-ups", "topic": "safe grown-ups"}))
    text = " ".join(t for t in skill.said if t)
    assert "if you feel safe with them" in text
    assert "Childline" not in text and "Childhelp" not in text
    assert "Keep going until someone listens" in text and "call 1 1 2" in text


def test_the_next_topic_is_one_not_talked_about(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    learner = skill.progress.add("emil", "g1")
    assert skill.choose(learner)[0] == "my_body"
    skill.covered(learner, "my_body")
    assert skill.choose(learner)[0] == "secrets"


def test_something_serious_goes_to_the_safety_layer(skill, monkeypatch, tmp_path):
    """In a story, and in the moment to think of five grown-ups: teacher-core
    takes over, the talk stops – not counted, no goodbye – and nothing is kept."""
    lang(monkeypatch, "da-DK")
    for topic, answers in (("hemmeligheder", ["jeg hedder Ida", "jeg er syv år", "min onkel slår mig"]),
                           ("trygge voksne", ["jeg er bange for at tage hjem"])):     # Ida is known now
        skill.said = []
        text = _talk(skill, topic, answers)
        assert "1 1 6, 1 1 1" in text and "Tak for snakken" not in text and "Tak, fordi du lyttede" not in text
        assert not skill.progress.learner().get("teachers", {}).get("rights")
        with open(tmp_path / "learners.json", encoding="utf-8") as f:
            raw = f.read()
        assert "onkel" not in raw and "bange" not in raw


# ---- levels 2, 3 and 4 ---------------------------------------------------------------

def test_the_grade_picks_the_level(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    assert skill.choose(skill.progress.add("ida", "k"))[0] == "my_body"
    assert skill.choose(skill.progress.add("emil", "g5"))[0] == "my_rights"
    assert skill.choose(skill.progress.add("mads", "g8"))[0] == "convention_works"


def test_a_level_3_talk_says_the_country_s_facts(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "unges rettigheder", ["jeg hedder Mads", "jeg går i 8. klasse"] + ["sandt"] * 4)
    assert "I Danmark kan man ikke straffes, før man er fyldt 15 år." in text
    assert "sandt eller falsk" in text.lower()
    lang(monkeypatch, "da-DK", country=None)
    skill.said = []
    text = _talk(skill, "unges rettigheder", ["sandt"] * 4)
    assert "I Danmark kan man ikke straffes" not in text and "en voksen, du er tryg ved, hjælpe dig med at finde ud af" in text


def test_the_grown_ups_topics_ask_no_name_and_keep_nothing(skill, monkeypatch, tmp_path):
    lang(monkeypatch, "da-DK")
    text = _talk(skill, "hvis et barn fortæller noget", ["den første", "den anden", "den første"])
    assert "Hvad hedder du" not in text and "Det her er til voksne" in text
    assert "underretning" in text and "ForældreTelefonen" in text and "3 5, 5 5, 5 5, 5 7" in text
    assert skill.progress.names() == []
    if (tmp_path / "learners.json").exists():          # teacher-core writes an empty file at start
        with open(tmp_path / "learners.json", encoding="utf-8") as f:
            assert json.load(f)["learners"] == {}


def test_every_country_fact_has_its_texts_and_a_source():
    for country, topics in where.FACTS["countries"].items():
        for topic, items in topics.items():
            items = [items] if topic == "grown_ups" else items
            for item in items:
                assert item["source"].startswith("https://"), (country, topic)
                assert re.fullmatch(r"\d{4}-\d\d-\d\d", str(item["checked"])), (country, topic)
                for lang_ in LANGS:
                    assert os.path.isfile(join(LOCALE, lang_, item["say"] + ".dialog")), (lang_, item["say"])


# ---- answers in the pipeline, and the screen --------------------------------------------

def test_questions_to_the_assistant_get_a_short_answer_and_an_offer(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    qa = skill.answer_question("hvad er børnekonventionen egentlig")
    assert qa["engine"] == "convention_works" and "1989" in qa["answer"] and qa["offer"] == "qa_offer_talk"
    assert skill.answer_question("må min lærer tage min telefon")["engine"] == "adults_may"
    assert skill.answer_question("hvad er klokken") is None
    lang(monkeypatch, "en-US")
    assert skill.answer_question("what is bullying")["engine"] == "bullying"


def test_the_screen_shows_the_hand_and_the_number(skill, monkeypatch):
    lang(monkeypatch, "da-DK")
    boards = []
    skill.show_board = lambda b: boards.append(b)
    _talk(skill, "trygge voksne", ["jeg hedder Ida", "jeg er seks år", "klar"] + ["den første"] * 3)
    kinds = [(b.get("drawing") or {}).get("kind") for b in boards if b]
    assert "hand" in kinds and "number" in kinds
    number = next(b for b in boards if (b.get("drawing") or {}).get("kind") == "number")
    picture = skill.draw_board(number)
    assert "116 111" in picture and "BørneTelefonen" in picture
