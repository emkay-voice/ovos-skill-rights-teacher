"""Print a talk as it is said – for reading the texts through, and for
reviewers who would rather read than listen.

    python tools/transcript.py da-DK hemmeligheder DK "Sofie" "seks år" "en god" "en dårlig" …

The country is a code as in mycroft.conf ("DK", "GB"; "" for none). The answers after it are what the child says, in order (name and
age first, as no learner is known yet). Nothing is kept: the learners file
is a temporary one.
"""
import sys
import tempfile
from os.path import join

from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_rights_teacher import RightsTeacherSkill


def transcript(lang, topic, country, answers):
    RightsTeacherSkill.__del__ = lambda self: None
    RightsTeacherSkill.lang = property(lambda self: lang)
    location = {"city": {"name": "", "state": {"code": "", "country": {"code": country}}}} if country else {}
    RightsTeacherSkill.location = property(lambda self: location)
    s = RightsTeacherSkill(bus=FakeBus(), skill_id="ovos-skill-rights-teacher.transcript")
    s.settings["learners_file"] = join(tempfile.mkdtemp(), "learners.json")
    s.initialize()
    out, queue = [], list(answers)

    def heard():
        said = queue.pop(0) if queue else None
        out.append(f"    > {said}" if said is not None else "    > (quiet)")
        return said

    s.say = lambda text, *a, **k: out.append(text)
    s.speak = s.say
    s.get_response = lambda dialog=None, *a, **k: (out.append(dialog), heard())[1]
    s.wait_for_answer = heard
    s.gui = None
    s.handle_lesson(Message("x", {"utterance": topic, "topic": topic}))
    s.shutdown()
    return out


if __name__ == "__main__":
    lang, topic, country, *answers = sys.argv[1:]
    print("\n".join(transcript(lang, topic, country, answers)))
