"""Write the teacher's guide – docs/guide/ – from the teacher itself.

    python tools/make_guide.py            # the Markdown and the screens
    python tools/make_guide.py --pdf      # and the PDF (needs weasyprint and markdown)

Every topic, its stories with the teacher's answer to each, a whole talk as
it is said, the curriculum map, the questions it answers and the source of
every fact are taken from the code, facts.yaml and the English texts, so the
guide says what the teacher really does. The chapters told in words – the
introduction, how a talk goes, and safety, review, privacy and languages –
are the hand-written files in docs/guide/ (00-…, 01-…, 20-…); this script
leaves those alone and writes the rest.

The talks are for an assistant in the UK (the helpline comes from the
location); the guide says so. Like every text in the teacher, none of it is
reviewed yet (issue #1).

It needs the skill and ovos-teacher-core installed (pip install -e ".[test]").
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
from os.path import dirname, join

import yaml
from ovos_teacher_core import curriculum as cur
from ovos_utils.fakebus import FakeBus

from ovos_skill_rights_teacher import RightsTeacherSkill, board, where
from ovos_skill_rights_teacher.engines import FIXED_ORDER, LEVEL, SITUATIONS

ROOT = dirname(dirname(os.path.abspath(__file__)))
sys.path.insert(0, join(ROOT, "tools"))
from transcript import transcript  # noqa: E402

GUIDE = join(ROOT, "docs", "guide")
PICS = join(GUIDE, "screens")
LANG, COUNTRY = "en-US", "GB"
LEVELS = {1: "Level 1 – \"My body is mine\" (about 4–8)", 2: "Level 2 – \"My rights\" (about 9–12)",
          3: "Level 3 – \"Rights in society\" (about 13–17)", 4: "Level 4 – for grown-ups"}
AGES = {1: "I am seven years old", 2: "I am ten years old", 3: "I am fourteen years old"}

RightsTeacherSkill.lang = property(lambda self: LANG)
RightsTeacherSkill.location = property(
    lambda self: {"city": {"name": "", "state": {"code": "", "country": {"code": COUNTRY}}}})
RightsTeacherSkill.__del__ = lambda self: None
SKILL = RightsTeacherSkill(bus=FakeBus(), skill_id="guide.rights")
SKILL.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
SKILL.initialize()
BY_ID = SKILL.engines
MAP = cur.load(join(ROOT, "curriculum"), list(BY_ID.values()))
R = SKILL._teacher().renderer
with open(join(ROOT, "facts.yaml"), encoding="utf-8") as f:
    FACTS = yaml.safe_load(f)


def line(key, data=None):
    try:
        return R.line(key, data or {})
    except KeyError:
        return None


def cap(text):
    """Capital first letter, also after an opening quote."""
    return re.sub(r"^(\W*)(\w)", lambda m: m.group(1) + m.group(2).upper(), text, count=1)


def write(path, text):
    os.makedirs(dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


def topics_of(level):
    return [t for t in SITUATIONS if LEVEL[t] == level]


def doc_of(e):
    doc = type(e).__doc__ or ""
    return re.sub(r"\s+", " ", doc.strip()).replace("``", "`")


def situation(eid, sid):
    """The story as it is said (choices in the fixed order where there is
    one), the teacher's own choice, and why."""
    safe, other = SITUATIONS[eid][sid]
    first, second = FIXED_ORDER.get(eid, [safe, other])
    asked = line(f"q_{sid}", {"first": line(f"opt_{first}"), "second": line(f"opt_{second}")})
    return asked, line(f"opt_{safe}"), line(f"step_why_{sid}")


def talk(eid):
    """A whole talk as it is said, in the UK: the child answers the first,
    the second and "I don't know" in turn."""
    level = LEVEL[eid]
    answers = [] if level == 4 else ["my name is Sam", AGES[level]]
    if eid == "safe_grownups":
        answers.append("ready")
    answers += ["the first one", "the second one", "i don't know"] * 3
    out = []
    for said in transcript(LANG, line(f"topic_{eid}").strip('"“”'), COUNTRY, answers):
        if said is None:
            continue
        if said.startswith("    > "):
            heard = said[6:]
            out.append(f"> *{'Grown-up' if level == 4 else 'Child'}:* {heard}  ")
        else:
            out.append(f"> **Emkay:** {said}  ")
    return out


def topic_page(eid, n):
    e = BY_ID[eid]
    out = [f"## {n}. {cap(line('topic_' + eid))}", "",
           f"Grades: {line('grade_' + e.grade_from)} – {line('grade_' + e.grade_to)}." if LEVEL[eid] < 4
           else "For grown-ups – nothing is kept, not even that the topic was talked about.", ""]
    out += ["**What the teacher says first:**", ""]
    i = 1
    while line(f"talk_{eid}_{i}"):
        out.append(f"> {line(f'talk_{eid}_{i}')}  ")
        i += 1
    out += ["", "**The stories** – the listener chooses, and the teacher explains, whatever was chosen. "
            "Nobody is ever wrong:", "", "| Story | The teacher's choice | Why |", "|---|---|---|"]
    for sid in SITUATIONS[eid]:
        asked, safe, why = situation(eid, sid)
        out.append(f"| {asked} | {safe} | {why} |")
    out += ["", f"**And to end:** {line(f'close_{eid}_1')}", "",
            "**A whole talk, as it goes** (in the UK – the helpline comes from the assistant's location):", "",
            *talk(eid), ""]
    return "\n".join(out)


def screens():
    os.makedirs(PICS, exist_ok=True)
    h = where.help_data(COUNTRY)
    shots = {"hand": {"drawing": {"kind": "hand"}, "current": line("pause_safe_grownups").split(".")[0] + "."},
             "number": {"drawing": {"kind": "number", "name": h["helpline"], "number": h["helpline_number"]},
                        "current": line("help_always")}}
    for name, b in shots.items():
        with open(join(PICS, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(board.svg(b))
    return ["screens/hand.svg", "screens/number.svg"]


def topics_page():
    out = ["# The topics", "", "Four levels, twelve topics. A child's grade picks the level; any topic can "
           "be asked for by name (\"tell me about secrets\"). The talks below are for an assistant in the UK.",
           ""]
    for level, title in LEVELS.items():
        out += [f"| {title} | Stories |", "|---|---|"]
        out += [f"| {line('topic_' + t)} | {len(SITUATIONS[t])} |" for t in topics_of(level)]
        out.append("")
    pics = screens()
    out += ["**On the screen**, while the child thinks of five grown-ups they feel safe with, and when the "
            "helpline is said:", "", " ".join(f"![]({p})" for p in pics), ""]
    n = 0
    for level, title in LEVELS.items():
        out += [f"# {title}", ""]
        for eid in topics_of(level):
            n += 1
            out += [topic_page(eid, n), ""]
    return "\n".join(out)


def map_page():
    out = ["# The curriculum map", "", "Our own reading of what children can learn about their rights, grade "
           "by grade, on teacher-core's one ladder for all countries – not a country's curriculum. The goals "
           "are talked about, never tested: the teacher keeps only which topics have been talked about. "
           "Level 4, for grown-ups, isn't on the ladder.", ""]
    for g, goals in MAP.goals.items():
        out += [f"## {cap(line('grade_' + g))}", ""]
        for goal in goals:
            out.append(f"- **{cap(line('topic_' + goal.id) or goal.id)}** – "
                       f"{len(SITUATIONS.get(goal.id, {}))} stories")
        out.append("")
    return "\n".join(out)


def questions_page():
    asked = []
    for qid in SKILL.QUESTIONS:    # the first way each question can be asked, as in the English texts
        with open(join(ROOT, "locale", LANG, f"qa_{qid}.voc"), encoding="utf-8") as f:
            asked.append(cap(f.readline().strip()) + "?")
    out = ["# Questions it answers", "", "Asked of the assistant at any time – not only in a talk – the rights "
           "teacher answers these before Wikipedia and the like, and then offers to talk about it. Parents can "
           "switch it off in the control panel (\"Answer questions\"). Anything that sounds like a child who is "
           "not safe goes to the safety layer instead (see chapter 7).", ""]
    for q in asked:
        a = SKILL.answer_question(q)
        if a:
            out.append(f"- \"{q}\" → \"{a['answer']}\" – then: *{line(a['offer'], a.get('offer_data'))}*")
    return "\n".join(out) + "\n"


def facts_page():
    out = ["# Facts and sources", "", "Everything the teacher states as a fact is in "
           "[facts.yaml](../../facts.yaml), with its source and the date it was checked against it. They are "
           "checked again before a release.", "", "## The statements on level 3", "",
           "| Statement | The teacher says | Source | Checked |", "|---|---|---|---|"]
    for sid, f in FACTS["general"].items():
        out.append(f"| {line(f'q_{sid}')} | {line(f'step_why_{sid}')} | {f['source']} | {f['checked']} |")
    out += ["", "## By country", "", "Level 3 tells the rules for young people in the assistant's own country, "
            "and level 4 where a grown-up can get advice. So far only for these countries; anywhere else the "
            "teacher says it differs from country to country, and that a grown-up the child feels safe with "
            "can help find out.", "", "| Country | The teacher says | Source | Checked |", "|---|---|---|---|"]
    for country, topics in FACTS["countries"].items():
        for topic, facts in topics.items():
            if topic == "grown_ups":
                said = line(facts["say"], {"advice_line": facts["line"]["name"],
                                           "advice_number": facts["line"]["number"]})
                out.append(f"| {country} | {said} | {facts['source']} | {facts['checked']} |")
                continue
            for f in facts:
                out.append(f"| {country} | {line(f['say'])} | {f['source']} | {f['checked']} |")
    out += ["", "## Helplines", "", "The children's helplines and emergency numbers are teacher-core's – the "
            "same the safety layer uses – each with its source there. With no location set, no helpline is "
            "named: only a grown-up the child feels safe with, and the emergency number.", "",
            "| Country | Helpline | Number | Emergency |", "|---|---|---|---|"]
    for c in ("DK", "SE", "NO", "DE", "NL", "FR", "ES", "IT", "PT", "BR", "GB", "US"):
        h = where.help_data(c)
        out.append(f"| {c} | {h.get('helpline', '–')} | {h.get('helpline_number', '–')} | "
                   f"{h.get('emergency_number', '–')} |")
    return "\n".join(out)


def index():
    hand = sorted(f for f in os.listdir(GUIDE) if re.match(r"(0\d|2\d)-.*\.md$", f))
    made = ["10-topics.md", "11-curriculum-map.md", "12-questions.md", "13-facts-and-sources.md"]
    titles = {}
    for f in hand + made:
        with open(join(GUIDE, f), encoding="utf-8") as fh:
            titles[f] = fh.readline().lstrip("# ").strip()
    out = ["# Emkay's rights teacher – a guide for teachers and parents", "",
           "> **Not reviewed** – none of the texts in the teacher, and so in this guide, have been read through "
           "by people who work with children yet, and twelve of the fourteen languages are machine translated. "
           "Until they have been, the teacher is an alpha: try it together with the child. See chapter 7 and "
           "[issue #1](https://github.com/emkay-voice/ovos-skill-rights-teacher/issues/1).", "",
           "**[Download the whole guide as a PDF](emkay-rights-teacher-guide.pdf)** – or read it here:", ""]
    out += [f"{n}. [{titles[f]}]({f})" for n, f in enumerate(sorted(titles), 1)]
    out += ["", "Most of this guide is made from the teacher itself by "
            "[`tools/make_guide.py`](../../tools/make_guide.py), so it says what the teacher really does. "
            "The chapters told in words are the hand-written files here."]
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
body { font-family: "Noto Sans", "DejaVu Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2430; }
h1 { font-size: 22pt; color: #0b5c8f; page-break-before: always; margin-top: 0; }
h1:first-of-type { page-break-before: avoid; }
h2 { font-size: 14pt; color: #0b5c8f; margin-top: 16pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8pt; margin: 6pt 0 12pt; }
th, td { border: 1px solid #d5dbe3; padding: 3pt 5pt; vertical-align: top; text-align: left; word-break: break-word; }
th { background: #eef3f8; }
blockquote { margin: 4pt 0; padding: 1pt 10pt; border-left: 3px solid #22a7f0; background: #f5f9fc; }
blockquote p { margin: 1pt 0; }
img { width: 48%; margin: 2pt 0.5%; border-radius: 6px; }
blockquote, tr, img { page-break-inside: avoid; }
"""


def build_pdf():
    import markdown
    from weasyprint import HTML
    files = [join(GUIDE, f) for f in sorted(os.listdir(GUIDE)) if re.match(r"\d\d-.*\.md$", f)]
    text = "\n\n".join(open(f, encoding="utf-8").read() for f in files)
    html = markdown.markdown(text, extensions=["tables"])
    out = join(GUIDE, "emkay-rights-teacher-guide.pdf")
    HTML(string=f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>",
         base_url=GUIDE).write_pdf(out)
    print("wrote", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pdf", action="store_true", help="also write the PDF")
    args = ap.parse_args()
    shutil.rmtree(PICS, ignore_errors=True)
    write(join(GUIDE, "10-topics.md"), topics_page())
    write(join(GUIDE, "11-curriculum-map.md"), map_page())
    write(join(GUIDE, "12-questions.md"), questions_page())
    write(join(GUIDE, "13-facts-and-sources.md"), facts_page())
    write(join(GUIDE, "README.md"), index())
    print("wrote", GUIDE)
    if args.pdf:
        build_pdf()
    SKILL.shutdown()
