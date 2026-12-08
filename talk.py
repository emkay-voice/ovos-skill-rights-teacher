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
serious anyway, teacher-core's safety layer takes over (teacher-core #20).
"""
from typing import Callable, Optional

from ovos_teacher_core.lesson import Session, Teacher

#: the topics that end with "who can you tell" and the helpline
WITH_HELP = {"my_body", "secrets", "safe_grownups"}


class Talk(Session):
    def __init__(self, teacher: Teacher, learner: dict, engine_id: str, help_data: Optional[dict],
                 covered: Callable[[dict, str], None], seed: Optional[int] = None):
        super().__init__(teacher, seed)
        self.learner = learner
        self.engine = teacher.engines[engine_id]
        self.help = help_data
        self.covered = covered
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
        self.say("talk_start", {"topic": self._topic(), "name": self.learner["name"]})
        self._numbered(f"talk_{eid}")
        if self.r.has(f"pause_{eid}"):
            # a moment to think (the hand with five grown-ups)
            if (yield from self.pause(self.r.pair(f"pause_{eid}"))) == "stop":
                return
            self.say("pause_thanks")
        self.say("stories_intro")
        for n, p in enumerate(self._situations()):
            if n:
                self.say("next_story")
            yield from self.story(p)
        self._numbered(f"close_{eid}")
        if eid in WITH_HELP:
            self.say("safe_grownup")
            self.say_help()
        self.finished_talk = True

    def pause(self, line):
        """Say ``line`` and wait for the child to be ready. Whatever is said
        back – "ready", names, or nothing at all – is not listened to and kept
        nowhere; only "stop" ends the talk."""
        self._emit(line)
        heard = yield
        return "stop" if heard and self.t.reader.command(heard) == "stop" else None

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
        h = self.help
        if not h or "helpline" not in h:
            self.say("help_no_line")
        else:
            self.say("help_line", h)
            if h.get("always_open"):
                self.say("help_always")
            if h.get("free") and h.get("anonymous"):
                self.say("help_free_anonymous")
            elif h.get("free"):
                self.say("help_free")
        if h and h.get("emergency_number"):
            self.say("help_emergency", h)

    def _finish(self, stopped=False):
        if self.done:
            return
        self.done = True
        if self.finished_talk:
            self.covered(self.learner, self.engine.id)
        self.say("talk_bye", {"name": self.learner["name"]})
