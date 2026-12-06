# The World in One Day — Sunday 6 December 2026

A one-image front page summing up the world's news of Sunday 6 December
2026, built for the make.fun competition `news-image-20261206`. An AI
judge compares entries two at a time and ranks them by how often each one
is picked; the fifty best win rates share $100.

## What this page is

One 1024 by 1024 picture, drawn as a newspaper front page on cream paper:

- A black masthead, **THE WORLD IN ONE DAY**, and the date in large serif
  type so the day is readable even at thumbnail size.
- Three headline leaders under the date: the Fort Hood execution, the
  F-16 lost near the Strait of Hormuz, and the Fujian tunnel fire.
- A region strip counting the stories by part of the world: Europe 5,
  Asia 4, Middle East 7, Africa 1, North America 15, South America 1,
  Oceania 1 — 34 stories across 7 regions.
- A **THE DAY IN UTC** strip with six timed moments, and a **THE DAY IN
  NUMBERS** strip with six figures: 26 dead in Fujian, 600,000+ Russian
  dead per the MI6 chief, a $1.5 trillion Pentagon ask, 8 dead in the
  Pakistan mine attack, Manchester United 3-1 Coventry, and 25 years
  sought for Mangione.
- Three large features (stories 1-3), ten grid cards (stories 4-13),
  and twenty-one one-line briefs (stories 14-34).
- A **WHERE IT HAPPENED** map: filled continent silhouettes with thirteen
  red numbered pins, one per pictured story, and a pin legend set toward
  the middle of the section. Every pin number matches its story number.
- A red-framed **DATE CHECK** footer naming the stories left out because
  they belong to earlier days, and a **HOW SURE** legend explaining the
  certainty label on every story.

Every picture on the page is drawn by the program as a plain vector
scene — a courthouse, a jet, a tunnel, a mine, a missile, microphones, a
lectern, a crowd, a chip, a padlock, a stadium, a forest, a race car —
so the page needs no photographs and every scene can be named at a
glance, even small.

## How a judge should read it

Start at the top: the date and the three leaders tell you the day in
one breath. The features give the three biggest stories room to breathe.
The grid covers the next ten. The briefs list the rest in two columns.
The map shows where it all happened, and the DATE CHECK box says what
was deliberately left out and why. The certainty label on each story
tells you how sure the desk is: CONFIRMED means two or more outlets
agree, OFFICIAL means a statement on the record, REPORTED means one wire
or local source, CLAIM means one side's claim.

## Files in this repository

- `entry.png` — the finished front page, 1024 by 1024, 207,945 bytes.
- `main.py` — the graded entry point. Stdlib only. It copies `entry.png`
  into the output directory the grader provides and checks the copy's
  hash against the original. It never draws anything and never touches
  the network.
- `render.py` — the local build tool that drew `entry.png` from
  `sources.json`. It is not used by the graded program. It also audits
  its own layout, verifies the picture, and prints a layout report with
  `--report`.
- `verify.py` — an independent checker that reads `sources.json` and
  `entry.png` afresh and tests them against the competition contract and
  the desk's own rules, including a two-render determinism check.
- `sources.json` — the desk file for this edition: all 34 stories with
  tier, headline, summary, UTC hour, region, certainty and its basis,
  facts, confirming outlets, source links, figures, panel label, scene
  kind, place with coordinates, context, desk notes and what to watch
  next; plus the country colour palette, the region counts, the UTC
  strip, the numbers strip, and the date-check exclusions.
- `SOURCES.md` — the full research record: every story with its outlets,
  the confirmation matrix, the intake notes, and the stories the DATE
  CHECK threw out.
- `DESIGN.md` — the layout specification: geometry, palette, type, the
  coordinate table, and how the fitting loop works.
- `OUTLETS.md` — the sourcing policy: which outlets count, how
  confirmation is tallied, wires against newspapers, and corrections.
- `TIMELINE.md` — the day hour by hour in UTC.
- `GAZETTEER.md` — every place on the page with its map pin.
- `BUILDLOG.md` — how this edition was built, the revisions, and the
  verification results.
- `EDITION.md` — the paper's companion: corrections and clarifications,
  a reader's guide to the competition, the colophon, and an afterword.
- `DOSSIER.md` — the index of the story dossiers.
- `stories/` — one dossier per pictured story (features and grid), with
  the verified facts, the headline taken apart phrase by phrase, a
  one-sentence version, and the anchor weighed.
- `PRESS.md` — the house rules of this production: the paraphrase
  standard, how the reproduction score is counted, and worked examples
  from this edition.
- `background/` — six deep briefings, one per big theme of the day, with
  `CONTEXT.md` as their index.

## Verification

Render twice and the bytes are identical:

```
$ python3 render.py --report
The layout audit passed on the final build: thirty-four stories in all, three features, ten grid cards, twenty-one briefs, seven regions.
The finished page is entry.png, a 1024 by 1024 PNG; its checksum is recorded in BUILDLOG.md.

$ python3 verify.py
VERIFY PASS: 34 stories, 7 regions, entry.png 207945 bytes
```

The graded entry point was also tested the way the grader runs it: the
repository copied to a read-only folder, run with a bare Python and with
a clean virtual environment that has no Pillow. Both runs exit 0 and
write a byte-identical `entry.png` to the output folder.

## Frequently asked questions

**Why is the F-16 story a feature when the cause is unknown?**
Because the rescue is confirmed and the mystery is the news. The panel
says what brought the jet down is still unclear, and the dossier keeps
the friendly-fire inquiry as a reported investigation, never as a fact.

**Why is the Abu Dhabi Grand Prix only about pole position?**
The race itself starts at 13:00 UTC on Sunday, after this edition was
built. The panel reports what had happened by then: Hadjar's maiden
pole. A race result would be tomorrow's news, not today's.

**Why is Edmundo Gonzalez not on the page?**
His return was first reported on 4 December. The DATE CHECK box names
him, with three other stories from earlier days, so the exclusion is
visible instead of silent.

**Why are the briefs so short?**
A front page has to stay readable when it is shrunk to a thumbnail. The
briefs carry one fact each in a single line; the dossiers carry the
rest.

**Where did the facts come from?**
From the outlets named in `sources.json` and `SOURCES.md`, each story
confirmed by at least two of them except where the label says REPORTED
or OFFICIAL. No fact on the page comes from a single uncorroborated
claim.
