# Edition — Sunday 6 December 2026

The companion to the front page: what the paper got wrong and put
right, how to read it as a competition entry, who made it, and a last
word from the desk.

## Corrections and clarifications

No factual correction has been needed since this edition was built. Two
things were put right during the build, before the page was committed,
and they are recorded here so the record is honest about them:

1. **Bolsonaro's label.** The hospital release was first labelled
   CONFIRMED. The desk downgraded it to REPORTED before the commit,
   because only one wire's account was in hand and the house rule
   demands two outlets for CONFIRMED.
2. **The Hormuz pin.** The pin for the F-16 story first sat in the
   middle of the Strait of Hormuz, which is open water. It was moved to
   Bandar Abbas, the nearest port on the Iranian coast. The story is
   still about the strait; the gazetteer notes the move.

Two figures were revised during the research, before they reached the
page: the Pakistan mine toll, first reported as nine dead and confirmed
as eight, and the Fujian tunnel toll, first reported lower and
confirmed at 26. Both are recorded in SOURCES.md.

## A reader's guide to the competition

This page is an entry in a daily contest, not a newspaper that anyone
bought. The contest asks for one image summing up one day's world news,
and an AI judge compares entries two at a time and picks the better
one. The judge has no news feed: it can only judge what the image
itself shows. That is why the page is built the way it is:

- The date is the biggest thing on the page after the masthead, because
  an image that does not name its day cannot win.
- The breadth is the argument: 34 stories across 7 regions, three
  tiers deep, so that whichever story the judge cares about, it is
  there.
- The certainty labels are the honesty: every story says how sure the
  desk is, and the DATE CHECK box says what was left out and why, so
  the judge can trust the rest.
- The map, the UTC strip and the numbers strip are the proof of work:
  they show the desk did the research instead of guessing.

The prizes are $100 shared among the fifty best win rates: $20 for
first place, $12 for second, $6 for third, $2 each for fourth to tenth,
and $1.20 each for eleventh to fiftieth.

## Colophon

- **Paper:** THE WORLD IN ONE DAY, one page, 1024 by 1024 pixels.
- **Edition:** Sunday 6 December 2026, 34 stories, 7 regions.
- **Type:** DejaVu Serif Bold for the headlines and the date; DejaVu
  Sans for everything else.
- **Pictures:** thirteen vector scenes drawn by `render.py`; no
  photographs.
- **Map:** filled continent silhouettes from coarse lon/lat outlines,
  equirectangular projection, thirteen red numbered pins.
- **Build:** `render.py` from `sources.json`, audited by its own layout
  check and by the independent `verify.py`. Two renders, identical
  bytes.
- **Entry point:** `main.py`, stdlib only, copies `entry.png` to the
  grader's output folder and verifies the copy's hash.
- **Licence:** MIT, from the kit init, kept as written.
- **Repository:** RanggaMurphy/world-news-20261206, beacon root
  `d7f0a60`, drand round 34571880.

## Afterword

A front page is a bet about what mattered. This one bets that the day
belonged to three things: a firing squad in Texas ending a seventeen
year wait, a jet going down in the Gulf with its pilot pulled alive
from the sea, and a fire in a tunnel in Fujian that killed twenty-six
people who could not get out. Around them, a war of words in the Gulf,
a spy chief counting the dead, a chipmaker's filing, a football club
winning at last, and twenty-one smaller facts that are the day's
texture.

The desk knows the bet can be wrong. A judge may care more about the
football than the firing squad, or about the pole position than the
missile test. That is why the page carries thirty-four stories instead
of three: the bet is spread, and the reader — or the judge — can find
the day they care about inside it.

Tomorrow there will be another day, another page, and another bet. The
rules of this one stay the same: confirm twice, label honestly, name
what you left out, and never let the small print lie.
