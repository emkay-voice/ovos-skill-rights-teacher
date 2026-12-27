# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-rights-teacher/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> Rights teacher

> **Alpha, not reviewed** – none of the texts have been read through by
> people who work with children yet, and twelve of the fourteen languages are
> machine translated. It is out as an alpha, marked as not reviewed here, in
> the control panel and in the Emkay store: try it together with the child,
> and read [the guide](https://github.com/emkay-voice/ovos-skill-rights-teacher/blob/main/docs/guide/README.md) first. See [Review](#review) and
> [Languages](#languages).

Children's rights, told to children, by voice – in four levels, from the
plan in the Emkay project:

1. **"My body is mine"** (about 4–8): your body is yours and you may say no,
   also to grown-ups; good and bad secrets; grown-ups you feel safe with.
2. **"My rights"** (about 9–12): the most important rights in the UN
   Convention on the Rights of the Child; what grown-ups may and may not do;
   bullying, online too; where to get help – the helpline or the emergency number?
3. **"Rights in society"** (about 13–17): how the Convention works; young
   people's rights, which differ from country to country (told for the
   assistant's own country); children's rights in the world – child labour,
   school and war, told soberly.
4. **For grown-ups**: how to talk with children about boundaries and safe
   grown-ups, and what to do if a child tells you something.

Short, calm talks with small *what would you do?* stories (or true-or-false
statements on level 3), where the listener chooses and the teacher explains –
nobody is ever wrong. The level comes from the child's grade; a topic can
always be asked for by name. Made for
[Emkay](https://github.com/emkay-voice/emkay), works on any
[OpenVoiceOS](https://openvoiceos.org).

It is built on [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core),
the shared library behind Emkay's teachers. Working name: *Rights Teacher*.

[![Build](https://github.com/emkay-voice/ovos-skill-rights-teacher/actions/workflows/publish.yml/badge.svg)](https://github.com/emkay-voice/ovos-skill-rights-teacher/actions/workflows/publish.yml)

## Examples

- "Teach me about my rights" – the first topic of the child's level not talked about yet
- Level 1: "teach me about my body is mine", "tell me about secrets", "let's talk about safe grown-ups"
- Level 2: "teach me about which rights I have", "tell me about what grown-ups may do", "teach me about bullying", "tell me about where to get help"
- Level 3: "teach me about the Convention", "tell me about young people's rights", "teach me about children's rights in the world"
- Level 4, for grown-ups: "how do I talk with children about boundaries?", "what do I do if a child tells me something?"
- "Lær mig om mine rettigheder", "fortæl mig om hemmeligheder", "hvad gør jeg hvis et barn fortæller noget"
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
| Your rights in the Convention (2) | Which right a story is about: not being treated unfairly, being heard, privacy, play, school, a doctor |
| What grown-ups may and may not do (2) | Rules that look after you are all right; hitting, reading your diary, posting your photo after a no are not |
| Bullying (2) | Screenshots and a safe grown-up, joining in for the one left out, never your fault |
| Where to get help (2) | The children's helpline for what's hard, the emergency number for danger now – with the country's numbers |
| How the Convention works (3) | 1989, every UN member but the USA, the Committee and its reports |
| Young people's rights (3) | Rules that differ by country – said for the assistant's country (Denmark, the UK, the USA so far) |
| Children's rights in the world (3) | Child labour (almost halved since 2000), school, war – soberly, and that it makes a difference |
| Talking with children (4) | Small calm talks, proper words, respecting a child's no |
| If a child tells you (4) | Stay calm, listen, believe, don't promise secrecy, don't confront, get help – the country's advice line and duty to report |

## Three rules

- **The safe grown-ups are the ones the child feels safe with.** The teacher
  never takes for granted that they are the parents. It says "a grown-up you
  feel safe with – a teacher, someone at your nursery or after-school club,
  someone in your family, or your mum or dad if you feel safe with them"
  ("en lærer, en pædagog, en i familien …"). A test checks that mum and dad are never
  named without "if you feel safe with them".
- **Level 4 is for grown-ups and keeps nothing at all** – nobody is asked
  their name.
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

## Questions to the assistant

"Hvad er Børnekonventionen?", "må min lærer tage min telefon?", "må voksne
slå børn?", "what is bullying?", "what is a bad secret?" – asked of the whole
assistant, the teacher answers through OVOS' common query: a short answer
that says where it holds, then "shall we talk about it?" and, on a yes, a talk
about that topic. Anything that sounds like a child who isn't safe goes to
teacher-core's safety layer first. Parents can switch the answers off
("Answer questions").

## The screen

What is said is written on the screen as it is said (teacher-core's board).
While a child thinks of five grown-ups they feel safe with, the screen shows
the open hand with a coloured fingertip for each; when the helpline is said,
its name and number stand big. A picture of the body with its proper names
is left for when the texts have been reviewed.

## Facts and sources

Everything the teacher states as a fact – the Convention, the numbers about
the world, the country rules on level 3, the grown-ups' advice lines on level
4 – is in [facts.yaml](https://github.com/emkay-voice/ovos-skill-rights-teacher/blob/main/facts.yaml) with its source and the date it was
checked. A test checks every country fact has its text in every language and
a source.

## When a child tells something serious

The talks never ask about the child's own life. If a child tells something
serious anyway – in a story, or in the moment to think of five grown-ups –
teacher-core's shared safety layer takes over ([docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)):
calm and kind, no questions about it, no promise to keep it secret, a grown-up
the child feels safe with, the helpline, and the emergency number. The talk
stops there: it isn't counted, there is no goodbye, and nothing about it is
kept. A test checks it.

## For teachers and parents

[A guide for teachers and parents](https://github.com/emkay-voice/ovos-skill-rights-teacher/blob/main/docs/guide/README.md) – the four levels,
how a talk goes, every topic with its stories and the teacher's answer to
each, a whole talk as it is said, the curriculum map, the questions it
answers, and the source of every fact – also as a
[PDF](https://github.com/emkay-voice/ovos-skill-rights-teacher/blob/main/docs/guide/emkay-rights-teacher-guide.pdf). Most of it is made from the
teacher itself by `tools/make_guide.py`, so it says what the teacher really
does. Like the texts, it isn't reviewed yet.

## Review

Every text is in [review.json](https://github.com/emkay-voice/ovos-skill-rights-teacher/blob/main/review.json), marked as not reviewed. A text
counts as reviewed when it has a reviewer and a date. Until every text in
every language is reviewed, only alphas go out (v0.1.0a1, …) – the workflow's
`reviewed` job refuses anything else – and the README, the control panel and
the Emkay store say it isn't reviewed. I'd like to ask an organisation that
works with children, such as Børns Vilkår or Red Barnet, to read them
through.

`python tools/transcript.py da-DK hemmeligheder DK "Sofie" "6 år" "en god" …`
prints a whole talk as it is said, for reading it through.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-rights-teacher.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `practice_count` | `6` | Questions or problems per lesson, 3–20 |
| `explain` | `"normal"` | `"normal"`: a level the learner already knows starts with one done together. `"short"`: straight to practice |
| `answer_seconds` | `60` | How long the teacher waits for an answer before asking again, 20–300 seconds |
| `answer_questions` | `true` | Answer questions about the subject when they're asked of the assistant, before Wikipedia and others, and offer to show more |
| `show_board` | `true` | Write on the screen while the teacher talks |
| `demo_pause` | `2` | "Show me all the examples": the pause between them, in seconds |
| `learners_file` | not set | Another file for the learners and their progress than the one all the teachers share |

For example, shorter lessons, and more time to think:

```json
{
  "practice_count": 4,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next lesson; restart OpenVoiceOS after changing `learners_file`.

## Languages

All 14 of Emkay's languages: Danish, English, Catalan, German, Spanish,
Basque, French, Galician, Italian, Norwegian, Dutch, Portuguese (Brazil and
Portugal) and Swedish.

Danish and English are written by hand. The other twelve are **machine
translated from English and not reviewed** – they need a native speaker who
works with children just as much as the Danish and English do, and probably
more. They are kept in one file per language in
[tools/translations/](https://github.com/emkay-voice/ovos-skill-rights-teacher/blob/main/tools/translations/), so a reviewer can read and correct
a whole language in one place; `python tools/translations.py` writes them to
`locale/`, checks that every language has every text with the same fields, and
marks them as not reviewed in review.json. Corrections can also come through
OVOS Localize later, like every other skill.

The same rules hold in every language, and the tests check them: the safe
grown-up is always "a grown-up you feel safe with", and mum or dad only come
"if you feel safe with them"; every choice in every story can be said back and
is heard; and every text is in review.json. The country facts on level 3 and
4 are only there for Denmark, the UK and the US so far – elsewhere the teacher
says a grown-up you feel safe with can help find out.

Review of all of it: [#1](https://github.com/emkay-voice/ovos-skill-rights-teacher/issues/1).

## Category
**Education**

## Tags
#education #teacher #family #childrens-rights #body-safety

## Questions and ideas

Ask, share an idea or show what you made in [Teachers](https://github.com/orgs/emkay-voice/discussions/categories/teachers) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-rights-teacher/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
