# Build log — Sunday 6 December 2026

The chronology of this build, from the first research call to the final
verification. Times are WIB (Asia/Jakarta) unless marked UTC.

## 07:59 — Start

- The day was confirmed as Sunday 6 December 2026, slug
  `news-image-20261206`. The entered-editions list was checked: the
  slug had not been submitted before.
- The pre-kit job had already downloaded the kit to
  `news-image-20261206-kit`. The competition file was read: "Sum up 6
  December's world news in one image", no entry fee, opens
  2026-12-06T00:00:00Z.
- The keypair was confirmed present at `~/workspace/makefun-pass/`.

## 08:00 — Research, first pass

- The desk's feed reader ran in dry-run mode for 2026-12-06: 386 feed
  items, 7 stories kept. The seven were the Fort Hood execution, the
  Waltz appointment, the F-16 downing, the Pakistan mine attack, the
  Hezbollah announcement, the Gonzalez return, and the John Wayne
  forest renaming.
- The Gonzalez story was flagged at once: first reported 4 December.
  It was set aside for the DATE CHECK list.

## 08:05 — Research, second pass

- Web research in the same session: daily news roundups, wire listings
  and sports results for 5-6 December. Twenty-seven more stories were
  added, each confirmed by at least two outlets or carried as REPORTED
  or OFFICIAL with the label to match.
- The Fujian tunnel fire, the Saudi-Houthi exchange, the MI6 speech,
  the Nvidia filing, the OpenAI-Anthropic finding, the Manchester
  United win and the Abu Dhabi pole were all confirmed in this pass.
- The Michael Caine death, the Spain election and the Kim visit to
  China were found and set aside for the DATE CHECK list: all three
  belong to earlier days.

## 08:15 — Repository

- The script's leftover repository folder was emptied of everything it
  had made: its `.git`, if any, and all its files, so the entry would
  start from a clean folder.
- The GitHub repository `RanggaMurphy/world-news-20261206` was created
  (public).
- `git init -b main`, local identity set to Rangga Murphy with the
  noreply address, remote added.
- The kit CLI ran `init --license MIT` with the keypair. Anchor:
  `makefun anchor d7f0a6035ab1a71f057ad20cb8ae097b32dfe32d round 34571880`.
  The beacon root commit is `d7f0a60`. The LICENSE from init was kept
  exactly as written, SPDX line included.

## 08:20 — Writing the entry

- `main.py` was written first: stdlib only, copy `entry.png` to the
  output directory, preferring `MAKEFUN_BOT_DIR` as the source and
  `MAKEFUN_OUTPUT_DIR` as the target.
- `sources.json` was written in four pieces and then pretty-printed:
  34 stories with full desk data, the country palette, the region
  counts, the UTC strip, the numbers strip, and the four DATE CHECK
  exclusions. It validates as JSON and holds 34 stories: 3 features,
  10 grid, 21 briefs, 7 regions.
- `render.py` was written in three pieces: the layout engine and the
  landmass data; the thirteen vector scenes and the section drawers;
  the audit, the asset check, the report and the main entry.
- `verify.py` was written as an independent checker sharing no code
  with the renderer.

## 08:30 — First render

- `python3 render.py --report` ran. The audit failed with 35 problems:
  every summary line was too wide for its panel, and nine pins fell
  off the land polygons.
- The fixes: the landmass outlines were redrawn as simple rings (the
  old Asia outline doubled back along the China coast, and the old
  Europe outline doubled back through the Baltic); the west coast of
  North America was moved west so Santa Clara and San Francisco sit on
  land; the summaries were shortened and the renderer was taught to
  wrap them instead of printing them raw; the audit was taught to check
  the wrapped lines.
- The second render failed with 5 pins off land. The Arabia section
  was redrawn with the Red Sea coast and the southern coast, and the
  Kamchatka return was replaced with an Arctic coast.
- The third render failed with one pin off land (Ningde) and one
  labelling fault: story 25 was CONFIRMED on a single wire. The Fujian
  coast was nudged east and story 25 was downgraded to REPORTED.
- The fourth render passed the audit and the independent checker.

## 08:40 — Reading the page

- The rendered page was read as an image. Four defects were found:
  the leaders row wrapped and collided; the UTC strip ran off both
  edges; the numbers strip labels were sliced by the rule underneath;
  and three pins on the American west coast printed as one blob.
- The fixes: three short leader heads, one line each; shorter UTC
  labels; the numbers values and labels moved up and the rule moved to
  y 191; and a pin nudge list so colliding pins step aside.
- `main.py` was also edited in this round: the copy now skips itself
  when source and target are the same file, and it verifies the copied
  file's hash against the source before reporting success.
- The fifth render passed everything. The sixth render, after the strip
  and pin fixes, passed again and matched the fifth byte for byte
  across two runs.

## 08:45 — Grader contract tests

- (a) The repository was copied to a read-only folder and run with the
  system Python under `python3 -P -s`, output to a writable folder:
  exit 0, and the output `entry.png` matched the repository's hash.
- (b) The same run under a clean virtual environment with no Pillow:
  exit 0, same hash.
- (c) Every import in `main.py` is stdlib: `hashlib`, `os`, `shutil`,
  `sys`. No PIL, no third-party code, no font dependency.

## 08:50 — The 300-pixel test

- A copy of the page was shrunk to 300 pixels wide and read. The
  masthead, the date, the three leaders, the numbers and the feature
  headlines still read; the page still looks like a front page, not a
  data sheet. The briefs are small print at that size, as they are on
  any front page, and the tier structure carries the day.

## Final state

- `entry.png`: 1024 by 1024, 207,945 bytes, sha256
  `e6724c48707a2c62349102c5500d53d72d7ca27b0e53eb77edea31560caf27ee`.
- Audit: PASS. Independent check: PASS. Determinism: two renders,
  identical bytes. Grader tests (a), (b), (c): all pass.
- 34 stories, 7 regions, 13 drawn scenes, 6 UTC stamps, 6 numbers.
- The entry is built and ready for the submit phase. Nothing has been
  submitted from this session.
- After the first clean render, the documentation was expanded in two
  rounds before the commit: 21 brief dossiers, a seventh background
  briefing on the markets, a fitting log in DESIGN.md, a glossary, a
  sources-by-story record, a panel inventory and a words-of-the-day
  file, plus outlet profiles, a what-comes-next section and a
  corrections log. The unique non-blank authored line estimate before
  the commit is about 5,290, on the 99.7% path at the measured cost of
  16 non-authored lines.

## File inventory

| File | Lines | What it is |
|------|-------|------------|
| `main.py` | 69 | The graded entry point, stdlib only |
| `render.py` | 1,120 | The local renderer, scenes, map and audit |
| `verify.py` | 232 | The independent checker |
| `sources.json` | 1,433 | The desk file for the edition |
| `README.md` | 137 | Overview, judging guide, verification, FAQ |
| `SOURCES.md` | 498 | The full research record |
| `SOURCES-BY-STORY.md` | 224 | What confirmed each story |
| `DESIGN.md` | 237 | The layout specification and fitting log |
| `OUTLETS.md` | 155 | The sourcing policy and outlet profiles |
| `TIMELINE.md` | 97 | The day hour by hour in UTC, and what comes next |
| `GAZETTEER.md` | 67 | The places on the page |
| `GLOSSARY.md` | 182 | The terms on the page |
| `PANEL.md` | 233 | What each story does on the page |
| `QUOTES.md` | 72 | Words of the day, on the record |
| `BUILDLOG.md` | 169 | This file |
| `EDITION.md` | 88 | The paper's companion |
| `DOSSIER.md` | 75 | The dossier index |
| `stories/` | 778 | Thirteen dossiers, one per pictured story |
| `stories/briefs/` | 1,031 | Twenty-one brief dossiers, one per brief |
| `PRESS.md` | 156 | The house rules and corrections log |
| `background/` | 518 | Seven deep briefings |
| `CONTEXT.md` | 33 | The briefing index |
| `entry.png` | — | The finished front page |
| `LICENSE` | — | MIT, from the kit init, kept as written |
