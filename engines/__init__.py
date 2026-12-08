"""The rights teacher's engines: short situations or statements where the
listener chooses, and the teacher explains.

Every situation is written by hand and read through before it is used –
none are made up on the fly. An engine knows only ids ("hug_no", "say_no");
the words are in ``locale/``. The answer is the safe or true choice. The
other choice is never called a mistake: the teacher says kindly why
(``why_<situation>``), whatever was chosen.

Four levels, as in the plan (claude/rights-teacher-plan.md):

1. "My body is mine" – about 4–8 years
2. "My rights" – about 9–12 years
3. "Rights in society" – about 13–17 years
4. For grown-ups – how to talk with children, and what to do if a child tells

Nothing a child chooses is kept anywhere – only that a topic was talked
about (see the skill). Level 4 keeps nothing at all.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, Engine, Param, Problem, Step

#: topic -> situation -> (the safe or true choice, the other choice)
SITUATIONS = {
    # ---- level 1: my body is mine ----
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
    # ---- level 2: my rights ----
    "my_rights": {
        "left_out_country": ("right_equal", "right_play"),
        "decided_without_asking": ("right_heard", "right_school"),
        "messages_read": ("right_privacy", "right_health"),
        "no_time_to_play": ("right_play", "right_heard"),
        "no_doctor": ("right_health", "right_privacy"),
        "not_in_school": ("right_school", "right_equal"),
    },
    "adults_may": {
        "phone_in_class": ("may", "may_not"),
        "hit_punishment": ("may_not", "may"),
        "diary": ("may_not", "may"),
        "bedtime": ("may", "may_not"),
        "photo_online": ("may_not", "may"),
    },
    "bullying": {
        "group_chat": ("screenshot_tell", "answer_back"),
        "always_alone": ("include_tell", "join_in"),
        "photo_shared": ("screenshot_tell", "hide_it"),
        "bullied_own_fault": ("not_your_fault", "own_fault"),
    },
    "getting_help": {
        "parents_fight": ("helpline", "emergency"),
        "friend_wont_wake": ("emergency", "helpline"),
        "fire": ("emergency", "helpline"),
        "bullied_nobody": ("helpline", "emergency"),
        "worried_friend": ("helpline", "emergency"),
    },
    # ---- level 3: rights in society ----
    "convention_works": {
        "adopted_1989": ("true", "false"),
        "every_country": ("false", "true"),
        "reports": ("true", "false"),
        "under_18": ("true", "false"),
        "same_everywhere": ("false", "true"),
    },
    "youth_rights": {
        "criminal_age_same": ("false", "true"),
        "committee_12": ("true", "false"),
        "heard_divorce": ("true", "false"),
        "work_anything": ("false", "true"),
    },
    "world": {
        "child_labour": ("true", "false"),
        "child_labour_halved": ("true", "false"),
        "out_of_school": ("true", "false"),
        "conflict": ("true", "false"),
        "nothing_to_do": ("false", "true"),
    },
    # ---- level 4: for grown-ups ----
    "talking_with_children": {
        "no_hug_goodbye": ("respect_no", "insist"),
        "body_words": ("proper_names", "avoid_it"),
        "secret_from_adult": ("ask_calmly", "brush_off"),
    },
    "if_a_child_tells": {
        "promise_secret": ("no_promise", "promise"),
        "details": ("listen", "ask_details"),
        "confront": ("get_help", "confront_them"),
    },
}

#: topics whose two choices are always said in the same order
FIXED_ORDER = {
    "secrets": ["good", "bad"],
    "adults_may": ["may", "may_not"],
    "getting_help": ["helpline", "emergency"],
    "convention_works": ["true", "false"],
    "youth_rights": ["true", "false"],
    "world": ["true", "false"],
}

#: topic -> level
LEVEL = {**{t: 1 for t in ("my_body", "secrets", "safe_grownups")},
         **{t: 2 for t in ("my_rights", "adults_may", "bullying", "getting_help")},
         **{t: 3 for t in ("convention_works", "youth_rights", "world")},
         **{t: 4 for t in ("talking_with_children", "if_a_child_tells")}}

#: level -> (grade_from, grade_to) on teacher-core's grade ladder; level 4 is for grown-ups
GRADES = {1: ("p4", "g2"), 2: ("g3", "g6"), 3: ("g7", "g10"), 4: ("g10", "g10")}

TOPICS = list(SITUATIONS)
CHILD_TOPICS = [t for t in TOPICS if LEVEL[t] < 4]
ADULT_TOPICS = [t for t in TOPICS if LEVEL[t] == 4]


def level_for(grade: str) -> int:
    """The level a learner's grade belongs to (1–3)."""
    from ovos_teacher_core.grades import GRADE_IDS
    i = GRADE_IDS.index(grade) if grade in GRADE_IDS else 0
    for level in (3, 2):
        if i >= GRADE_IDS.index(GRADES[level][0]):
            return level
    return 1


class Situations(Engine):
    """One topic's situations. ``id`` is the topic."""
    voice_fit = BOTH          # it works by voice; the screen writes it too
    levels = []               # from curriculum/levels/<topic>.yaml

    def __init__(self, topic: str):
        self.id = topic
        self.level_no = LEVEL[topic]
        self.grade_from, self.grade_to = GRADES[self.level_no]
        self.params = [Param("situations", "list", choices=list(SITUATIONS[topic]))]

    def make(self, params, rng):
        situation = rng.choice(params["situations"])
        return self.problem(situation, rng)

    def problem(self, situation: str, rng=None) -> Problem:
        safe, other = SITUATIONS[self.id][situation]
        if self.id in FIXED_ORDER:
            choices = list(FIXED_ORDER[self.id])
        else:
            choices = [safe, other]
            if rng is not None and rng.random() < 0.5:
                choices.reverse()       # the safe choice is not always the first one
        return Problem(question=situation, answer=safe, kind=CHOICE, choices=choices,
                       data={"situation": situation, "first": choices[0], "second": choices[1],
                             "answer": safe},
                       display="",
                       steps=[Step("why_" + situation)],
                       hints=[Step("hint_" + self.id)])


def all_engines():
    return [Situations(topic) for topic in TOPICS]
