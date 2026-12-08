# Safety, review, privacy and languages

## When a child tells something serious

The talks never ask about the child's own life. If a child tells something
serious anyway – in a story, or while thinking of five grown-ups – the
safety layer shared by all of Emkay's teachers takes over
([teacher-core's docs/safety.md](https://github.com/emkay-voice/ovos-teacher-core/blob/main/docs/safety.md)):

- calm and kind, and no questions about it;
- no promise to keep it secret;
- a grown-up the child feels safe with, the children's helpline for the
  country, and – if someone is in danger – the emergency number.

The talk stops there. It isn't counted, there is no goodbye, and nothing
about it is kept – not in the teacher, and not in the progress parents see.

## Review

The texts talk with children about their bodies, secrets, safety and their
rights, so they should be read through by people who work with children.
Every text is in `review.json`, marked as not reviewed, and until every text
in every language has a reviewer and a date, the release workflow lets only
alphas out. The alpha is marked as not reviewed in the README, in the control
panel and in the Emkay store – so please try it together with the child, and
listen along.

What needs a review, and how far it is, is in
[issue #1](https://github.com/emkay-voice/ovos-skill-rights-teacher/issues/1).
An organisation that works with children – such as Børns Vilkår or Red Barnet
in Denmark – is who I'd like to ask. The picture of the body with its proper
names waits for the reviewed text on level 1.

## Privacy

The only thing kept is that a topic was talked about, and when – in the
assistant's own learners file, never online. Not what the child chose, not
"I don't know", not how long it took. The grown-ups' level keeps nothing.
The staff room and the progress PDF show the topics talked about, nothing
else – no scores, no mistakes.

## Languages

All 14 of Emkay's languages. Danish and English are written by hand. The
other twelve – German, Swedish, Norwegian, Dutch, French, Spanish, Italian,
Portuguese (Brazil and Portugal), Catalan, Galician and Basque – are
**machine translated from English and not reviewed**. They need a native
speaker who works with children, just as much as the Danish and English do.

The rules are the same in every language, and the tests check them: the
safe grown-up is always "a grown-up you feel safe with", mum or dad only
come "if you feel safe with them", and every choice in every story can be
said back and is heard.

The country facts on level 3 and the grown-ups' advice lines on level 4 are
only there for Denmark, the UK and the US so far (chapter 6). Elsewhere the
teacher says the rules differ from country to country, and that a grown-up
the child feels safe with can help find out.

## Trying it

Install it on an OpenVoiceOS assistant or in Emkay, with the location set –
the helpline comes from it. Say "teach me about my rights", or a topic by
name. `tools/transcript.py` prints a whole talk without an assistant.
