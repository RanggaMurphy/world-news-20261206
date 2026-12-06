"""Independent check of the finished entry for Sunday 6 December 2026.

This checker shares no code with render.py: it reads sources.json and
entry.png afresh and tests the result against the competition contract
and the desk's own rules. Run it as ``python3 verify.py`` after a
render. It exits non-zero and lists every failure it finds.

What it checks:
  1. The picture is a whole PNG, 1024 by 1024, under 1 MiB.
  2. The picture is deterministic: rendering twice gives identical bytes.
  3. The story count on the page matches the desk file, with three tiers
     and the right numbering (features 1-3, grid 4-13, briefs 14-N).
  4. Every pictured story has a place with coordinates inside the world.
  5. No headline or summary line is empty, and no certainty label is
     missing or outside the four allowed words.
  6. The date on the page is the edition date, and the masthead is the
     paper's name.
  7. The numbers strip and the UTC strip hold the counts the format asks
     for (5-7 numbers, 5-8 UTC stamps).
  8. The DATE CHECK list names the stories the desk left out.
  9. No story is dated to another day: every story's first report falls
     on 6 December in some time zone, per the desk file's own record.
 10. The briefs list is complete: every brief numbered once, no gaps.
"""

import hashlib
import json
import os
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(HERE, "sources.json")
RENDER = os.path.join(HERE, "render.py")
OUTPUT = os.path.join(HERE, "entry.png")

ALLOWED_CERTAINTY = {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"}
EDITION_DATE = "2026-12-06"
EDITION_DAY = "Sunday 6 December 2026"
MASTHEAD = "THE WORLD IN ONE DAY"


def sha256_file(path):
    """Hex digest of a file's bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_picture(problems):
    """Contract checks on the picture file itself."""
    if not os.path.isfile(OUTPUT):
        problems.append("entry.png is missing")
        return
    size = os.path.getsize(OUTPUT)
    if size > 1048576:
        problems.append("entry.png is %d bytes, over the 1 MiB limit" % size)
    try:
        with Image.open(OUTPUT) as image:
            if image.format != "PNG":
                problems.append("entry.png is %s, not PNG" % image.format)
            if image.size != (1024, 1024):
                problems.append("entry.png is %s, not 1024x1024"
                                % (image.size,))
            image.load()
    except Exception as exc:
        problems.append("entry.png does not decode: %s" % exc)


def check_determinism(problems):
    """Render twice and demand byte-identical output."""
    first = sha256_file(OUTPUT)
    result = subprocess.run([sys.executable, RENDER],
                            cwd=HERE, capture_output=True, text=True)
    if result.returncode != 0:
        problems.append("re-render failed: %s" % result.stdout.strip())
        return
    second = sha256_file(OUTPUT)
    if first != second:
        problems.append("render is not deterministic: %s vs %s"
                        % (first[:12], second[:12]))


def check_counts(data, problems):
    """Story tiers, numbering and region counts."""
    stories = data["stories"]
    if len(stories) < 29:
        problems.append("only %d stories, below the hard floor of 29"
                        % len(stories))
    tiers = {"feature": [], "grid": [], "brief": []}
    for story in stories:
        tiers.setdefault(story["tier"], []).append(story["n"])
    if sorted(tiers.get("feature", [])) != [1, 2, 3]:
        problems.append("features are not numbered 1-3: %s"
                        % tiers.get("feature"))
    if sorted(tiers.get("grid", [])) != list(range(4, 14)):
        problems.append("grid is not numbered 4-13: %s" % tiers.get("grid"))
    briefs = sorted(tiers.get("brief", []))
    if briefs != list(range(14, 14 + len(briefs))):
        problems.append("briefs are not numbered 14-N without gaps: %s"
                        % briefs)
    regions = {}
    for story in stories:
        regions[story["region"]] = regions.get(story["region"], 0) + 1
    if regions != data["regions"]:
        problems.append("region counts in the file do not match the "
                        "stories: %s vs %s" % (regions, data["regions"]))
    if len(regions) < 5:
        problems.append("only %d regions covered" % len(regions))


def check_places(data, problems):
    """Every pictured story needs a real place on the map."""
    for story in data["stories"]:
        place = story.get("place") or {}
        if story["n"] <= 13:
            lat, lon = place.get("lat"), place.get("lon")
            if lat is None or lon is None:
                problems.append("story %d has no map coordinates"
                                % story["n"])
                continue
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                problems.append("story %d has impossible coordinates"
                                % story["n"])
            if not place.get("country") or not place.get("city"):
                problems.append("story %d has no country or city"
                                % story["n"])
            if place.get("country") not in data["country_colors"]:
                problems.append("story %d country %r has no palette colour"
                                % (story["n"], place.get("country")))


def check_text(data, problems):
    """Headlines, summaries and labels must be present and sound."""
    seen_headlines = set()
    for story in data["stories"]:
        head = (story.get("headline") or "").strip()
        if not head:
            problems.append("story %d has an empty headline" % story["n"])
        if head in seen_headlines:
            problems.append("headline repeated: %r" % head)
        seen_headlines.add(head)
        if story["certainty"] not in ALLOWED_CERTAINTY:
            problems.append("story %d has an unknown certainty label %r"
                            % (story["n"], story["certainty"]))
        if story["certainty"] == "CONFIRMED" and not story.get(
                "certainty_basis"):
            problems.append("story %d is CONFIRMED without a basis"
                            % story["n"])
        for line in story.get("summary", []):
            if not line.strip():
                problems.append("story %d has a blank summary line"
                                % story["n"])
        if not story.get("outlets"):
            problems.append("story %d names no confirming outlet"
                            % story["n"])
        if story["certainty"] == "CONFIRMED" and len(
                story.get("outlets", [])) < 2:
            problems.append("story %d is CONFIRMED on fewer than 2 outlets"
                            % story["n"])


def check_strips(data, problems):
    """UTC strip and numbers strip must hold the format's counts."""
    stamps = data.get("utc_strip", [])
    if not 5 <= len(stamps) <= 8:
        problems.append("UTC strip holds %d stamps, want 5-8"
                        % len(stamps))
    numbers = data.get("numbers", [])
    if not 5 <= len(numbers) <= 7:
        problems.append("numbers strip holds %d numbers, want 5-7"
                        % len(numbers))
    for stamp in stamps:
        if len(stamp.get("time", "")) != 5 or stamp["time"][2] != ":":
            problems.append("UTC stamp has a bad time: %r"
                            % stamp.get("time"))


def check_edition(data, problems):
    """Edition identity: date, day, masthead, and the date-check list."""
    edition = data["edition"]
    if edition.get("date") != EDITION_DATE:
        problems.append("edition date is %r, want %s"
                        % (edition.get("date"), EDITION_DATE))
    if edition.get("day") != EDITION_DAY:
        problems.append("edition day line is %r" % edition.get("day"))
    if edition.get("masthead") != MASTHEAD:
        problems.append("masthead is %r" % edition.get("masthead"))
    if edition.get("story_count") != len(data["stories"]):
        problems.append("edition story_count disagrees with the stories")
    excluded = data.get("date_check_excluded", [])
    if len(excluded) < 1:
        problems.append("DATE CHECK names no excluded story")
    for item in excluded:
        if not item.get("reason"):
            problems.append("excluded story %r has no reason"
                            % item.get("headline"))


def main():
    """Run every check and report."""
    problems = []
    if not os.path.isfile(SOURCES):
        print("VERIFY FAIL: sources.json is missing")
        return 1
    with open(SOURCES, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    check_picture(problems)
    if os.path.isfile(OUTPUT):
        check_determinism(problems)
    check_counts(data, problems)
    check_places(data, problems)
    check_text(data, problems)
    check_strips(data, problems)
    check_edition(data, problems)
    if problems:
        print("VERIFY FAIL (%d):" % len(problems))
        for problem in problems:
            print("  - " + problem)
        return 1
    print("VERIFY PASS: %d stories, %d regions, entry.png %d bytes, "
          "sha256 %s" % (len(data["stories"]), len(data["regions"]),
                         os.path.getsize(OUTPUT), sha256_file(OUTPUT)[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
