"""A talk: how the rights teacher goes through one topic.

Not teacher-core's lesson. A lesson counts right and wrong answers, moves
the child up and down levels and keeps it all in the learner's progress –
which a parent can see. Here nothing a child says or chooses may be kept, and
nobody is "wrong". So a talk is short and calm:

1. what the topic is about, in a few sentences;
2. a few small stories – "what would you do?" – where the child chooses and
   the teacher says kindly why the safe choice is the good one, whatever was
   chosen;
3. who you can tell: a grown-up you feel safe with, and the helpline of the
   country the assistant stands in.

When the talk has been through all of it, the topic counts as talked about.
That is the only thing kept (``covered``). "Stop", "say it again" and "I
don't know" work as in every teacher.

The talk never asks about the child's own life. If a child says something
serious anyway, teacher-core's safety layer takes over: every answer goes
through ``ask``, which listens for it, and the talk stops there – not
counted, no goodbye, nothing kept.
"""
from typing import Callable, List, Optional

from ovos_teacher_core.lesson import Session, Teacher

class Talk(Session):
    """One topic. ``learner`` is None for the grown-ups' topics (level 4):
    nobody is asked their name, and nothing at all is kept.

    ``help_data`` – the children's helpline and emergency number (where.help_data);
    ``facts`` – the dialogs that say the topic's facts for the country (where.facts);
    ``grown_ups`` – for level 4, the country's advice line (where.grown_up_help)."""

    def __init__(self, teacher: Teacher, learner: Optional[dict], engine_id: str, help_data: Optional[dict],
                 covered: Callable[[dict, str], None], facts: Optional[List[str]] = None,
                 grown_ups: Optional[dict] = None, seed: Optional[int] = None):
        super().__init__(teacher, seed)
        self.learner = learner
        self.engine = teacher.engines[engine_id]
        self.help = help_data
        self.covered = covered
        self.facts = facts or []
        self.grown_ups = grown_ups
        self.finished_talk = False

    # ---- helpers --------------------------------------------------------
    def _topic(self):
        return self.r.line("topic_" + self.engine.id)

    def _numbered(self, prefix: str):
        """Say prefix_1, prefix_2 … as long as they exist."""
        n = 1
        while self.r.has(f"{prefix}_{n}"):
            self.say(f"{prefix}_{n}")
            n += 1

    def _situations(self):
        level = self.engine.levels[0]
        names = list(self.engine.resolve(level)["situations"])
        self.rng.shuffle(names)
        return [self.engine.problem(name, self.rng) for name in names]

    # ---- the talk ---------------------------------------------------------
    def _run(self):
        eid = self.engine.id
        self.board.clear(self._topic())
        if self.learner:
            self.say("talk_start", {"topic": self._topic(), "name": self.learner["name"]})
        else:
            self.say("talk_start_adult", {"topic": self._topic()})
        self._numbered(f"talk_{eid}")
        for key in self.facts:                  # what holds in this country
            self.say(key)
        if not self.facts and self.r.has(f"facts_none_{eid}"):
            self.say(f"facts_none_{eid}")       # a country we don't know: "it differs"
        if self.r.has(f"pause_{eid}"):
            # a moment to think (the hand with five grown-ups): whatever is
            # said back – "ready", names – is fine, and kept nowhere
            self.board.clear(self._topic(), {"kind": "hand"})
            yield from self.ask(self.r.pair(f"pause_{eid}"))
            self.board.clear(self._topic())
            self.say("pause_thanks")
        own = f"stories_intro_{eid}"           # "say whether it's true or false" …
        self.say(own if self.r.has(own) else "stories_intro" if self.learner else "stories_intro_adult")
        for n, p in enumerate(self._situations()):
            if n:
                self.say("next_story")
            yield from self.story(p)
        self._numbered(f"close_{eid}")
        if self.learner:
            self.say("safe_grownup")
            self.say_help()
        else:
            self.say_grown_up_help()
        self.finished_talk = True

    def story(self, p):
        """One small story: the child chooses, the teacher explains."""
        self.last_problem, self.display = p, p.display
        self.board.clear(self._topic())
        line, hinted = self.question(p), False
        while True:
            kind, value = yield from self.ask(line, p)
            if kind == "command" and value == "hint" and not hinted:
                self.say(p.hints[0].key, p.hints[0].data)
                line, hinted = self.r.pair("ask_again"), True
                continue
            break
        if kind == "answer" and value == p.answer:
            self.say("chose_safe")
        elif kind == "answer" and value in p.choices:
            self.say("chose_other")
        else:                                   # "I don't know", or not understood
            self.say("chose_unsure")
        self.steps(p)

    def say_help(self):
        h = self.help or {}
        if "helpline" not in h:
            self.say("help_no_line")
        else:
            # the helpline's name, and its number big on the screen
            self.board.clear(self._topic(), {"kind": "number", "name": h["helpline"], "number": h["helpline_number"]})
            self.say("help_line", h)
            if h.get("always_open"):
                self.say("help_always")
        if h.get("emergency_number"):
            self.say("help_emergency", h)

    def say_grown_up_help(self):
        g = self.grown_ups or {}
        if g.get("advice_number"):
            self.board.clear(self._topic(), {"kind": "number", "name": g["advice_line"], "number": g["advice_number"]})
        self.say(g["say"], g) if g.get("say") else self.say("grownups_unknown")
        if g.get("emergency_number"):
            self.say("grownups_emergency", g)

    def _finish(self, stopped=False):
        if self.done:
            return
        self.done = True
        if not self.learner:
            self.say("talk_bye_adult")
            return
        if self.finished_talk:
            self.covered(self.learner, self.engine.id)
        self.say("talk_bye", {"name": self.learner["name"]})
