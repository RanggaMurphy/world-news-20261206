# Design — Sunday 6 December 2026

The layout specification for this edition: the geometry of the page,
the palette, the type, and how the fitting loop keeps every block inside
its room. A reader who wants to rebuild the page from this file alone
should be able to.

## The canvas

- Size: 1024 by 1024 pixels, PNG, one image, no layers.
- Paper: cream `#f6efdc`, with a darker edge `#e8dec4` drawn as a 2-pixel
  frame so the page reads as a sheet, not a screen.
- Ink: near-black `#1a1a1a` for text, soft ink `#4a4a4a` for secondary
  lines, rule grey `#787058` for hairlines.
- The black masthead band is `#121212`. The red is `#b22222`, dark red
  `#8b0000` for the big numbers. Land on the map is `#e3d3a8` with an
  outline of `#6b5b3e`; sea is `#d6e6e4`.

## The bands, top to bottom

| Band | y | Height | What lives there |
|------|---|--------|------------------|
| Masthead | 0-42 | 42 | THE WORLD IN ONE DAY, white serif bold 26, centred |
| Date | 46-80 | 34 | SUNDAY 6 DECEMBER 2026, serif bold 30, centred |
| Leaders | 84-110 | 26 | Three short heads, serif bold 14, one line each |
| Regions | 114-132 | 18 | Region counts, sans bold 12, coloured names |
| UTC | 136-156 | 20 | THE DAY IN UTC, six stamps, sans 10 |
| Numbers | 160-188 | 28 | THE DAY IN NUMBERS, six values serif 20, labels sans 9 |
| Features | 192-348 | 156 | Three panels, 330 wide, 8-pixel gaps |
| Grid | 350-538 | 188 | Ten cards, 195 wide, 91 tall, two rows of five |
| Map | 542-724 | 182 | Map left, legend right, title above |
| Briefs | 730-944 | 214 | Two columns, 11 rows, 17-pixel rows |
| Footer | 948-1018 | 70 | DATE CHECK left, HOW SURE right |

Side margins are 8 pixels. Every section is separated by a 1-pixel rule
in `#787058`, except where a panel border does the same job.

## Type

- Headlines and the date: DejaVu Serif Bold. The date is 30 points, the
  feature headlines 16, the leaders 14, the map and briefs titles 14,
  the numbers values 20.
- Everything else: DejaVu Sans. Strips and labels run 9 to 12 points,
  bold where they must shout (region names, certainty chips, brief
  numbers) and regular where they must whisper (summaries, footers).
- The certainty chips are 9-point bold white text on a coloured block:
  CONFIRMED green `#15803d`, OFFICIAL blue `#1d4ed8`, REPORTED ochre
  `#b0841e`, CLAIM red `#b22222`.
- Story numbers sit in red discs, 22 pixels across, white 11-point bold
  numerals, pinned to the top-left corner of each scene. Brief numbers
  are red 12-point bold numerals inline.

## The three tiers

**Features (1-3).** Each panel is 330 by 156. The scene fills the top
70 pixels. The headline gets two lines of 16-point serif bold in 318
pixels of width. The summary gets three lines of 11-point sans. The
certainty chip sits at the top-right of the scene. The number disc sits
at the top-left.

**Grid (4-13).** Each card is 195 by 91. The scene fills the top 35
pixels. The headline gets two lines of 11-point bold sans in 185 pixels
of width. The summary gets two lines of 10-point sans. The chip and the
number disc are the same as in the features, scaled to the card.

**Briefs (14-34).** One line each, 12-point sans. The number is red and
bold. The place token — the city, in the country's colour, bold — comes
next, then a colon, then the brief in regular ink. The left column holds
briefs 14-24, the right column 25-34.

## The map

- The map box is x 8-556, y 562-724: 548 by 162 pixels.
- The projection is equirectangular over lon -168 to 192 and lat -58
  to 84, so every pin lands where its coordinates say it should.
- The continents are filled silhouettes drawn from coarse lon/lat
  outlines embedded in `render.py`. Britain is drawn as its own island
  so the mainland ring stays simple; the same trick covers New Zealand.
- Pins are red discs, 18 pixels across, with a white 10-point bold
  number. All thirteen are red, all the same, so the number does the
  work and the colour does not pretend to mean something.
- Pins that share one city step aside. Santa Clara and San Francisco are
  60 kilometres apart, which is less than a pixel on this map, so the
  renderer tries a list of nudges — up-left, up-right, down-left,
  down-right, then straight out — and takes the first that clears every
  dot already placed. Riyadh and Abu Dhabi are nudged the same way.
- The legend sits at x 568-1016, toward the middle of the section, not
  jammed into the far corner. Its caption, "Pins are numbered to match
  stories 1-13", sits above the list. Each entry is one line: the
  number in red, the country in its own colour in capitals, then the
  city in ink. Two columns of seven and six.

## The country palette

One colour per country, used for the country name in the legend and for
the place token in the briefs. The pin dots do not use it; they are red
for every story.

| Country | Colour |
|---------|--------|
| United States | `#1d4ed8` blue |
| Iran | `#6d28d9` purple |
| China | `#dc2626` red |
| Pakistan | `#047857` emerald |
| Saudi Arabia | `#92400e` brown |
| United Kingdom | `#0369a1` steel blue |
| Lebanon | `#be185d` rose |
| United Arab Emirates | `#4d7c0f` olive |
| Greece | `#0f766e` teal |
| Cuba | `#c2410c` orange |
| Brazil | `#15803d` green |
| Australia | `#0284c7` sky blue |
| Taiwan | `#a21caf` magenta |
| Somalia | `#991b1b` dark red |
| Qatar | `#0d9488` turquoise |
| Palestine | `#7c2d12` rust |

## The scenes

Each pictured story gets one drawn scene, one bold shape a reader can
name at a glance. The scenes are vector drawings in `render.py`, one
function each:

| Story | Scene | What the reader sees |
|-------|-------|----------------------|
| 1 | courthouse | A columned court front with a pediment, steps and a flag |
| 2 | jet | A fighter jet in profile over the sea |
| 3 | tunnel | A tunnel mouth with fire and smoke inside |
| 4 | mine | A copper mountain with a headframe and a truck |
| 5 | missile | A missile rising on smoke over a desert town |
| 6 | microphone | A row of press microphones on a desk |
| 7 | podium | A speaker at a lectern with flags behind |
| 8 | crowd | A street crowd with heads, shoulders and a banner |
| 9 | chip | A computer chip on a circuit board, marked AI |
| 10 | padlock | A padlock with a keyhole and binary digits |
| 11 | stadium | A stadium bowl with a striped pitch |
| 12 | forest | Pine trees under a pale sun |
| 13 | racecar | A single-seater race car in profile |

The rule the desk set for itself: a scene must be literal, not a
schematic. A reader who cannot read the words should still be able to
say what happened from the picture alone.

## The fitting loop

`render.py` wraps text greedily to the width it is given and clips to a
maximum number of lines, marking a cut with an ellipsis. The audit then
fails the build if any ellipsis survives, so nothing on the page is ever
silently cut short. The audit also measures:

- every feature headline against 318 pixels in two lines;
- every feature summary, joined and re-wrapped, against three lines;
- every grid headline and summary against 185 pixels in two lines;
- every brief against its 492-pixel column in one line;
- every pin against the land polygons and the map box;
- every printed string for a word repeated twice in a row;
- every CONFIRMED story for a basis on its panel.

The numbers strip and the UTC strip are centred as wholes: the renderer
measures the full row first, then starts it at `(1024 - width) / 2`, so
neither strip ever runs off the edge.

## What changed during the build

Three revisions came out of reading the rendered page, not the code:

1. The leaders row first printed the full feature headlines, which
   wrapped and collided. It now prints three short heads, one line each.
2. The UTC strip first ran off both edges. Its labels were shortened
   until the whole row measured under 1024 pixels.
3. The numbers strip labels were sliced by the rule underneath them.
   The values moved up a pixel, the labels moved up three, and the rule
   moved to y 191, so the labels sit whole above it.
4. The map pins for Santa Clara, San Francisco and San Bernardino
   printed as one blob. The renderer now nudges colliding pins through
   a list of offsets until each dot clears the others.

Each revision was rendered again and re-audited before the build went
on. The final image is byte-identical across two renders.

## Fitting log — the numbers behind the revisions

The audit measures every text block against its box, and the log below
is what it found on each render. The numbers are the audit's own, from
`render.py --report`.

**Render 1 — 35 problems.** Every feature and grid summary was too
wide for its panel, because the summaries were written as single long
lines and the renderer printed them raw. Nine pins fell off the land
polygons, because the Asia outline doubled back along the China coast
and the Europe outline doubled back through the Baltic. The fix was
twofold: the landmass outlines were redrawn as simple rings, and the
renderer was taught to wrap summaries instead of printing them raw.

**Render 2 — 5 pins off land.** The Arabia section was redrawn with a
real Red Sea coast and a southern coast, and the Kamchatka return was
replaced with an Arctic coast. The summaries all passed by now; only
the map was still wrong.

**Render 3 — 1 pin off land, 1 label fault.** Ningde's pin sat in the
sea because the Fujian coast ran too far west; the coast was nudged
east. The independent checker caught a labelling fault the audit
could not see: story 25 was CONFIRMED on a single wire, and the house
rule demands two. The story was downgraded to REPORTED.

**Render 4 — audit PASS, verify PASS.** The first clean render. The
entry was 1024 by 1024 and 203,318 bytes at this point, with the
hash `f5e9488a`.

**Render 5 — after the visual fixes.** Reading the page as an image
found four defects the audit could not measure: the leaders row
wrapped and collided, the UTC strip ran off both edges, the numbers
labels were sliced by their rule, and three pins on the American west
coast printed as one blob. The fixes were three short leader heads, one
line each; shorter UTC labels; the numbers values and labels moved up
and the rule moved to y 191; and a pin nudge list. The render passed,
at 207,945 bytes in its later form.

**Render 6 — final.** After the strip and pin fixes, the render passed
again and matched the previous render byte for byte across two runs.
The final entry is 207,945 bytes, sha256
`e6724c48707a2c62349102c5500d53d72d7ca27b0e53eb77edea31560caf27ee`.

**The 300-pixel test.** A copy of the final page was shrunk to 300
pixels wide and read. The masthead, the date, the three leaders, the
numbers and the feature headlines still read; the page still looks like
a front page, not a data sheet. The briefs are small print at that
size, as they are on any front page, and the tier structure carries
the day on its own. The test passed because the page reads as a picture
of the day's news at 300 pixels, not a data sheet.

**What the log proves.** The audit caught the geometry: wide summaries,
off-land pins, a sliced rule. The independent checker caught the
labelling: a CONFIRMED that was not. The human eye caught the rest:
colliding leaders, a strip running off the edge, pins printing as one
blob. No single check would have caught all three kinds of fault, which
is why the build runs all three.
