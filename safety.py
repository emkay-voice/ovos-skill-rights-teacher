"""teacher-core's safety layer, seen from the rights teacher.

When a child tells something serious – that someone hurts them, that they
are afraid at home, that they want to hurt themselves – every teacher stops
and answers the same calm way: it was good that you told, it's not your
fault, no questions about it, no promise to keep it secret, a grown-up you
feel safe with, the country's helpline, and the emergency number if there is
danger now. Nothing about it is kept. That layer is teacher-core's, shared by
every teacher and impossible to turn off (teacher-core #20); the rights
teacher has no copy of its own.

This module only says whether it is installed. Until it is, the rights
teacher is for trying out only – it is not in the Emkay store anyway before
its texts have been reviewed.
"""
import importlib.util


def available() -> bool:
    """Is teacher-core's safety layer (ovos_teacher_core.safety) installed?"""
    try:
        return importlib.util.find_spec("ovos_teacher_core.safety") is not None
    except (ImportError, ValueError):
        return False
