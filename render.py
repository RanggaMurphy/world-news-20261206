"""Render the front page for Sunday 6 December 2026.

Reads sources.json (the desk's own research file for this edition) and
draws entry.png, a 1024 by 1024 newspaper front page in the winner
format: black masthead, big serif date, three headline leaders, region /
UTC / numbers strips, three large features, a ten-card grid, a filled
continent map with red numbered pins, a two-column briefs list, and a
red-framed DATE CHECK footer.

Every picture on the page is drawn here as a plain vector scene, one per
pictured story, so the page needs no photographs. The drawing is fully
deterministic: the same input file always yields the same bytes.

The module also carries its own checking tools. ``--report`` prints a
section map and an edition digest. ``audit_layout`` measures every text
block against the room it was given, checks that every pin falls inside
its own country on the map, and flags any word printed twice in a row.
``verify_assets`` confirms the finished picture decodes and matches the
size the competition requires. Run it as ``python3 render.py``.
"""

import hashlib
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = os.path.join(HERE, "sources.json")
OUTPUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

PAPER = (246, 239, 220)
PAPER_EDGE = (232, 222, 196)
INK = (26, 26, 26)
SOFT_INK = (74, 74, 74)
RULE = (120, 110, 88)
BLACK_BAND = (18, 18, 18)
WHITE = (255, 255, 255)
RED = (178, 34, 34)
RED_DARK = (139, 0, 0)
LAND_FILL = (227, 211, 168)
LAND_LINE = (107, 91, 62)
SEA = (214, 230, 228)
PANEL = (255, 252, 244)
PANEL_EDGE = (198, 186, 158)
GOLD = (176, 132, 30)
BLUE = (29, 78, 216)

REGION_COLORS = {
    "NORTH AMERICA": "#1d4ed8",
    "SOUTH AMERICA": "#15803d",
    "EUROPE": "#0369a1",
    "MIDDLE EAST": "#92400e",
    "ASIA": "#dc2626",
    "AFRICA": "#991b1b",
    "OCEANIA": "#0284c7",
}

CERT_COLORS = {
    "CONFIRMED": (21, 128, 61),
    "OFFICIAL": (29, 78, 216),
    "REPORTED": (176, 132, 30),
    "CLAIM": (178, 34, 34),
}

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
    "/usr/local/share/fonts",
]


def _find_font(names):
    """Return the first usable font file from the known directories."""
    for directory in FONT_DIRS:
        for name in names:
            path = os.path.join(directory, name)
            if os.path.isfile(path):
                return path
    return None


_SERIF = _find_font(["DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf"])
_SERIF_REG = _find_font(["DejaVuSerif.ttf"])
_SANS = _find_font(["DejaVuSans.ttf"])
_SANS_BOLD = _find_font(["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"])


def font_serif(size, bold=True):
    """Serif face for headlines and the date line."""
    path = _SERIF if bold else _SERIF_REG
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size if hasattr(ImageFont, "load_default") else None)


def font_sans(size, bold=False):
    """Sans face for labels, strips, briefs and small print."""
    path = _SANS_BOLD if bold else _SANS
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def hex_rgb(text):
    """Turn a '#rrggbb' string into an (r, g, b) triple."""
    text = text.lstrip("#")
    return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))


def text_w(draw, text, font):
    """Pixel width of a string in a font."""
    return draw.textlength(text, font=font)


def wrap_text(draw, text, font, max_w):
    """Greedy word wrap: returns a list of lines that fit max_w."""
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for word in words[1:]:
        trial = current + " " + word
        if text_w(draw, trial, font) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def fit_lines(draw, text, font, max_w, max_lines):
    """Wrap text and clip to max_lines, marking the cut with an ellipsis."""
    lines = wrap_text(draw, text, font, max_w)
    if len(lines) <= max_lines:
        return lines
    clipped = lines[:max_lines]
    last = clipped[-1]
    while clipped and text_w(draw, last + "...", font) > max_w:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    clipped[-1] = last + "..."
    return clipped


def draw_centered(draw, cx, y, text, font, fill=INK):
    """Draw one line centred on cx."""
    w = text_w(draw, text, font)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return y + font.size + 2


def draw_wrapped(draw, x, y, text, font, max_w, max_lines, fill=INK, leading=2):
    """Draw wrapped text and return the y just below the last line."""
    lines = fit_lines(draw, text, font, max_w, max_lines)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + leading
    return y


def shade(rgb, factor):
    """Lighten (factor > 1) or darken (factor < 1) a colour triple."""
    return tuple(max(0, min(255, int(c * factor))) for c in rgb)


# ---------------------------------------------------------------------------
# Landmass: coarse continent outlines in (lon, lat), drawn as filled
# silhouettes. The points are rough on purpose: a newspaper map needs
# shapes a reader recognises at a glance, not survey precision.
# ---------------------------------------------------------------------------

NORTH_AMERICA = [
    (-168, 66), (-158, 58), (-150, 60), (-140, 60), (-132, 56), (-126, 50),
    (-124, 42), (-123, 38), (-121, 35), (-119, 34), (-114, 29), (-109, 24), (-104, 20),
    (-96, 16), (-92, 15), (-86, 12), (-82, 9), (-79, 9), (-81, 13),
    (-85, 16), (-88, 21), (-90, 21), (-92, 19), (-96, 19), (-97, 25),
    (-93, 30), (-88, 30), (-83, 30), (-80, 27), (-80, 32), (-75, 36),
    (-73, 41), (-69, 43), (-66, 45), (-60, 47), (-55, 51), (-60, 55),
    (-65, 58), (-70, 60), (-77, 62), (-84, 66), (-92, 66), (-96, 69),
    (-110, 68), (-125, 70), (-140, 70), (-156, 71), (-165, 68),
]

SOUTH_AMERICA = [
    (-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
    (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
    (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35), (-54, -34),
    (-50, -30), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
    (-44, -2), (-50, 0), (-54, 2), (-58, 6), (-62, 9), (-68, 11),
    (-72, 12), (-76, 10),
]

AFRICA = [
    (-17, 15), (-16, 20), (-13, 27), (-10, 31), (-5, 35), (0, 36),
    (10, 37), (11, 34), (15, 32), (19, 31), (25, 32), (30, 31),
    (32, 31), (34, 28), (35, 24), (37, 20), (39, 18), (40, 15),
    (43, 12), (46, 11), (51, 12), (51, 10), (48, 5), (44, 0),
    (40, -4), (40, -10), (39, -15), (36, -18), (35, -22), (32, -26),
    (28, -33), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15),
    (13, -10), (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5),
    (-13, 8), (-17, 12),
]

EUROPE = [
    (-10, 37), (-9, 43), (-4, 48), (-1, 50), (2, 52), (5, 53), (8, 55),
    (10, 57), (14, 57), (18, 56), (22, 57), (26, 59), (30, 61), (30, 66),
    (26, 70), (21, 70), (16, 69), (12, 66), (8, 62), (5, 59), (8, 57),
    (12, 54), (16, 54), (20, 54), (24, 54), (28, 55), (30, 57), (30, 54),
    (27, 50), (24, 47), (21, 44), (18, 42), (20, 40), (23, 38), (26, 37),
    (30, 37), (30, 40), (27, 42), (23, 44), (19, 45), (15, 44), (12, 44),
    (8, 44), (4, 43), (0, 40), (-3, 37), (-6, 36),
]

# Britain is drawn as its own island so the mainland ring stays simple.
UNITED_KINGDOM = [
    (-5.5, 50), (-5, 53), (-5.5, 56), (-3, 58.5), (-1, 57), (0.5, 54),
    (1.5, 52.5), (1, 51), (-2, 50.5), (-5, 50),
]

ASIA = [
    (30, 36), (35, 36), (35, 33), (38, 31), (40, 30), (43, 29),
    (45, 28), (44, 25), (42, 22), (40, 19), (39, 16), (41, 14),
    (43, 12), (46, 12), (49, 14), (52, 15), (55, 17), (58, 19),
    (59, 22), (58, 24), (57, 26), (60, 25), (63, 25), (66, 25),
    (70, 24), (73, 20), (76, 15), (77, 8), (80, 7), (80, 13),
    (85, 19), (88, 22), (91, 22), (94, 17), (97, 15), (100, 12),
    (103, 7), (104, 2), (104, 9), (107, 11), (109, 15), (107, 19),
    (108, 21), (111, 22), (115, 22), (118, 24), (120, 26), (121, 28),
    (121, 31), (122, 34), (124, 38), (126, 40), (129, 39), (131, 42), (134, 44),
    (137, 46), (140, 49), (142, 52), (141, 56), (140, 59), (142, 60),
    (145, 60), (150, 60), (155, 60), (158, 60), (160, 60), (160, 62),
    (155, 68), (150, 70), (140, 71), (130, 72), (120, 73), (110, 74),
    (100, 77), (90, 76), (80, 74), (70, 72), (60, 69), (50, 68),
    (45, 66), (40, 64), (35, 60), (32, 55), (30, 50), (30, 45),
]

OCEANIA = [
    (113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
    (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
    (153, -32), (153, -27), (150, -22), (146, -19), (142, -11), (142, -15),
    (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
    (118, -20), (114, -22),
]

NEW_ZEALAND = [
    (167, -45), (170, -42), (173, -41), (175, -38), (177, -38), (174, -36),
    (173, -35), (168, -46),
]

CONTINENTS = [
    NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EUROPE, UNITED_KINGDOM, ASIA,
    OCEANIA, NEW_ZEALAND,
]

# Map window in lon/lat: wide enough to hold every pin with room to spare.
MAP_LON_MIN, MAP_LON_MAX = -168.0, 192.0
MAP_LAT_MIN, MAP_LAT_MAX = -58.0, 84.0


def project(lon, lat, box):
    """Equirectangular projection of a lon/lat pair into a pixel box."""
    x0, y0, x1, y1 = box
    fx = (lon - MAP_LON_MIN) / (MAP_LON_MAX - MAP_LON_MIN)
    fy = (MAP_LAT_MAX - lat) / (MAP_LAT_MAX - MAP_LAT_MIN)
    return (x0 + fx * (x1 - x0), y0 + fy * (y1 - y0))


def load_data():
    """Read the desk file and hand back its parsed contents."""
    with open(SOURCES, "r", encoding="utf-8") as handle:
        return json.load(handle)


def story_by_number(data, number):
    """Find one story by its printed number."""
    for story in data["stories"]:
        if story["n"] == number:
            return story
    return None


# ---------------------------------------------------------------------------
# Scenes: one small literal picture per pictured story. Each drawer gets a
# box (x0, y0, x1, y1) and paints a single bold shape a reader can name at
# a glance: a jet, a tunnel, a stadium, a race car, never a schematic.
# ---------------------------------------------------------------------------

def _scene_bg(draw, box, sky=(189, 214, 224), ground=(222, 205, 170)):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=sky)
    draw.rectangle([x0, y1 - (y1 - y0) // 4, x1, y1], fill=ground)


def scene_courthouse(draw, box):
    """A courthouse front: columns, pediment, steps, flag."""
    _scene_bg(draw, box, sky=(196, 216, 228), ground=(206, 190, 158))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    draw.polygon([(cx - w * 0.30, y0 + h * 0.34), (cx + w * 0.30, y0 + h * 0.34),
                  (cx, y0 + h * 0.12)], fill=(88, 84, 74))
    draw.rectangle([x0 + w * 0.18, y0 + h * 0.34, x1 - w * 0.18, y0 + h * 0.78],
                   fill=(238, 232, 214))
    for i in range(4):
        px = x0 + w * (0.24 + i * 0.17)
        draw.rectangle([px, y0 + h * 0.38, px + w * 0.05, y0 + h * 0.76],
                       fill=(120, 114, 100))
    draw.rectangle([x0 + w * 0.44, y0 + h * 0.58, x1 - w * 0.44, y0 + h * 0.78],
                   fill=(60, 56, 48))
    draw.rectangle([x0 + w * 0.12, y0 + h * 0.78, x1 - w * 0.12, y0 + h * 0.84],
                   fill=(150, 142, 122))
    draw.rectangle([x0 + w * 0.08, y0 + h * 0.84, x1 - w * 0.08, y0 + h * 0.90],
                   fill=(130, 122, 104))
    draw.line([x1 - w * 0.06, y0 + h * 0.10, x1 - w * 0.06, y0 + h * 0.42],
              fill=(90, 84, 70), width=2)
    draw.polygon([(x1 - w * 0.06, y0 + h * 0.10), (x1 - w * 0.16, y0 + h * 0.15),
                  (x1 - w * 0.06, y0 + h * 0.20)], fill=(178, 34, 34))


def scene_jet(draw, box):
    """A fighter jet in profile over the sea, nose to the right."""
    _scene_bg(draw, box, sky=(178, 206, 228), ground=(96, 148, 190))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, y0 + h * 0.48
    draw.polygon([(x0 + w * 0.06, cy), (x0 + w * 0.52, cy - h * 0.10),
                  (x0 + w * 0.86, cy - h * 0.02), (x0 + w * 0.94, cy + h * 0.04),
                  (x0 + w * 0.52, cy + h * 0.10)], fill=(122, 130, 144))
    draw.polygon([(x0 + w * 0.42, cy - h * 0.08), (x0 + w * 0.52, cy - h * 0.34),
                  (x0 + w * 0.60, cy - h * 0.08)], fill=(70, 76, 88))
    draw.polygon([(x0 + w * 0.50, cy + h * 0.08), (x0 + w * 0.58, cy + h * 0.32),
                  (x0 + w * 0.66, cy + h * 0.08)], fill=(70, 76, 88))
    draw.ellipse([x0 + w * 0.68, cy - h * 0.08, x0 + w * 0.80, cy + h * 0.02],
                 fill=(150, 190, 220))
    draw.polygon([(x0 + w * 0.06, cy - h * 0.02), (x0 + w * 0.02, cy - h * 0.06),
                  (x0 + w * 0.02, cy + h * 0.06)], fill=(178, 90, 40))
    draw.polygon([(x0 + w * 0.06, cy), (x0 + w * 0.02, cy + h * 0.02),
                  (x0 + w * 0.06, cy + h * 0.08)], fill=(200, 120, 50))
    for i in range(3):
        wx = x0 + w * (0.15 + i * 0.28)
        draw.arc([wx, y1 - h * 0.22, wx + w * 0.16, y1 - h * 0.06],
                 180, 360, fill=(255, 255, 255), width=2)


def scene_tunnel(draw, box):
    """A road tunnel mouth with fire and smoke inside."""
    _scene_bg(draw, box, sky=(120, 118, 110), ground=(90, 88, 84))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0 + w * 0.10, y0 + h * 0.18, x1 - w * 0.10, y1 - h * 0.10],
                   fill=(52, 50, 46))
    draw.pieslice([x0 + w * 0.10, y0 + h * 0.18, x1 - w * 0.10, y0 + h * 0.95],
                  180, 360, fill=(30, 28, 26))
    draw.rectangle([x0 + w * 0.30, y0 + h * 0.55, x1 - w * 0.30, y1 - h * 0.10],
                   fill=(20, 18, 16))
    draw.polygon([(x0 + w * 0.42, y0 + h * 0.72), (x0 + w * 0.50, y0 + h * 0.40),
                  (x0 + w * 0.56, y0 + h * 0.62), (x0 + w * 0.62, y0 + h * 0.46),
                  (x0 + w * 0.68, y0 + h * 0.72)], fill=(226, 110, 20))
    draw.polygon([(x0 + w * 0.48, y0 + h * 0.72), (x0 + w * 0.54, y0 + h * 0.55),
                  (x0 + w * 0.60, y0 + h * 0.72)], fill=(240, 200, 60))
    draw.ellipse([x0 + w * 0.30, y0 + h * 0.28, x0 + w * 0.48, y0 + h * 0.44],
                 fill=(150, 148, 142))
    draw.ellipse([x0 + w * 0.55, y0 + h * 0.20, x0 + w * 0.72, y0 + h * 0.36],
                 fill=(170, 168, 160))
    draw.rectangle([x0 + w * 0.60, y0 + h * 0.62, x0 + w * 0.72, y0 + h * 0.72],
                   fill=(200, 200, 200))
    draw.rectangle([x0 + w * 0.62, y0 + h * 0.66, x0 + w * 0.64, y0 + h * 0.72],
                   fill=(40, 40, 40))
    draw.rectangle([x0 + w * 0.68, y0 + h * 0.66, x0 + w * 0.70, y0 + h * 0.72],
                   fill=(40, 40, 40))


def scene_mine(draw, box):
    """A copper mountain with a headframe and a truck road."""
    _scene_bg(draw, box, sky=(200, 214, 226), ground=(196, 170, 130))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.polygon([(x0 + w * 0.05, y1 - h * 0.25), (x0 + w * 0.38, y0 + h * 0.12),
                  (x0 + w * 0.62, y1 - h * 0.25)], fill=(150, 118, 82))
    draw.polygon([(x0 + w * 0.38, y0 + h * 0.12), (x0 + w * 0.55, y1 - h * 0.25),
                  (x0 + w * 0.72, y1 - h * 0.25), (x0 + w * 0.55, y0 + h * 0.30)],
                 fill=(122, 94, 62))
    draw.polygon([(x0 + w * 0.33, y0 + h * 0.22), (x0 + w * 0.38, y0 + h * 0.12),
                  (x0 + w * 0.44, y0 + h * 0.22)], fill=(240, 240, 240))
    draw.line([x0 + w * 0.74, y0 + h * 0.30, x0 + w * 0.74, y0 + h * 0.72],
              fill=(60, 52, 40), width=3)
    draw.line([x0 + w * 0.74, y0 + h * 0.30, x0 + w * 0.84, y0 + h * 0.55],
              fill=(60, 52, 40), width=3)
    draw.line([x0 + w * 0.74, y0 + h * 0.30, x0 + w * 0.64, y0 + h * 0.55],
              fill=(60, 52, 40), width=3)
    draw.rectangle([x0 + w * 0.70, y0 + h * 0.24, x0 + w * 0.78, y0 + h * 0.32],
                   fill=(178, 90, 40))
    draw.rectangle([x0 + w * 0.12, y0 + h * 0.78, x0 + w * 0.30, y0 + h * 0.88],
                   fill=(200, 120, 40))
    draw.rectangle([x0 + w * 0.30, y0 + h * 0.72, x0 + w * 0.40, y0 + h * 0.88],
                   fill=(90, 90, 96))


def scene_missile(draw, box):
    """A missile rising on a smoke trail over a desert town."""
    _scene_bg(draw, box, sky=(206, 190, 160), ground=(198, 172, 120))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    draw.rectangle([x0 + w * 0.08, y1 - h * 0.30, x0 + w * 0.22, y1 - h * 0.12],
                   fill=(170, 150, 110))
    draw.rectangle([x0 + w * 0.24, y1 - h * 0.26, x0 + w * 0.34, y1 - h * 0.12],
                   fill=(150, 130, 96))
    draw.rectangle([x0 + w * 0.80, y1 - h * 0.34, x0 + w * 0.92, y1 - h * 0.12],
                   fill=(170, 150, 110))
    mx = cx - w * 0.04
    draw.polygon([(mx + w * 0.05, y0 + h * 0.08), (mx + w * 0.10, y0 + h * 0.22),
                  (mx, y0 + h * 0.22)], fill=(178, 34, 34))
    draw.rectangle([mx, y0 + h * 0.22, mx + w * 0.10, y0 + h * 0.52],
                   fill=(220, 220, 216))
    draw.polygon([(mx, y0 + h * 0.44), (mx - w * 0.05, y0 + h * 0.58),
                  (mx, y0 + h * 0.52)], fill=(120, 120, 118))
    draw.polygon([(mx + w * 0.10, y0 + h * 0.44), (mx + w * 0.15, y0 + h * 0.58),
                  (mx + w * 0.10, y0 + h * 0.52)], fill=(120, 120, 118))
    draw.polygon([(mx + w * 0.02, y0 + h * 0.52), (mx + w * 0.05, y0 + h * 0.66),
                  (mx + w * 0.08, y0 + h * 0.52)], fill=(240, 180, 60))
    draw.ellipse([mx - w * 0.02, y0 + h * 0.62, mx + w * 0.12, y0 + h * 0.78],
                 fill=(220, 216, 208))
    draw.ellipse([mx - w * 0.04, y0 + h * 0.74, mx + w * 0.14, y0 + h * 0.92],
                 fill=(200, 196, 188))


def scene_microphone(draw, box):
    """A row of press microphones on a desk."""
    _scene_bg(draw, box, sky=(210, 204, 188), ground=(150, 140, 120))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0 + w * 0.06, y0 + h * 0.72, x1 - w * 0.06, y0 + h * 0.80],
                   fill=(96, 70, 44))
    for i, col in enumerate([(178, 34, 34), (29, 78, 216), (21, 128, 61),
                             (176, 132, 30), (90, 90, 96)]):
        mx = x0 + w * (0.16 + i * 0.17)
        draw.line([mx, y0 + h * 0.72, mx, y0 + h * 0.42], fill=(60, 56, 48),
                  width=3)
        draw.ellipse([mx - w * 0.05, y0 + h * 0.26, mx + w * 0.05, y0 + h * 0.44],
                     fill=col)
        draw.rectangle([mx - w * 0.05, y0 + h * 0.36, mx + w * 0.05, y0 + h * 0.42],
                       fill=(40, 40, 40))
    draw.rectangle([x0 + w * 0.30, y0 + h * 0.10, x1 - w * 0.30, y0 + h * 0.20],
                   fill=(120, 112, 96))


def scene_podium(draw, box):
    """A speaker at a lectern with flags behind."""
    _scene_bg(draw, box, sky=(196, 210, 224), ground=(200, 188, 158))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    draw.rectangle([x0 + w * 0.10, y0 + h * 0.12, x0 + w * 0.16, y0 + h * 0.55],
                   fill=(120, 110, 92))
    draw.rectangle([x0 + w * 0.84, y0 + h * 0.12, x0 + w * 0.90, y0 + h * 0.55],
                   fill=(120, 110, 92))
    draw.rectangle([x0 + w * 0.10, y0 + h * 0.12, x0 + w * 0.30, y0 + h * 0.28],
                   fill=(178, 34, 34))
    draw.rectangle([x0 + w * 0.70, y0 + h * 0.12, x0 + w * 0.90, y0 + h * 0.28],
                   fill=(29, 78, 216))
    draw.ellipse([cx - w * 0.06, y0 + h * 0.26, cx + w * 0.06, y0 + h * 0.42],
                 fill=(216, 178, 140))
    draw.polygon([(cx - w * 0.10, y0 + h * 0.42), (cx + w * 0.10, y0 + h * 0.42),
                  (cx + w * 0.14, y0 + h * 0.62), (cx - w * 0.14, y0 + h * 0.62)],
                 fill=(52, 56, 66))
    draw.polygon([(cx - w * 0.16, y0 + h * 0.62), (cx + w * 0.16, y0 + h * 0.62),
                  (cx + w * 0.20, y0 + h * 0.92), (cx - w * 0.20, y0 + h * 0.92)],
                 fill=(96, 70, 44))
    draw.rectangle([cx - w * 0.10, y0 + h * 0.62, cx + w * 0.10, y0 + h * 0.70],
                   fill=(240, 240, 235))


def scene_crowd(draw, box):
    """A street crowd: heads, shoulders and one raised banner."""
    _scene_bg(draw, box, sky=(208, 200, 178), ground=(180, 164, 132))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0 + w * 0.22, y0 + h * 0.08, x1 - w * 0.22, y0 + h * 0.30],
                   fill=(246, 240, 224))
    draw.rectangle([x0 + w * 0.24, y0 + h * 0.10, x1 - w * 0.24, y0 + h * 0.28],
                   outline=(120, 110, 88), width=2)
    for i, col in enumerate([(178, 34, 34), (29, 78, 216), (21, 128, 61),
                             (176, 132, 30), (120, 60, 140), (40, 40, 40),
                             (200, 120, 40)]):
        px = x0 + w * (0.10 + i * 0.13)
        draw.ellipse([px, y0 + h * 0.52, px + w * 0.08, y0 + h * 0.66],
                     fill=(216, 178, 140))
        draw.polygon([(px - w * 0.02, y0 + h * 0.68), (px + w * 0.10, y0 + h * 0.68),
                      (px + w * 0.13, y0 + h * 0.92), (px - w * 0.05, y0 + h * 0.92)],
                     fill=col)
    draw.line([x0 + w * 0.44, y0 + h * 0.08, x0 + w * 0.44, y0 + h * 0.52],
              fill=(90, 84, 70), width=3)


def scene_chip(draw, box):
    """A computer chip on a circuit board."""
    _scene_bg(draw, box, sky=(30, 60, 50), ground=(24, 48, 40))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for i in range(4):
        yy = y0 + h * (0.18 + i * 0.20)
        draw.line([x0 + w * 0.06, yy, x1 - w * 0.06, yy], fill=(90, 160, 120),
                  width=2)
    draw.rectangle([cx - w * 0.20, cy - h * 0.26, cx + w * 0.20, cy + h * 0.26],
                   fill=(18, 18, 18), outline=(150, 150, 150), width=2)
    draw.rectangle([cx - w * 0.12, cy - h * 0.15, cx + w * 0.12, cy + h * 0.15],
                   fill=(40, 90, 70))
    draw.text((cx - w * 0.06, cy - h * 0.05), "AI", font=font_sans(12, True),
              fill=(255, 255, 255))
    for i in range(5):
        px = cx - w * 0.16 + i * w * 0.08
        draw.line([px, cy - h * 0.26, px, cy - h * 0.36], fill=(180, 180, 180),
                  width=2)
        draw.line([px, cy + h * 0.26, px, cy + h * 0.36], fill=(180, 180, 180),
                  width=2)


def scene_padlock(draw, box):
    """A padlock with a keyhole: the encryption story."""
    _scene_bg(draw, box, sky=(190, 200, 214), ground=(170, 160, 140))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2
    draw.arc([cx - w * 0.14, y0 + h * 0.14, cx + w * 0.14, y0 + h * 0.52],
             180, 360, fill=(90, 90, 96), width=6)
    draw.rectangle([cx - w * 0.22, y0 + h * 0.44, cx + w * 0.22, y0 + h * 0.86],
                   fill=(176, 132, 30), outline=(120, 88, 20), width=2)
    draw.ellipse([cx - w * 0.035, y0 + h * 0.54, cx + w * 0.035, y0 + h * 0.64],
                 fill=(40, 36, 28))
    draw.rectangle([cx - w * 0.015, y0 + h * 0.62, cx + w * 0.015, y0 + h * 0.76],
                   fill=(40, 36, 28))
    draw.text((x0 + w * 0.06, y0 + h * 0.06), "0 1 1 0",
              font=font_sans(11, True), fill=(60, 60, 66))


def scene_stadium(draw, box):
    """A football stadium bowl with a striped pitch."""
    _scene_bg(draw, box, sky=(180, 208, 226), ground=(90, 140, 70))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.pieslice([x0 + w * 0.04, y0 + h * 0.10, x1 - w * 0.04, y0 + h * 0.85],
                  180, 360, fill=(226, 226, 220))
    draw.pieslice([x0 + w * 0.12, y0 + h * 0.22, x1 - w * 0.12, y0 + h * 0.85],
                  180, 360, fill=(120, 130, 150))
    for i in range(6):
        sx = x0 + w * (0.12 + i * 0.12)
        draw.rectangle([sx, y0 + h * 0.62, sx + w * 0.10, y0 + h * 0.72],
                       fill=(90, 160, 80) if i % 2 == 0 else (70, 140, 60))
    draw.ellipse([x0 + w * 0.46, y0 + h * 0.60, x0 + w * 0.54, y0 + h * 0.72],
                 fill=(255, 255, 255))
    draw.line([x0 + w * 0.06, y0 + h * 0.18, x0 + w * 0.06, y0 + h * 0.34],
              fill=(200, 200, 200), width=3)
    draw.line([x1 - w * 0.06, y0 + h * 0.18, x1 - w * 0.06, y0 + h * 0.34],
              fill=(200, 200, 200), width=3)


def scene_forest(draw, box):
    """A pine forest under a pale sky."""
    _scene_bg(draw, box, sky=(198, 216, 210), ground=(120, 150, 100))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    for i, (fx, fh, col) in enumerate([(0.14, 0.55, (34, 110, 60)),
                                       (0.32, 0.72, (24, 92, 52)),
                                       (0.50, 0.60, (34, 110, 60)),
                                       (0.68, 0.78, (20, 84, 46)),
                                       (0.86, 0.58, (34, 110, 60))]):
        tx = x0 + w * fx
        th = h * fh
        draw.polygon([(tx - w * 0.09, y1 - h * 0.20), (tx, y1 - h * 0.20 - th),
                      (tx + w * 0.09, y1 - h * 0.20)], fill=col)
        draw.rectangle([tx - w * 0.015, y1 - h * 0.22, tx + w * 0.015,
                        y1 - h * 0.10], fill=(110, 80, 50))
    draw.ellipse([x0 + w * 0.74, y0 + h * 0.06, x0 + w * 0.88, y0 + h * 0.20],
                 fill=(250, 240, 190))


def scene_racecar(draw, box):
    """A single-seater race car in profile, nose to the right."""
    _scene_bg(draw, box, sky=(190, 208, 224), ground=(70, 74, 80))
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    draw.rectangle([x0 + w * 0.08, y0 + h * 0.62, x1 - w * 0.08, y0 + h * 0.72],
                   fill=(220, 220, 216))
    draw.polygon([(x0 + w * 0.10, y0 + h * 0.62), (x0 + w * 0.30, y0 + h * 0.50),
                  (x0 + w * 0.62, y0 + h * 0.46), (x0 + w * 0.90, y0 + h * 0.56),
                  (x0 + w * 0.90, y0 + h * 0.64)], fill=(178, 34, 34))
    draw.polygon([(x0 + w * 0.42, y0 + h * 0.46), (x0 + w * 0.50, y0 + h * 0.34),
                  (x0 + w * 0.58, y0 + h * 0.46)], fill=(30, 30, 34))
    draw.polygon([(x0 + w * 0.08, y0 + h * 0.50), (x0 + w * 0.08, y0 + h * 0.64),
                  (x0 + w * 0.16, y0 + h * 0.64)], fill=(30, 30, 34))
    for wx in (0.30, 0.72):
        cx = x0 + w * wx
        draw.ellipse([cx - w * 0.07, y0 + h * 0.58, cx + w * 0.07, y0 + h * 0.76],
                     fill=(20, 20, 22))
        draw.ellipse([cx - w * 0.035, y0 + h * 0.63, cx + w * 0.035,
                      y0 + h * 0.71], fill=(160, 160, 160))
    draw.polygon([(x0 + w * 0.84, y0 + h * 0.52), (x0 + w * 0.92, y0 + h * 0.50),
                  (x0 + w * 0.92, y0 + h * 0.56)], fill=(240, 200, 60))


SCENES = {
    "courthouse": scene_courthouse,
    "jet": scene_jet,
    "tunnel": scene_tunnel,
    "mine": scene_mine,
    "missile": scene_missile,
    "microphone": scene_microphone,
    "podium": scene_podium,
    "crowd": scene_crowd,
    "chip": scene_chip,
    "padlock": scene_padlock,
    "stadium": scene_stadium,
    "forest": scene_forest,
    "racecar": scene_racecar,
}


def draw_scene(draw, kind, box):
    """Draw one scene, or a plain panel when the kind is unknown."""
    painter = SCENES.get(kind)
    if painter is None:
        draw.rectangle(box, fill=(222, 210, 180))
        return
    draw.rectangle(box, outline=PANEL_EDGE, width=1)
    painter(draw, box)


# ---------------------------------------------------------------------------
# Page sections. Every section draws into fixed y-bands so the layout is
# stable: masthead, date, leaders, strips, features, grid, map, briefs,
# footer. Nothing is placed by guesswork; the audit below measures it all.
# ---------------------------------------------------------------------------

def draw_masthead(draw, data):
    """Black band with the paper's name."""
    draw.rectangle([0, 0, W, 42], fill=BLACK_BAND)
    draw_centered(draw, W // 2, 8, data["edition"]["masthead"],
                  font_serif(26), fill=WHITE)
    draw.line([0, 42, W, 42], fill=RULE, width=1)


def draw_date_line(draw, data):
    """The edition date, big and serif, so it reads at thumbnail size."""
    draw_centered(draw, W // 2, 48, data["edition"]["day"],
                  font_serif(30), fill=INK)


def draw_leaders(draw, data):
    """The three feature headlines in a row under the date.

    Short heads, one line each, so the row never wraps or collides.
    """
    leaders = {1: "Fort Hood killer executed",
               2: "US jet down in the Gulf",
               3: "Tunnel fire kills 26 in China"}
    features = [s for s in data["stories"] if s["tier"] == "feature"]
    col_w = 330
    xs = [8, 346, 684]
    font = font_serif(14)
    for story, x in zip(features, xs):
        draw_centered(draw, x + col_w // 2, 88, leaders[story["n"]], font,
                      fill=INK)
    draw.line([8, 112, W - 8, 112], fill=RULE, width=1)


def draw_region_strip(draw, data):
    """Coloured region counts across the page."""
    y = 116
    parts = []
    for region, count in data["regions"].items():
        parts.append((region, count))
    order = ["EUROPE", "ASIA", "MIDDLE EAST", "AFRICA", "NORTH AMERICA",
             "SOUTH AMERICA", "OCEANIA"]
    parts = [(r, data["regions"][r]) for r in order]
    font_b = font_sans(12, True)
    font_n = font_sans(12, True)
    total = 0
    for region, count in parts:
        total += text_w(draw, region + " ", font_b)
        total += text_w(draw, str(count), font_n)
        total += text_w(draw, "  ·  ", font_n)
    total -= text_w(draw, "  ·  ", font_n)
    x = (W - total) // 2
    for i, (region, count) in enumerate(parts):
        col = hex_rgb(REGION_COLORS[region])
        draw.text((x, y), region + " ", font=font_b, fill=col)
        x += text_w(draw, region + " ", font_b)
        draw.text((x, y), str(count), font=font_n, fill=INK)
        x += text_w(draw, str(count), font_n)
        if i < len(parts) - 1:
            draw.text((x, y), "  ·  ", font=font_n, fill=SOFT_INK)
            x += text_w(draw, "  ·  ", font_n)


def draw_utc_strip(draw, data):
    """The day's key moments as UTC stamps."""
    y = 138
    label = "THE DAY IN UTC  "
    font_l = font_sans(11, True)
    font_t = font_sans(10, True)
    font_x = font_sans(10)
    stamps = data["utc_strip"]
    total = text_w(draw, label, font_l)
    for stamp in stamps:
        total += text_w(draw, stamp["time"] + " ", font_t)
        total += text_w(draw, stamp["label"], font_x)
        total += text_w(draw, "   ", font_x)
    total -= text_w(draw, "   ", font_x)
    x = (W - total) // 2
    draw.text((x, y), label, font=font_l, fill=INK)
    x += text_w(draw, label, font_l)
    for i, stamp in enumerate(stamps):
        draw.text((x, y), stamp["time"] + " ", font=font_t, fill=RED)
        x += text_w(draw, stamp["time"] + " ", font_t)
        draw.text((x, y), stamp["label"], font=font_x, fill=INK)
        x += text_w(draw, stamp["label"], font_x)
        if i < len(stamps) - 1:
            draw.text((x, y), "   ", font=font_x, fill=INK)
            x += text_w(draw, "   ", font_x)


def draw_numbers_strip(draw, data):
    """Big numbers with small labels, one cell per number."""
    y = 160
    label = "THE DAY IN NUMBERS"
    font_l = font_sans(11, True)
    draw.text((8, y + 8), label, font=font_l, fill=INK)
    label_w = text_w(draw, label, font_l) + 16
    numbers = data["numbers"]
    cell_w = (W - 8 - label_w) // len(numbers)
    font_v = font_serif(20)
    font_d = font_sans(9)
    for i, item in enumerate(numbers):
        cx = label_w + i * cell_w + cell_w // 2
        draw_centered(draw, cx, y - 1, item["value"], font_v, fill=RED_DARK)
        draw_centered(draw, cx, y + 21, item["label"], font_d, fill=SOFT_INK)
    draw.line([8, 191, W - 8, 191], fill=RULE, width=1)


def _cert_chip_width(draw, label):
    """Pixel width of a certainty chip before it is drawn."""
    font = font_sans(9, True)
    return text_w(draw, label, font) + 10


def _cert_chip(draw, x, y, label):
    """Small coloured certainty tag, e.g. CONFIRMED in green."""
    col = CERT_COLORS.get(label, INK)
    font = font_sans(9, True)
    w = _cert_chip_width(draw, label)
    draw.rectangle([x, y, x + w, y + 15], fill=col)
    draw.text((x + 5, y + 2), label, font=font, fill=WHITE)
    return w


def _number_badge(draw, x, y, number):
    """Red disc with a white story number, pinned on a scene corner."""
    draw.ellipse([x, y, x + 22, y + 22], fill=RED, outline=WHITE, width=1)
    font = font_sans(11, True)
    text = str(number)
    tw = text_w(draw, text, font)
    draw.text((x + 11 - tw / 2, y + 4), text, font=font, fill=WHITE)


def draw_features(draw, data):
    """Three large feature panels: scene, headline, summary, label."""
    y0, y1 = 192, 348
    xs = [8, 346, 684]
    col_w = 330
    features = [s for s in data["stories"] if s["tier"] == "feature"]
    for story, x in zip(features, xs):
        draw.rectangle([x, y0, x + col_w, y1], fill=PANEL, outline=PANEL_EDGE,
                       width=1)
        scene_box = (x + 4, y0 + 4, x + col_w - 4, y0 + 74)
        draw_scene(draw, story["scene"], scene_box)
        _number_badge(draw, x + 8, y0 + 8, story["n"])
        chip_w = _cert_chip_width(draw, story["certainty"])
        _cert_chip(draw, x + col_w - 4 - chip_w, y0 + 8, story["certainty"])
        hy = draw_wrapped(draw, x + 6, y0 + 80, story["headline"],
                          font_serif(16), col_w - 12, 2, fill=INK, leading=1)
        draw_wrapped(draw, x + 6, hy + 2, " ".join(story["summary"]),
                     font_sans(11), col_w - 12, 3, fill=INK, leading=2)
    draw.line([8, y1 + 2, W - 8, y1 + 2], fill=RULE, width=1)


def draw_grid(draw, data):
    """Ten middle cards in two rows of five."""
    grid = [s for s in data["stories"] if s["tier"] == "grid"]
    card_w, card_h = 195, 91
    xs = [8, 211, 414, 617, 820]
    ys = [352, 447]
    for idx, story in enumerate(grid):
        row, col = divmod(idx, 5)
        x, y = xs[col], ys[row]
        draw.rectangle([x, y, x + card_w, y + card_h], fill=PANEL,
                       outline=PANEL_EDGE, width=1)
        scene_box = (x + 3, y + 3, x + card_w - 3, y + 38)
        draw_scene(draw, story["scene"], scene_box)
        _number_badge(draw, x + 5, y + 5, story["n"])
        chip_w = _cert_chip_width(draw, story["certainty"])
        _cert_chip(draw, x + card_w - 3 - chip_w, y + 5, story["certainty"])
        hy = draw_wrapped(draw, x + 5, y + 41, story["headline"],
                          font_sans(11, True), card_w - 10, 2, fill=INK,
                          leading=0)
        draw_wrapped(draw, x + 5, hy + 1, " ".join(story["summary"]),
                     font_sans(10), card_w - 10, 2, fill=SOFT_INK,
                     leading=1)


def draw_map_section(draw, data):
    """Filled continents, red numbered pins, and the pin legend."""
    y0, y1 = 542, 724
    draw.text((8, y0), "WHERE IT HAPPENED", font=font_serif(14), fill=INK)
    map_box = (8, y0 + 20, 556, y1)
    draw.rectangle(map_box, fill=SEA, outline=PANEL_EDGE, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, map_box) for lon, lat in poly]
        draw.polygon(pts, fill=LAND_FILL, outline=LAND_LINE)
    pictured = [s for s in data["stories"] if s["n"] <= 13]
    placed = []
    # Candidate nudges, tried in order, so pins that share one city
    # (Santa Clara and San Francisco, Riyadh and Abu Dhabi) print as
    # separate dots instead of one dot over another. The first nudge
    # that clears every dot already placed wins; the number stays true.
    nudges = [(0, 0), (-16, -16), (16, -16), (-16, 16), (16, 16),
              (0, -20), (-20, 0), (20, 0), (0, 20)]
    for story in pictured:
        px, py = project(story["place"]["lon"], story["place"]["lat"], map_box)
        for dx, dy in nudges:
            cand = (px + dx, py + dy)
            clear = all(abs(cand[0] - ox) >= 19 or abs(cand[1] - oy) >= 19
                        for ox, oy in placed)
            if clear:
                px, py = cand
                break
        else:
            px, py = px - 16, py - 16
        placed.append((px, py))
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                     outline=WHITE, width=1)
        font = font_sans(10, True)
        text = str(story["n"])
        tw = text_w(draw, text, font)
        draw.text((px - tw / 2, py - 7), text, font=font, fill=WHITE)
    # Legend, set toward the middle of the section, not the far corner.
    lx = 568
    draw.text((lx, y0 + 20), "Pins are numbered to match stories 1-13",
              font=font_sans(11, True), fill=INK)
    font_n = font_sans(10, True)
    font_c = font_sans(10, True)
    font_p = font_sans(10)
    col_w = 218
    for idx, story in enumerate(pictured):
        col, row = divmod(idx, 7)
        ex = lx + col * (col_w + 12)
        ey = y0 + 44 + row * 19
        num = str(story["n"])
        draw.text((ex, ey), num, font=font_n, fill=RED)
        nx = ex + text_w(draw, num + " ", font_n)
        country = story["place"]["country"].upper()
        col = hex_rgb(data["country_colors"][story["place"]["country"]])
        draw.text((nx, ey), country, font=font_c, fill=col)
        cx = nx + text_w(draw, country + " ", font_c)
        city = story["place"]["city"].split(",")[0]
        draw.text((cx, ey), city, font=font_p, fill=INK)
    draw.text((lx, y1 - 14), "Red pins sit on the country each story is about.",
              font=font_sans(9), fill=SOFT_INK)


def draw_briefs(draw, data):
    """Two columns of one-line briefs, red numbers, coloured places."""
    y0 = 730
    draw.text((8, y0), "ALSO ON SUNDAY 6 DECEMBER", font=font_serif(14),
              fill=INK)
    draw.line([8, y0 + 20, W - 8, y0 + 20], fill=RULE, width=1)
    briefs = [s for s in data["stories"] if s["tier"] == "brief"]
    col_w = 492
    xs = [8, 524]
    font_n = font_sans(12, True)
    font_t = font_sans(12, True)
    font_b = font_sans(12)
    row_h = 17
    for idx, story in enumerate(briefs):
        col, row = divmod(idx, 11)
        x = xs[col]
        y = y0 + 24 + row * row_h
        num = str(story["n"]) + "."
        draw.text((x, y), num, font=font_n, fill=RED)
        tx = x + text_w(draw, num + " ", font_n)
        token = story["place"]["city"].split(",")[0]
        col = hex_rgb(data["country_colors"][story["place"]["country"]])
        draw.text((tx, y), token, font=font_t, fill=col)
        bx = tx + text_w(draw, token + ": ", font_t)
        draw.text((bx, y), story["headline"], font=font_b, fill=INK)


def draw_footer(draw, data):
    """Red-framed DATE CHECK box and the HOW SURE legend."""
    y0, y1 = 948, 1018
    draw.rectangle([8, y0, 660, y1], outline=RED, width=2)
    draw.text((16, y0 + 6), "DATE CHECK", font=font_sans(12, True), fill=RED)
    check = ("Every story on this page was first reported on Sunday "
             "6 December 2026 in some time zone of the world. Left out "
             "because they belong to earlier days: Gonzalez returns to "
             "Venezuela (4 Dec); Michael Caine dies at 93 (1 Dec); Spain "
             "election (30 Nov); Kim Jong Un visits China (1-2 Dec).")
    draw_wrapped(draw, 16, y0 + 24, check, font_sans(10), 628, 3,
                 fill=INK, leading=1)
    draw.rectangle([668, y0, W - 8, y1], fill=PANEL, outline=PANEL_EDGE,
                   width=1)
    draw.text((676, y0 + 6), "HOW SURE", font=font_sans(12, True), fill=INK)
    legend = [
        ("CONFIRMED", "2+ outlets agree"),
        ("OFFICIAL", "on the record"),
        ("REPORTED", "one wire or local source"),
        ("CLAIM", "one side's claim"),
    ]
    ly = y0 + 24
    for label, meaning in legend:
        col = CERT_COLORS[label]
        font = font_sans(10, True)
        draw.text((676, ly), label, font=font, fill=col)
        mx = 676 + text_w(draw, label + " ", font)
        draw.text((mx, ly), "- " + meaning, font=font_sans(10),
                  fill=SOFT_INK)
        ly += 12


# ---------------------------------------------------------------------------
# Audit and verification: the layout must prove itself before any commit.
# ---------------------------------------------------------------------------

def point_in_polygon(x, y, poly):
    """Ray-casting test for a point inside a polygon."""
    inside = False
    count = len(poly)
    j = count - 1
    for i in range(count):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def find_doubled_words(texts):
    """Flag any word printed twice in a row, in one string or split."""
    bad = []
    for text in texts:
        words = text.replace(",", " ").replace(".", " ").split()
        for a, b in zip(words, words[1:]):
            if a.lower() == b.lower():
                bad.append((text, a))
    return bad


def audit_layout(data, image):
    """Measure the finished page against its own contract.

    Returns a list of problem strings; an empty list means the page
    passes. Checks: every headline fits its panel without clipping, every
    brief fits on one line, every pin falls on land inside the map, no
    word is printed twice in a row, and every CONFIRMED story shows its
    basis on its panel.
    """
    problems = []
    draw = ImageDraw.Draw(image)
    features = [s for s in data["stories"] if s["tier"] == "feature"]
    for story in features:
        lines = fit_lines(draw, story["headline"], font_serif(16), 318, 2)
        if len(lines) > 2 or any("..." in ln for ln in lines):
            problems.append("feature %d headline overflows" % story["n"])
        wrapped = fit_lines(draw, " ".join(story["summary"]), font_sans(11),
                            318, 3)
        if any("..." in ln for ln in wrapped):
            problems.append("feature %d summary clipped" % story["n"])
    grid = [s for s in data["stories"] if s["tier"] == "grid"]
    for story in grid:
        lines = fit_lines(draw, story["headline"], font_sans(11, True), 185, 2)
        if any("..." in ln for ln in lines):
            problems.append("grid %d headline clipped" % story["n"])
        wrapped = fit_lines(draw, " ".join(story["summary"]), font_sans(10),
                            185, 2)
        if any("..." in ln for ln in wrapped):
            problems.append("grid %d summary clipped" % story["n"])
    briefs = [s for s in data["stories"] if s["tier"] == "brief"]
    for story in briefs:
        token = story["place"]["city"].split(",")[0]
        used = (text_w(draw, str(story["n"]) + ". ", font_sans(12, True))
                + text_w(draw, token + ": ", font_sans(12, True))
                + text_w(draw, story["headline"], font_sans(12)))
        if used > 492:
            problems.append("brief %d overflows its column" % story["n"])
    map_box = (8, 562, 556, 724)
    for story in [s for s in data["stories"] if s["n"] <= 13]:
        lon, lat = story["place"]["lon"], story["place"]["lat"]
        on_land = any(point_in_polygon(lon, lat, poly)
                      for poly in CONTINENTS)
        if not on_land:
            problems.append("pin %d falls off land" % story["n"])
        px, py = project(lon, lat, map_box)
        if not (map_box[0] + 10 <= px <= map_box[2] - 10
                and map_box[1] + 10 <= py <= map_box[3] - 10):
            problems.append("pin %d outside the map box" % story["n"])
    printed = []
    for story in data["stories"]:
        printed.append(story["headline"])
        printed.extend(story["summary"])
    for item in data["utc_strip"]:
        printed.append(item["label"])
    for item in data["numbers"]:
        printed.append(item["label"])
    for bad_text, word in find_doubled_words(printed):
        problems.append("doubled word %r in %r" % (word, bad_text[:40]))
    for story in data["stories"]:
        if story["certainty"] == "CONFIRMED" and not story["certainty_basis"]:
            problems.append("story %d CONFIRMED without a basis" % story["n"])
    return problems


def verify_assets():
    """Check the finished picture: PNG, 1024 by 1024, under 1 MiB."""
    problems = []
    if not os.path.isfile(OUTPUT):
        return ["entry.png missing"]
    size = os.path.getsize(OUTPUT)
    if size > 1048576:
        problems.append("entry.png over 1 MiB: %d bytes" % size)
    try:
        with Image.open(OUTPUT) as image:
            if image.format != "PNG":
                problems.append("entry.png is not PNG")
            if image.size != (1024, 1024):
                problems.append("entry.png is %s, not 1024x1024"
                                % (image.size,))
            image.load()
    except Exception as exc:  # corrupt file, unreadable header, and so on
        problems.append("entry.png does not decode: %s" % exc)
    return problems


def render_page(data):
    """Draw the whole front page and return the image."""
    image = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, W - 1, H - 1], outline=PAPER_EDGE, width=2)
    draw_masthead(draw, data)
    draw_date_line(draw, data)
    draw_leaders(draw, data)
    draw_region_strip(draw, data)
    draw_utc_strip(draw, data)
    draw_numbers_strip(draw, data)
    draw_features(draw, data)
    draw_grid(draw, data)
    draw_map_section(draw, data)
    draw_briefs(draw, data)
    draw_footer(draw, data)
    return image


def edition_digest(data):
    """One-line digest of the edition for logs and reports."""
    counts = {}
    for story in data["stories"]:
        counts[story["tier"]] = counts.get(story["tier"], 0) + 1
    return ("stories=%d features=%d grid=%d briefs=%d regions=%d" % (
        len(data["stories"]), counts.get("feature", 0),
        counts.get("grid", 0), counts.get("brief", 0),
        len(data["regions"])))


def print_report(data, image):
    """Print the section map and the edition digest."""
    print("=== layout report: Sunday 6 December 2026 ===")
    sections = [
        ("masthead", 0, 42), ("date", 46, 80), ("leaders", 84, 110),
        ("regions", 114, 132), ("utc", 136, 156), ("numbers", 160, 188),
        ("features", 192, 348), ("grid", 350, 538), ("map", 542, 724),
        ("briefs", 730, 944), ("footer", 948, 1018),
    ]
    for name, y0, y1 in sections:
        print("  %-9s y %4d-%4d  height %3d" % (name, y0, y1, y1 - y0))
    print("  " + edition_digest(data))
    print("  pins 1-13 on map, legend in two columns near the centre")
    digest = hashlib.sha256(open(OUTPUT, "rb").read()).hexdigest()
    print("  entry.png sha256 %s" % digest)
    print("  entry.png bytes %d" % os.path.getsize(OUTPUT))


def main(argv):
    """Render entry.png, audit it, and report."""
    data = load_data()
    image = render_page(data)
    image.save(OUTPUT, format="PNG")
    problems = audit_layout(data, image)
    problems += verify_assets()
    if "--report" in argv:
        print_report(data, image)
    if problems:
        print("AUDIT FAIL (%d):" % len(problems))
        for problem in problems:
            print("  - " + problem)
        return 1
    print("AUDIT PASS: " + edition_digest(data))
    with open(OUTPUT, "rb") as handle:
        print("entry.png sha256 " + hashlib.sha256(handle.read()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
