"""The rights teacher: children's rights, told to children.

Level 1, "my body is mine" (about 4–8 years): your body is yours and you may
say no, also to grown-ups; good and bad secrets; and the grown-ups you feel
safe with. Built on ovos-teacher-core, which brings the learners, the
listening, the screen and the shared words. This skill brings the topic and
its own way of going through it (talk.py): short calm talks with small
"what would you do?" stories, nobody is ever "wrong", and nothing the child
says or chooses is kept.

Three rules hold everywhere:

* **The safe grown-ups are the ones the child feels safe with.** The teacher
  never takes for granted that they are the parents: "a grown-up you feel
  safe with – a teacher, a pedagogue, someone in your family, or your mum or
  dad if you feel safe with them".
* **Only which topics were talked about is kept** – never an answer, a
  choice, or how many were "right". It is what a parent sees.
* **Help is the country's.** The helpline and emergency number come from
  the location in mycroft.conf, and from teacher-core's table – the same the
  safety layer uses (where.py).

When a child tells something serious, teacher-core's safety layer takes over:
every question in a talk goes through it. Every text here is marked as not yet reviewed by people
who work with children (review.json), and the skill doesn't go in the Emkay
store before they have been.
"""
import re
import time
from os.path import dirname, isfile, join

from ovos_teacher_core import report
from ovos_teacher_core.engine import CHOICE
from ovos_teacher_core.safety import said_number
from ovos_teacher_core.skill import TeacherSkill, default_parse
from ovos_teacher_core.speech import AnswerReader, Renderer
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

from . import board, where
from .engines import ADULT_TOPICS, CHILD_TOPICS, LEVEL, all_engines, level_for
from .talk import Talk

FIRST, SECOND = "first", "second"


class RightsReader(AnswerReader):
    """In a story the child's own words come first: "nej" is a choice here
    ("say no"), not a no to a question – only "stop" is a command before it.
    Asked with no story (the moment to think of five grown-ups), whatever is
    said back is fine, and goes nowhere."""

    def read(self, utterance, problem=None):
        if problem is None:
            if self.command(utterance) == "stop":
                return "command", "stop"
            return "answer", None
        if problem is not None and problem.kind == CHOICE:
            if self.command(utterance) == "stop":
                return "command", "stop"
            value = self.parse_answer(utterance, problem, self.lang) if self.parse_answer else None
            if value is not None:
                return "answer", value
        return super().read(utterance, problem)


class RightsTeacherSkill(TeacherSkill):
    teacher_id = "rights"

    @classproperty
    def runtime_requirements(self):
        # everything happens on the device: no network needed at any time
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    @property
    def curriculum_dir(self):
        return join(dirname(__file__), "curriculum")

    def make_engines(self):
        return all_engines()

    # ---- where the assistant is ---------------------------------------------
    def country(self):
        """"DK" from mycroft.conf's location, or None (where.py)."""
        try:
            return where.country(self.location)
        except Exception:  # noqa: BLE001 – no location: no helpline, the default emergency number
            return None

    # ---- how values are said, written and heard -------------------------------
    def _words(self, lang) -> Renderer:
        if not hasattr(self, "_renderers"):
            self._renderers = {}
        if lang not in self._renderers:
            self._renderers[lang] = Renderer(lang, [join(self.res_dir, "locale")])
        return self._renderers[lang]

    def say_value(self, value, field, lang):
        if field in ("first", "second", "answer") and isinstance(value, str):
            words = self._words(lang)
            return words.line("opt_" + value) if words.has("opt_" + value) else None
        if field in ("helpline_number", "emergency_number", "advice_number"):
            return said_number(str(value))
        return None

    def write_value(self, value, field, lang):
        if field in ("helpline_number", "emergency_number", "advice_number"):
            return str(value)           # written as the helpline writes it: 116 111
        return None

    def draw_board(self, b):
        # the hand of five safe grown-ups, and the helpline's number big (board.py)
        return board.svg(b)

    def _teacher(self, lang=None):
        t = super()._teacher(lang)
        lang = lang or self.lang
        t.reader = RightsReader(lang, self.parse_answer, [join(self.res_dir, "locale")])
        return t

    def _phrases(self, name: str, lang: str) -> list:
        """The phrases of ``name``.voc – and for a choice also the way the
        teacher says it, so a child who repeats it word for word is heard."""
        phrases = list(self.voc_list(name, lang) or [])
        if name.startswith("opt_"):
            path = join(self.res_dir, "locale", lang, f"{name}.dialog")
            if isfile(path):
                with open(path, encoding="utf-8") as f:
                    phrases += [line.strip() for line in f if line.strip()]
        return phrases

    def _said(self, utterance: str, name: str, lang: str) -> int:
        """How long the longest phrase of ``name`` in ``utterance`` is (0: none)."""
        words = re.sub(r"[^\w\s]", " ", (utterance or "").lower()).split()
        text = f" {' '.join(words)} "
        best = 0
        for phrase in self._phrases(name, lang):
            phrase = " ".join(re.sub(r"[^\w\s]", " ", phrase.lower()).split())
            if phrase and f" {phrase} " in text:
                best = max(best, len(phrase))
        return best

    def parse_answer(self, utterance, problem, lang):
        """One of the story's two choices: by its own words ("sige nej",
        "en dårlig"), or as the first or the second one. The longest phrase
        wins, so "ikke en god" is bad, not good."""
        if problem is None or problem.kind != CHOICE:
            return default_parse(utterance, problem, lang)
        found = sorted(((self._said(utterance, "opt_" + c, lang), c) for c in problem.choices), reverse=True)
        if found[0][0] and found[0][0] != found[1][0]:
            return found[0][1]
        first, second = self._said(utterance, FIRST, lang), self._said(utterance, SECOND, lang)
        if bool(first) != bool(second):
            return problem.choices[0] if first else problem.choices[1]
        return None

    # ---- the talks -------------------------------------------------------------
    def covered(self, learner: dict, topic: str):
        """The one thing kept: that ``topic`` was talked about, and when."""
        learner.setdefault("teachers", {}).setdefault(self.teacher_id, {})[topic] = \
            {"covered_at": int(time.time())}
        self.progress.save()

    def _covered(self, learner: dict) -> dict:
        return (learner or {}).get("teachers", {}).get(self.teacher_id, {})

    def choose(self, learner: dict):
        """No topic asked for: the first topic of the learner's level not talked
        about yet, else the first of the level."""
        done = self._covered(learner)
        mine = [t for t in CHILD_TOPICS if LEVEL[t] == level_for(learner.get("grade"))]
        left = [t for t in mine if t not in done]
        return (left or mine)[0], None, "lesson"

    def _talk(self, message):
        topic = message.data.get("topic") or ""
        eid = self.topic_in(topic) if topic else None
        eid = eid or self.topic_in(message.data.get("utterance", ""))
        if topic and not eid:
            self._say("topic_unknown", {"topics": self._topics()})
            return
        self.start_talk(eid)

    def start_talk(self, eid=None):
        """A talk about ``eid`` – or, for a child, the next topic of their level."""
        country = self.country()
        if eid in ADULT_TOPICS:
            # for grown-ups: nobody is asked their name, nothing is kept
            self.run(Talk(self._teacher(), None, eid, None, self.covered,
                          facts=where.facts(country, eid), grown_ups=where.grown_up_help(country)))
            return
        learner = self._learner()
        if not learner:
            return
        eid = eid or self.choose(learner)[0]
        self.run(Talk(self._teacher(), learner, eid, where.help_data(country), self.covered,
                      facts=where.facts(country, eid)))

    def handle_lesson(self, message):
        self._talk(message)

    def handle_explain(self, message):
        self._talk(message)

    # ---- what a parent sees: only the topics talked about ------------------------
    def section(self, learner) -> dict:
        r = self._teacher().renderer
        done = self._covered(learner)
        topics = [{"title": r.line(f"topic_{t}"), "step": 1, "steps": 1, "full": True,
                   "last_seen": done[t].get("covered_at")} for t in CHILD_TOPICS if t in done]
        return {"teacher": self.teacher_id, "title": r.line("subject"), "made": int(time.time()),
                "grade": learner.get("grade"), "topics": topics}

    def handle_progress(self, message):
        learner = self._learner(ask=False)
        if not learner:
            self._say("progress_nobody")
            return
        r = self._teacher().renderer
        done = [r.line(f"topic_{t}") for t in CHILD_TOPICS if t in self._covered(learner)]
        if not done:
            self._say("progress_none", {"name": learner["name"]})
            return
        self._say("progress_talked", {"name": learner["name"], "topics": r.join(done)})

    def handle_panel_learners(self, message):
        r = self._teacher().renderer
        rows = []
        for name in self.progress.names():
            ln = self.progress.learner(name)
            done = [r.line(f"topic_{t}") for t in CHILD_TOPICS if t in self._covered(ln)]
            rows.append({"name": ln["name"], "grade": r.line(f'grade_{ln["grade"]}'),
                         "topics": ", ".join(done), "totals": ""})
        self.bus.emit(message.response({"items": rows}))

    def handle_panel_report(self, message):
        # one PDF: the same section the staff room shows – the topics talked about
        import base64
        r = self._teacher().renderer
        name = (message.data or {}).get("name")
        names = [name] if name else self.progress.names()
        learners = [ln for ln in (self.progress.learner(n) for n in names) if ln]
        # a copy with this teacher's section only – the staff room has the others
        data = report.staffroom_pdf([{**ln, "sections": {self.teacher_id: self.section(ln)}}
                                     for ln in learners], r)
        file = "-".join(x for x in (r.line("subject"), learners[0]["name"] if name and learners else "") if x)
        self.bus.emit(message.response({"pdf": base64.b64encode(data).decode("ascii"), "file": file or "report"}))

    # ---- questions asked of the whole assistant (OVOS common query) -----------------
    #: question -> the topic offered afterwards. "Hvad er Børnekonventionen?",
    #: "må min lærer tage min telefon?" – a short answer that says where it holds,
    #: then "shall we talk about it?". Anything that sounds like a child who
    #: isn't safe is teacher-core's safety layer's, before any of this.
    QUESTIONS = {"what_are_rights": "my_rights", "what_is_convention": "convention_works",
                 "teacher_phone": "adults_may", "adults_hit": "adults_may",
                 "what_is_bullying": "bullying", "bad_secret": "secrets"}

    def answer_question(self, utterance):
        if not self.settings.get("answer_questions", True):
            return None
        best, size = None, 0
        for qid in self.QUESTIONS:
            n = self._said(utterance, f"qa_{qid}", self.lang)
            if n > size:
                best, size = qid, n
        if not best:
            return None
        r = self._teacher().renderer
        eid = self.QUESTIONS[best]
        return {"answer": r.line(f"qa_{best}"), "conf": 0.85, "offer": "qa_offer_talk",
                "offer_data": {"topic": r.line(f"topic_{eid}")}, "engine": eid}

    def after_answer(self, data):
        """Yes to "shall we talk about it?": a talk about that topic."""
        if data.get("engine") in self.engines:
            self.start_talk(data["engine"])
