"""Level 1's engines: short situations where the child chooses, and the
teacher explains.

Every situation is written by hand and read through before it is used –
none are made up on the fly. An engine knows only ids ("hug_no", "say_no");
the words are in ``locale/``. The answer is the safe choice. The other
choice is never called a mistake: the teacher says kindly why the safe one
is better (``why_<situation>``), whatever the child chose.

Nothing the child chooses is kept anywhere – only that a topic was talked
about (see the skill).
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

#: topic -> situation -> (the safe choice, the other choice)
SITUATIONS = {
    "my_body": {
        "hug_no": ("say_no", "must_hug"),
        "tickle_stop": ("tell", "say_nothing"),
        "private_parts": ("no_go_tell", "play_along"),
    },
    "secrets": {
        "surprise_gift": ("good", "bad"),
        "never_tell": ("bad", "good"),
        "surprise_party": ("good", "bad"),
        "scared_secret": ("bad", "good"),
        "touch_secret": ("bad", "good"),
    },
    "safe_grownups": {
        "not_listening": ("tell_another", "give_up"),
        "friend_scared": ("tell_together", "keep_it"),
        "my_fault": ("not_your_fault", "own_fault"),
    },
}

#: good or bad: the two choices are always said in this order
FIXED_ORDER = {"secrets"}


class Situations(Engine):
    """One topic's situations. ``id`` is the topic."""
    grade_from, grade_to = "p4", "g2"
    voice_fit = BOTH          # it works by voice; the screen writes it too
    levels = []               # from curriculum/levels/<topic>.yaml

    def __init__(self, topic: str):
        self.id = topic
        self.params = [Param("situations", "list", choices=list(SITUATIONS[topic]))]

    def make(self, params, rng):
        situation = rng.choice(params["situations"])
        return self.problem(situation, rng)

    def problem(self, situation: str, rng=None) -> Problem:
        safe, other = SITUATIONS[self.id][situation]
        choices = [safe, other]
        if self.id not in FIXED_ORDER and rng is not None and rng.random() < 0.5:
            choices.reverse()       # the safe choice is not always the first one
        return Problem(question=situation, answer=safe, kind=CHOICE, choices=choices,
                       data={"situation": situation, "first": choices[0], "second": choices[1],
                             "answer": safe},
                       display="",
                       steps=[Step("why_" + situation)],
                       hints=[Step("hint_" + self.id)])


TOPICS = list(SITUATIONS)


def all_engines():
    return [Situations(topic) for topic in TOPICS]
