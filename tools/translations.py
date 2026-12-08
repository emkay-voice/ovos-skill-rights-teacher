"""Writes the texts for the Emkay languages besides Danish and English (those
two are in locale/ by hand) from tools/translations/<lang>.py, so they can be
read and corrected in one place. Machine translated from English and NOT
reviewed – like every text here they need a native speaker who works with
children before any release (issue #1). Run from the repository root:

    python tools/translations.py

Each language file has:
  T      {file in locale/ (with its extension): text, or a list of lines}
  SKILL  {"name", "description", "examples"} -> skill.json
  PANEL  {"rights.title", "rights.intro", "rights.not_reviewed", "rights.help"}
         -> controlpanel.json, with teacher-core's shared words

It checks that every language has every file English has, with the same
{fields}, and adds every file to review.json as not reviewed (a text already
reviewed keeps its state).
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
FIELDS = re.compile(r"{(\w+)}")
SKIP = ("skill.json", "controlpanel.json")
LANGS = ["ca-ES", "de-DE", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, ROOT / "tools" / "translations" / f"{lang}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def core_panel(lang):
    """teacher-core's shared control-panel words, in this language."""
    import ovos_teacher_core
    path = Path(ovos_teacher_core.__file__).parent / "locale" / lang / "controlpanel.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def fields(lines):
    return {f.lower() for line in lines for f in FIELDS.findall(line)}


def lines_of(value):
    return [value] if isinstance(value, str) else list(value)


def write(lang, problems):
    mod = load(lang)
    english = sorted(p.name for p in (LOCALE / "en-US").iterdir() if p.name not in SKIP)
    out = LOCALE / lang
    out.mkdir(exist_ok=True)
    for name in english:
        if name not in mod.T:
            problems.append(f"{lang}: {name} is missing")
            continue
        theirs = lines_of(mod.T[name])
        if name.endswith((".dialog", ".intent")):
            ours = (LOCALE / "en-US" / name).read_text(encoding="utf-8").splitlines()
            if fields(theirs) != fields(ours):
                problems.append(f"{lang}: {name} has fields {sorted(fields(theirs))}, English {sorted(fields(ours))}")
        (out / name).write_text("\n".join(theirs) + "\n", encoding="utf-8")
    for name in sorted(set(mod.T) - set(english)):
        problems.append(f"{lang}: {name} is not an English file")
    skill = json.loads((LOCALE / "en-US" / "skill.json").read_text(encoding="utf-8"))
    skill.update(mod.SKILL)
    (out / "skill.json").write_text(json.dumps(skill, ensure_ascii=False, indent=1), encoding="utf-8")
    panel = {**core_panel(lang), **mod.PANEL}
    (out / "controlpanel.json").write_text(json.dumps(panel, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def mark_unreviewed():
    path = ROOT / "review.json"
    review = json.loads(path.read_text(encoding="utf-8"))
    for lang_dir in sorted(LOCALE.iterdir()):
        files = review.setdefault(lang_dir.name, {})
        for f in sorted(p.name for p in lang_dir.iterdir()):
            files.setdefault(f, {"reviewed": False, "by": None, "date": None})
        for gone in set(files) - {p.name for p in lang_dir.iterdir()}:
            del files[gone]
    path.write_text(json.dumps(review, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    problems = []
    for lang in sys.argv[1:] or LANGS:
        if (ROOT / "tools" / "translations" / f"{lang}.py").exists():
            write(lang, problems)
    mark_unreviewed()
    print("\n".join(problems) or "all languages complete")
    sys.exit(1 if problems else 0)
