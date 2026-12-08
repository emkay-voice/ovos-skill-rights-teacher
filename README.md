# <img src='icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Rights teacher

> **Concept** – an idea being tried out: built, but not yet used day to day.
> It may change a lot, or be dropped. Not in the Emkay store yet.

> **Not reviewed** – none of the texts have been read through by people who
> work with children yet. Until they have, this teacher is for trying out
> only, and it doesn't go in the Emkay store. See [Review](#review).

Children's rights, told to children, by voice. Level 1, *my body is mine*
(about 4–8 years): your body is yours and you may say no, also to grown-ups;
good and bad secrets; and the grown-ups you feel safe with. Short, calm talks
with small *what would you do?* stories, where the child chooses and the
teacher explains – nobody is ever wrong. Made for
[Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers. Working name: *Rights Teacher*.

[![Build](https://github.com/emkay-voice/ovos-skill-rights-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-rights-teacher/actions/workflows/publish.yml)

## Examples

- "Teach me about my rights" – the first topic not talked about yet
- "Teach me about my body is mine", "tell me about secrets", "let's talk about safe grown-ups"
- "Lær mig om mine rettigheder", "fortæl mig om hemmeligheder"
- "Show me all the stories from the rights teacher" – every topic with one story (for grown-ups: testing and showing it)
- "Which rights have we talked about?"
- "It's Sofie's turn"
- During a talk: "hint", "say it again", "I don't know", "stop"

## How a talk goes

1. **What it is about** – a few calm sentences.
2. **Small stories** – "A grown-up you know well wants to give you a hug, but
   right now you don't want one. Would you say no thank you, or give a hug
   anyway?" The child chooses; the teacher says kindly why the safe choice is
   the good one, whatever was chosen. The two choices come in a different
   order each time.
3. **Who you can tell** – a grown-up you feel safe with, and the helpline of
   the country the assistant stands in.

| Topic | What it says |
|---|---|
| My body is mine | You decide about your body; you may say no, also to grown-ups; the body's proper names; private parts are private |
| Good and bad secrets | A surprise is a good secret; a secret that makes you sad or scared, or that you must never tell, is a bad one – and may always be told |
| Grown-ups you feel safe with | The hand with five safe grown-ups; keep telling until someone listens; it's never the child's fault |

## Three rules

- **The safe grown-ups are the ones the child feels safe with.** The teacher
  never takes for granted that they are the parents. It says "a grown-up you
  feel safe with – a teacher, someone at your nursery or after-school club,
  someone in your family, or your mum or dad if you feel safe with them"
  ("en lærer, en pædagog, en i familien …"). A test checks that mum and dad are never
  named without "if you feel safe with them".
- **Only which topics were talked about is kept** – never an answer, a choice
  or how many were "right". That is all a parent sees, in the control panel
  and the staff room. A talk stopped half way isn't counted. teacher-core's
  lesson isn't used, because it keeps answers to move the child up and down.
- **Help is the country's.** The helpline and emergency number come from the
  location in `mycroft.conf`, never from the language, and from
  teacher-core's table (`helplines.json`, each line with its source and the
  date it was checked) – the same numbers the safety layer gives. A country
  that isn't there – or OpenVoiceOS' default location, Lawrence in Kansas,
  which nobody chose – gets no helpline: a grown-up the child feels safe with,
  and the emergency number 112.

## When a child tells something serious

The talks never ask about the child's own life. If a child tells something
serious anyway – in a story, or in the moment to think of five grown-ups –
teacher-core's shared safety layer takes over ([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)):
calm and kind, no questions about it, no promise to keep it secret, a grown-up
the child feels safe with, the helpline, and the emergency number. The talk
stops there: it isn't counted, there is no goodbye, and nothing about it is
kept. A test checks it in both languages.

## Review

Every text is in [review.json](review.json), marked as not reviewed. A text
counts as reviewed when it has a reviewer and a date. Releases are blocked
until every text in every language is reviewed – the workflow's `reviewed`
job – so the skill reaches neither PyPI nor the Emkay store before that. I'd
like to ask an organisation that works with children, such as Børns Vilkår or
Red Barnet, to read them through.

`python tools/transcript.py da-DK hemmeligheder DK "Sofie" "6 år" "en god" …`
prints a whole talk as it is said, for reading it through.

## Languages

Danish and English first; the rest come once the texts are reviewed, through
OVOS Localize like every other skill.

## Category
**Education**

## Tags
#education #teacher #kids #childrens-rights #body-safety

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
