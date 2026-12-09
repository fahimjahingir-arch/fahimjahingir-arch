"""Generate hero.svg: one pixel Fahim with a frost-dragon spirit, beside a player-select panel.

Original artwork, drawn entirely in this script. Technique follows common pixel-art practice:
flat colour bands with dithering only where two bands meet, hue-shifted shadows (cool) and
highlights (warm), and a rim light one step lighter on the edges facing the key light.

Run:  python make_hero.py          # writes hero.svg
      python make_hero.py --sheet  # writes hero_sheet.svg, the parts drawn large for checking
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

W, H, T = 1200, 560, 10.0
OUT = Path(__file__).with_name("hero.svg")
PX = 8                      # hero pixel size
FEET_X, FEET_Y = 330, 476   # where the hero stands on the canvas

# ---------------------------------------------------------------- palette
# Each material is a band set: shadow -> mid -> light -> rim. Shadows shift toward blue,
# highlights toward warm, which is what stops pixel art looking like flat greyscale.
P = {
    ".": None,
    "K": "#120f1c",   # outline, cool near-black
    "E": "#f2f6ff", "p": "#17121f", "m": "#7a3b3b",   # eye white, pupil, mouth
    "k": "#1d1830",   # soft outline inside the silhouette
    # skin
    "t": "#8d5a46", "s": "#c98b63", "S": "#e8b083", "R": "#ffd2a6",
    # hair, blue-black
    "j": "#141424", "h": "#241f3a", "H": "#3a3357",
    # coat, deep indigo
    "v": "#171a33", "c": "#242a4d", "C": "#343d6b", "L": "#4a5690",
    # inner shirt / wraps
    "w": "#б3c0d8".replace("б", "b"), "W": "#dfe7f5",
    # metal
    "n": "#6d7793", "N": "#aab6cc", "M": "#e6edfa",
    # gold trim
    "g": "#8a6420", "G": "#d6a03c", "Y": "#ffd98a",
    # frost energy
    "i": "#1b5a94", "b": "#2f8fd0", "l": "#6fd0f5", "I": "#c9f0ff",
    # ember accent (the red in the reference)
    "r": "#8f1f33", "o": "#e04455", "O": "#ff8da0",
}

SW = 26                     # hero sprite grid width; height follows the rows below
TR = 'type="translate" additive="sum"'   # SMIL transform shorthands


def mk(*seg: tuple[int, str]) -> str:
    row = ["."] * SW
    for col, txt in seg:
        for i, ch in enumerate(txt):
            if 0 <= col + i < SW:
                row[col + i] = ch
    return "".join(row)


# ---------------------------------------------------------------- the hero
# Key light comes from the upper left, so left edges carry the rim light.
def trow(inner: str, arm_l: str = "KcCcK", arm_r: str = "KcCcK") -> str:
    """A torso row: left arm, a dark gap, twelve columns of torso, a gap, right arm."""
    assert len(inner) == 12, f"torso inner must be 12 wide, got {len(inner)}"
    return mk((1, arm_l), (6, "K"), (7, inner), (19, "K"), (20, arm_r))


HERO = [
    # --- hair, a few spikes breaking the silhouette
    mk((9, "KK"), (13, "KK"), (17, "K")),
    mk((8, "KjjjK"), (13, "KjjjK")),
    mk((7, "KjjjjjjjjjjjjK")),
    mk((6, "KjhhhhhhhhhhhhjK")),
    mk((6, "KjhHHhhhhhhhhhjK")),
    # --- face
    mk((6, "KjhsssssssshjK")),
    mk((6, "KjhSSSSSSSShjK")),
    mk((6, "KjsSEpSSEpSjK")),
    mk((6, "KjsSStSSSSSjK")),
    mk((6, "KjsSSSmmSSSjK")),
    mk((7, "KsSSSSSSSsK")),
    mk((9, "KtttttK")),
    # --- collar, then torso with the arms held clear of the body
    mk((4, "KoOooooooooooooooK")),          # ember scarf across the shoulders
    trow("CCCCCCCCCCCC", "KCLCK", "KCLCK"),
    trow("cvvvvWWvvvvc", "KCLCK", "KCLCK"),  # a narrow strip of shirt down the coat
    trow("cvvvvWWvvvvc", "KcLcK", "KcLcK"),
    trow("cvvvgGGgvvvc", "KcLcK", "KcLcK"),  # clasp
    trow("cvvvvWWvvvvc", "KcLcK", "KcLcK"),
    trow("cvvvvvvvvvvc", "KcCcK", "KcCcK"),
    trow("cvvvvvvvvvvc", "KcCcK", "KcCcK"),
    trow("ccvvvvvvvvcc", "KsSsK", "KsSsK"),      # hands at the cuffs
    # --- belt
    mk((5, "KcgGGGGGGGGGGgcK")),
    mk((6, "KcgGGGGGGGGgcK")),
    # --- coat tails, flaring, ember lining only at the hem
    mk((4, "KCLcvvvvvvvvvvcLCK")),
    mk((4, "KCLcvvvvvvvvvvcLCK")),
    mk((3, "KCLcvvvvvvvvvvvvcLCK")),
    mk((3, "KCLcvvvvvvvvvvvvcLCK")),
    mk((2, "KCLcvvvvvvvvvvvvvvcLCK")),
    mk((2, "KCLcvvvvvvvvvvvvvvcLCK")),
    mk((1, "KCLcvvvvvvvvvvvvvvvvcLCK")),
    mk((1, "KoLcvvvvvvvvvvvvvvvvcLoK")),
    mk((1, "KOoooooooooooooooooooOK")),          # the hem catches the ember light
    # --- legs and boots
    mk((8, "KvvvK"), (14, "KvvvK")),
    mk((8, "KvvvK"), (14, "KvvvK")),
    mk((8, "KnnnK"), (14, "KnnnK")),
    mk((7, "KNnnnK"), (13, "KNnnnK")),
    mk((7, "KKKKKK"), (13, "KKKKKK")),
]

SH = len(HERO)
HX, HY = FEET_X - SW * PX / 2, FEET_Y - SH * PX
# dither cells where the coat's mid band meets its shadow band, per pixel-art practice
DITHER = [(17, 9), (17, 11), (18, 10), (18, 12), (25, 8), (25, 10), (26, 9), (26, 11)]


def hero_rows() -> list[str]:
    rows = [list(r) for r in HERO]
    for r, c in DITHER:
        if 0 <= r < len(rows) and rows[r][c] == "c":
            rows[r][c] = "v"
    return ["".join(r) for r in rows]


def grid(rows: list[str], x0: float, y0: float, s: float, pal=P) -> str:
    by: dict[str, list[tuple[int, int]]] = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            col = pal.get(ch)
            if col:
                by.setdefault(col, []).append((r, c))
    return "".join(
        f'<path fill="{col}" d="' +
        "".join(f"M{x0 + c * s:g} {y0 + r * s:g}h{s:g}v{s:g}h{-s:g}z" for r, c in cells) + '"/>'
        for col, cells in by.items())


def anim(attr: str, frames: list[tuple[float, str]], tag="animate", extra="") -> str:
    frames = sorted(frames)
    if frames[0][0] > 0:
        frames = [(0.0, frames[0][1]), *frames]
    if frames[-1][0] < T:
        frames = [*frames, (T, frames[0][1])]
    kt = ";".join(f"{max(0.0, min(1.0, t / T)):.4f}" for t, _ in frames)
    vals = ";".join(v for _, v in frames)
    spl = ";".join([".4 0 .6 1"] * (len(frames) - 1))
    return (f'<{tag} attributeName="{attr}" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="{kt}" values="{vals}" keySplines="{spl}" {extra}/>')


# ---------------------------------------------------------------- the spirit
def spirit() -> str:
    """A frost dragon rearing behind the hero: head high on the left, body coiling down right."""
    o = ["<g>"]
    # the spine runs from low right, behind the hero, up to a head above his left shoulder
    pts = [(560, 470), (520, 430), (470, 400), (415, 390), (365, 370), (330, 330),
           (320, 285), (338, 245), (372, 214), (400, 184), (398, 152), (362, 132),
           (318, 124), (276, 128), (240, 142)]
    spine = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for k in range(7):
            u = k / 7
            spine.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u,
                          (i * 7 + k) / (7 * (len(pts) - 1))))

    # wings first, so they sit furthest back
    for side, cxw, cyw in ((-1, 300, 250), (1, 430, 250)):
        for f in range(6):
            ln = 190 - abs(f - 2) * 28
            ang = math.radians((-152 + f * 20) if side < 0 else (-28 - f * 20))
            ex, ey = cxw + math.cos(ang) * ln, cyw + math.sin(ang) * ln
            o.append(f'<path fill="#1b5a94" opacity=".5" d="M{cxw} {cyw} L{ex:.0f} {ey:.0f} '
                     f'L{ex + side * 30:.0f} {ey + 40:.0f} Z"/>')
            o.append(f'<path fill="#6fd0f5" opacity=".65" d="M{cxw} {cyw} L{ex:.0f} {ey:.0f} '
                     f'L{ex + side * 12:.0f} {ey + 16:.0f} Z"/>')

    # ribs of ice sweeping off the spine
    for i in range(6, len(spine) - 18, 8):
        x, y, u = spine[i]
        ln = 52 + u * 40
        o.append(f'<path fill="#2f8fd0" opacity=".7" d="M{x:.0f} {y:.0f} '
                 f'L{x - ln * .5:.0f} {y - ln:.0f} L{x + 10:.0f} {y - 8:.0f} Z"/>')

    # the body itself, tapering toward the head
    for x, y, u in spine:
        size = 46 - u * 22
        shade = "#1b5a94" if int(u * 30) % 2 else "#2f8fd0"
        o.append(f'<rect x="{x - size / 2:.0f}" y="{y - size / 2:.0f}" width="{size:.0f}" '
                 f'height="{size:.0f}" fill="{shade}"/>')
        o.append(f'<rect x="{x - size / 4:.0f}" y="{y - size / 4:.0f}" width="{size / 2:.0f}" '
                 f'height="{size / 2:.0f}" fill="#6fd0f5"/>')

    # dorsal fins
    for i in range(10, len(spine) - 14, 6):
        x, y, u = spine[i]
        hgt = 30 + math.sin(u * 3.4) * 16
        o.append(f'<path fill="#c9f0ff" opacity=".95" d="M{x - 12:.0f} {y - 10:.0f} '
                 f'L{x:.0f} {y - 10 - hgt:.0f} L{x + 12:.0f} {y - 8:.0f} Z"/>')

    # head
    hx, hy, _ = spine[-1]
    o.append(f'<rect x="{hx - 46:.0f}" y="{hy - 30:.0f}" width="92" height="54" fill="#1b5a94"/>')
    o.append(f'<rect x="{hx - 38:.0f}" y="{hy - 22:.0f}" width="76" height="36" fill="#2f8fd0"/>')
    o.append(f'<rect x="{hx - 68:.0f}" y="{hy - 12:.0f}" width="30" height="26" fill="#1b5a94"/>')
    o.append(f'<rect x="{hx - 66:.0f}" y="{hy - 6:.0f}" width="26" height="12" fill="#2f8fd0"/>')
    o.append(f'<rect x="{hx - 34:.0f}" y="{hy - 14:.0f}" width="16" height="12" fill="#ff8da0"/>')
    o.append(f'<rect x="{hx + 4:.0f}" y="{hy - 14:.0f}" width="16" height="12" fill="#ff8da0"/>')
    for dx, ln in ((-30, 56), (6, 66)):
        o.append(f'<path fill="#c9f0ff" d="M{hx + dx:.0f} {hy - 28:.0f} '
                 f'L{hx + dx + 14:.0f} {hy - 28 - ln:.0f} L{hx + dx + 26:.0f} {hy - 26:.0f} Z"/>')
    o.append(f'<rect x="{hx - 62:.0f}" y="{hy + 14:.0f}" width="62" height="14" fill="#1b5a94"/>')
    for i in range(6):
        o.append(f'<rect x="{hx - 58 + i * 10:.0f}" y="{hy + 8:.0f}" width="7" height="9" fill="#e6f6ff"/>')
    o.append("</g>")
    piv = "370 320"
    return (f'<g opacity=".92">{"".join(o)}<animateTransform attributeName="transform" type="rotate" '
            f'dur="{T}s" repeatCount="indefinite" values="-1.4 {piv};1.4 {piv};-1.4 {piv}"/></g>')


# ---------------------------------------------------------------- weapons
def katana() -> str:
    """A long blade with a spine, a bright edge, a guard and a wrapped grip."""
    o = []
    for i in range(30):
        x, y = i * 5, -i * 5
        o.append(f'<rect x="{x}" y="{y - 5}" width="6" height="6" fill="#aab6cc"/>')     # spine
        o.append(f'<rect x="{x}" y="{y}" width="6" height="6" fill="#e6edfa"/>')         # body
        o.append(f'<rect x="{x}" y="{y + 5}" width="6" height="6" fill="#ffffff"/>')     # edge
    o.append('<rect x="-4" y="2" width="22" height="8" fill="#d6a03c"/>')                # guard
    o.append('<rect x="-6" y="0" width="6" height="12" fill="#8a6420"/>')
    for i in range(5):
        o.append(f'<rect x="{-30 + i * 6}" y="{4 + i}" width="6" height="8" fill="#241f3a"/>')
        o.append(f'<rect x="{-30 + i * 6}" y="{4 + i}" width="3" height="4" fill="#3a3357"/>')
    o.append('<rect x="-36" y="8" width="8" height="10" fill="#d6a03c"/>')               # pommel
    return "".join(o)


def spear() -> str:
    o = []
    for i in range(24):
        o.append(f'<rect x="{i * 6}" y="{-i * 2}" width="7" height="8" fill="#6b4a2a"/>')
        o.append(f'<rect x="{i * 6}" y="{-i * 2}" width="7" height="3" fill="#8a6420"/>')
    for i in (6, 7, 14, 15):                                                             # bindings
        o.append(f'<rect x="{i * 6}" y="{-i * 2 - 2}" width="7" height="12" fill="#8f1f33"/>')
    o.append('<path fill="#aab6cc" d="M140 -52 L190 -74 L196 -56 L148 -34 Z"/>')
    o.append('<path fill="#e6edfa" d="M146 -50 L182 -66 L186 -58 L150 -40 Z"/>')
    o.append('<path fill="#6fd0f5" d="M150 -48 L172 -58 L174 -54 L152 -44 Z"/>')
    o.append('<rect x="132" y="-40" width="16" height="12" fill="#d6a03c"/>')
    return "".join(o)


def axe() -> str:
    o = [f'<rect x="0" y="{i * 7}" width="9" height="7" fill="#6b4a2a"/>' for i in range(16)]
    o += [f'<rect x="0" y="{i * 7}" width="4" height="7" fill="#8a6420"/>' for i in range(16)]
    # crescent head
    o.append('<path fill="#6d7793" d="M6 2 L62 -18 L74 24 L62 64 L6 46 Z"/>')
    o.append('<path fill="#aab6cc" d="M10 8 L56 -8 L64 24 L56 54 L10 40 Z"/>')
    o.append('<path fill="#e6edfa" d="M40 -2 L58 -6 L66 24 L58 52 L42 48 Z"/>')
    o.append('<rect x="-6" y="-8" width="20" height="12" fill="#d6a03c"/>')
    o.append('<rect x="-6" y="106" width="20" height="12" fill="#d6a03c"/>')
    return "".join(o)


def dagger() -> str:
    o = []
    for i in range(13):
        x, y = i * 5, -i * 5
        o.append(f'<rect x="{x}" y="{y - 4}" width="6" height="5" fill="#aab6cc"/>')
        o.append(f'<rect x="{x}" y="{y}" width="6" height="6" fill="#dfe7f5"/>')
    o.append('<rect x="-4" y="2" width="18" height="7" fill="#8f1f33"/>')
    o.append('<rect x="-20" y="4" width="16" height="7" fill="#241f3a"/>')
    o.append('<rect x="-26" y="2" width="8" height="11" fill="#e04455"/>')
    return "".join(o)


def tome() -> str:
    o = ['<rect x="0" y="0" width="76" height="56" fill="#5c1222"/>',
         '<rect x="4" y="4" width="68" height="48" fill="#8f1f33"/>',
         '<rect x="10" y="8" width="26" height="40" fill="#f2efe4"/>',
         '<rect x="42" y="8" width="26" height="40" fill="#ded9c8"/>',
         '<rect x="36" y="0" width="7" height="56" fill="#d6a03c"/>']
    for i in range(4):
        o.append(f'<rect x="14" y="{14 + i * 8}" width="18" height="3" fill="#8d8779"/>')
        o.append(f'<rect x="46" y="{14 + i * 8}" width="18" height="3" fill="#8d8779"/>')
    o.append('<rect x="30" y="20" width="18" height="18" fill="#6fd0f5" opacity=".85"/>')
    return "".join(o)


def orbit_weapons() -> str:
    """Weapons hanging in the air around the hero, each drifting on its own timing."""
    cx, cy = FEET_X, FEET_Y - 150
    parts = [(katana, -200, -52, -20, 0.0), (spear, 95, -215, 12, 1.4),
             (axe, 185, -10, -6, 2.8), (dagger, -205, 40, 34, 4.2),
             (tome, 150, 140, -4, 5.6), (dagger, -150, 150, -38, 7.0)]
    o = []
    for fn, dx, dy, rot, phase in parts:
        x, y = cx + dx, cy + dy
        float_frames = [(0.0, "0 0"), (T / 4, "0 -12"), (T / 2, "0 0"), (3 * T / 4, "0 12")]
        shifted = [(((t + phase) % T), v) for t, v in float_frames]
        drift = anim("transform", shifted, tag="animateTransform", extra=TR)
        o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot})"><g>{drift}{fn()}</g></g>')
    return "".join(o)


# ---------------------------------------------------------------- powers
def powers() -> str:
    """Runes, motes and the ground glow: the 'charged up' read."""
    cx, cy = FEET_X, FEET_Y
    o = []
    # ground ellipse of frost light
    o.append(f'<ellipse cx="{cx}" cy="{cy + 10}" rx="150" ry="26" fill="#2f8fd0" opacity=".35">'
             + anim("rx", [(0, "130"), (T / 2, "165"), (T, "130")]) + "</ellipse>")
    o.append(f'<ellipse cx="{cx}" cy="{cy + 10}" rx="86" ry="14" fill="#c9f0ff" opacity=".5"/>')
    # rising motes
    for i in range(16):
        mx = cx - 150 + (i * 97) % 300
        delay = (i * 0.63) % T
        size = 6 + (i % 3) * 3
        frames = [(0.0, f"{mx:.0f} {cy + 6:.0f}"), (T * 0.9, f"{mx + (i % 5 - 2) * 18:.0f} {cy - 220:.0f}")]
        shifted = [(((t + delay) % T), v) for t, v in frames]
        o.append(f'<rect width="{size}" height="{size}" fill="{"#c9f0ff" if i % 3 else "#6fd0f5"}" opacity=".9">'
                 + anim("x", [(t, v.split()[0]) for t, v in shifted])
                 + anim("y", [(t, v.split()[1]) for t, v in shifted])
                 + anim("opacity", [(((0.0 + delay) % T), ".9"), (((T * 0.9 + delay) % T), "0")])
                 + "</rect>")
    # rune ring behind the hero's hand
    rx, ry = cx + 150, cy - 300
    o.append(f'<g opacity=".9"><circle cx="{rx}" cy="{ry}" r="46" fill="none" stroke="#6fd0f5" stroke-width="6"/>'
             f'<circle cx="{rx}" cy="{ry}" r="30" fill="none" stroke="#c9f0ff" stroke-width="3"/>'
             + "".join(f'<rect x="{rx + math.cos(i * 1.05) * 46 - 5:.0f}" y="{ry + math.sin(i * 1.05) * 46 - 5:.0f}" '
                       f'width="10" height="10" fill="#e6f6ff"/>' for i in range(6))
             + f'<animateTransform attributeName="transform" type="rotate" dur="{T * 1.6}s" '
             f'repeatCount="indefinite" values="0 {rx} {ry};360 {rx} {ry}"/></g>')
    return "".join(o)


# ---------------------------------------------------------------- background
def background() -> str:
    B = 10
    o = [f'<rect width="{W}" height="{H}" fill="#070910"/>']
    import random
    rr = random.Random(5)
    for cx, cy, rad, col in ((300, 180, 300, "#17224a"), (240, 420, 240, "#201a44"),
                             (900, 120, 260, "#1a1538")):
        cells = [(gx, gy) for gy in range(0, H, B) for gx in range(0, W, B)
                 if ((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2 < 1
                 and rr.random() > (((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2) * 1.15]
        o.append('<path fill="%s" opacity=".55" d="%s"/>' % (
            col, "".join(f"M{x} {y}h{B}v{B}h{-B}z" for x, y in cells)))
    pts = [(rr.randrange(0, W, B), rr.randrange(0, H, B)) for _ in range(90)]
    o.append('<path fill="#cfe0ff" opacity=".55" d="%s"/>' % "".join(
        f"M{x} {y}h{B // 2}v{B // 2}h{-B // 2}z" for x, y in pts))
    return "".join(o)


# ---------------------------------------------------------------- select panel
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 660, 44, 496, 476
PAD = 20
NAME = "FAHIM JAHINGIR"
CLASS_LINE = "RESEARCH ENGINEER / LV 2"
STATS = [("REPOS", "8"), ("COMMITS", "58"), ("TESTS GREEN", "50"), ("LANGUAGES", "PY / R")]
ABILITIES = [
    ("PSEUDOBULK ATLAS", "24,119 CELLS, 8 DONORS"),
    ("SCAFFOLD SPLIT", "AUROC .923 > .847"),
    ("ONCOSCOPE", "48 HELD-OUT PATIENTS"),
    ("SOMNUS", "KAPPA 0.73 ON NEW PEOPLE"),
    ("SCREENING STATS", "858 PATIENT RECORDS"),
]

FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 11110 10001 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10011 10101 10101 10101 11001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    ".": "00000 00000 00000 00000 00000 01100 01100", ",": "00000 00000 00000 00000 01100 01100 11000",
    ":": "00000 01100 01100 00000 01100 01100 00000", "-": "00000 00000 00000 01110 00000 00000 00000",
    "/": "00001 00010 00010 00100 01000 01000 10000", "+": "00000 00100 00100 11111 00100 00100 00000",
    ">": "01000 00100 00010 00001 00010 00100 01000", " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text_path(text: str, x: float, y: float, s: float) -> str:
    cells = []
    for i, ch in enumerate(text.upper()):
        for r, row in enumerate(FONT.get(ch, FONT[" "]).split()):
            cells += [(r, i * 6 + c) for c, bit in enumerate(row) if bit == "1"]
    return "".join(f"M{x + c * s:g} {y + r * s:g}h{s:g}v{s:g}h{-s:g}z" for r, c in cells)


def text_w(text: str, s: float) -> float:
    return (len(text) * 6 - 1) * s


def panel() -> str:
    x, y, w = PANEL_X, PANEL_Y, PANEL_W
    o = [f'<rect x="{x + 8}" y="{y + 10}" width="{w}" height="{PANEL_H}" fill="#03040a" opacity=".65"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{PANEL_H}" fill="#f4f7fd" opacity=".96"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{PANEL_H}" fill="none" stroke="#120f1c" stroke-width="5"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="42" fill="#120f1c"/>',
         f'<path fill="#6fd0f5" d="{text_path("SELECT PLAYER", x + PAD, y + 14, 2)}"/>',
         f'<path fill="#ffd98a" d="{text_path("P1", x + w - PAD - text_w("P1", 3), y + 11, 3)}"/>']
    cy = y + 62
    o.append(f'<path fill="#120f1c" d="{text_path(NAME, x + PAD, cy, 4)}"/>')
    cy += 38
    o.append(f'<path fill="#4a5568" d="{text_path(CLASS_LINE, x + PAD, cy, 2)}"/>')
    cy += 26
    o.append(f'<rect x="{x + PAD}" y="{cy}" width="{w - 2 * PAD}" height="3" fill="#120f1c"/>')
    cy += 18

    # stat bars
    for label, value in STATS:
        o.append(f'<path fill="#4a5568" d="{text_path(label, x + PAD, cy, 2)}"/>')
        o.append(f'<path fill="#120f1c" d="{text_path(value, x + w - PAD - text_w(value, 2), cy, 2)}"/>')
        cy += 17
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="{w - 2 * PAD}" height="12" fill="#dbe2f0"/>')
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="{w - 2 * PAD}" height="3" fill="#c3cde0"/>')
        frac = {"8": .55, "58": .72, "50": .66, "PY / R": .5}[value]
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="0" height="12" fill="#2f8fd0">'
                 + anim("width", [(0, "0"), (T * .5, f"{(w - 2 * PAD) * frac:.0f}")]) + "</rect>")
        cy += 18

    cy += 8
    o.append(f'<path fill="#120f1c" d="{text_path("SPECIAL ABILITY:", x + PAD, cy, 2)}"/>')
    cy += 24
    for i, (name, detail) in enumerate(ABILITIES):
        o.append(f'<path fill="#8f1f33" d="{text_path(name, x + PAD + 12, cy, 2)}"/>')
        o.append(f'<path fill="#4a5568" d="{text_path(detail, x + PAD + 12, cy + 14, 1.6)}"/>')
        o.append(f'<rect x="{x + PAD}" y="{cy + 1}" width="6" height="12" fill="#6fd0f5" opacity="0">'
                 + anim("opacity", [(0, "0"), (i * T / 5, "0"), (i * T / 5 + .1, "1"),
                                    ((i + 1) * T / 5 - .1, "1"), ((i + 1) * T / 5, "0")]) + "</rect>")
        cy += 29
    assert cy + 10 <= PANEL_Y + PANEL_H, (
        f"panel content runs to {cy:.0f}, panel ends at {PANEL_Y + PANEL_H}")
    assert PANEL_Y + PANEL_H <= H - 10 and PANEL_X + PANEL_W <= W - 10, "panel leaves the canvas"
    return "".join(o)


# ---------------------------------------------------------------- build
def build() -> str:
    hero_breath = [(0.0, "0 0"), (T / 2, "0 -6"), (T, "0 0")]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'shape-rendering="crispEdges" role="img" aria-label="Pixel-art character select screen: '
         f'Fahim Jahingir with a frost dragon spirit and floating weapons, beside a panel of project stats">',
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
         '<g clip-path="url(#c)">', background(), spirit(), powers(), orbit_weapons(),
         "<g>" + anim("transform", hero_breath, tag="animateTransform", extra=TR)
         + grid(hero_rows(), HX, HY, PX) + "</g>",
         panel(), "</g></svg>"]
    return "".join(o)


def sheet() -> str:
    """Parts drawn large on a flat background for checking."""
    s = 12
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW * s + 700}" height="{SH * s + 80}" '
         f'shape-rendering="crispEdges"><rect width="100%" height="100%" fill="#20243a"/>',
         f'<g transform="translate(40 40)">{grid(hero_rows(), 0, 0, s)}</g>',
         f'<g transform="translate({SW * s + 140} 120)">{katana()}</g>',
         f'<g transform="translate({SW * s + 140} 230)">{spear()}</g>',
         f'<g transform="translate({SW * s + 140} 300)">{axe()}</g>',
         f'<g transform="translate({SW * s + 420} 160)">{dagger()}</g>',
         f'<g transform="translate({SW * s + 420} 250)">{tome()}</g>',
         "</svg>"]
    return "".join(o)


if __name__ == "__main__":
    assert all(len(r) == SW for r in HERO), "hero rows must all be SW wide"
    if "--sheet" in sys.argv:
        p = OUT.with_name("hero_sheet.svg")
        p.write_text(sheet(), encoding="utf-8")
        print(f"wrote {p}")
    else:
        OUT.write_text(build(), encoding="utf-8")
        print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")
