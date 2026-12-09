"""Generate arena.svg: six pixel Fahims, each a different fighter archetype, brawling in space.

All artwork is original. Retro brawlers are the inspiration; no character, stage or interface is
copied from an existing game. Every fighter shares one face: the same person in six kits.

Three duels run on one shared SMIL clock, so the whole thing animates inside a README <img>.
Run:  python make_arena.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

W, H, T = 1200, 460, 9.0
OUT = Path(__file__).with_name("arena.svg")
PX = 5                      # sprite pixel size
BG = 10                     # background block size, kept coarse so the backdrop reads as pixel art
rng = random.Random(7)
SW = 22                     # sprite grid width; SH is derived once the kits are built

PAL = {
    "k": "#0f0b14",
    "h": "#241a1e", "H": "#3f2d33",
    "s": "#e8b88a", "t": "#c08b5c", "e": "#140f12", "m": "#9a5a4a",
    "w": "#f4f7ff", "W": "#aab6cc", "d": "#5b6480", "n": "#9aa7bd",
    "b": "#1b1a22", "v": "#453155", "o": "#c98b4b", "u": "#6b4a2a",
    "1": "#3f6fd1", "2": "#2a2f48", "3": "#9e2b38", "4": "#d8dee9",
    "f": "#ff7a18", "F": "#ffd166",
    "c": "#5fd6ff", "C": "#1d6fb8", "i": "#d6f6ff",
    "y": "#ffe14d", "p": "#b79cff", "P": "#6c4bd8",
    "r": "#ff5a5a", "g": "#7ef0b8",
}


def mk(*segments: tuple[int, str]) -> str:
    """Build one sprite row from (column, text) pieces, padded to SW."""
    row = ["."] * SW
    for col, txt in segments:
        for i, ch in enumerate(txt):
            if 0 <= col + i < SW:
                row[col + i] = ch
    return "".join(row)


def head(hair: str = "h") -> list[str]:
    """The shared face, so every fighter is visibly the same person."""
    g = hair
    return [
        mk((7, "kkkkkkkk")),
        mk((6, "k" + g * 10 + "k")),
        mk((5, "k" + g * 12 + "k")),
        mk((5, "k" + g * 2 + "sssssss" + g + "k")),
        mk((5, "k" + g + "sssssssss" + "k")),
        mk((5, "k" + g + "sesssesss" + "k")),
        mk((5, "k" + g + "sssssssss" + "k")),
        mk((6, "ksssmmsssk")),
        mk((7, "kkssssk" + "k")),
    ]


# ---------------------------------------------------------------- the six kits
def kit_samurai() -> dict:
    return dict(
        name="SAMURAI", col="#ff5a5a", fx="slash", weapon="katana",
        body=head() + [
            mk((4, "kn"), (6, "3333nn33"), (14, "nk")),         # shoulder plates
            mk((3, "kn3"), (6, "33333333"), (14, "3nk")),
            mk((3, "kn3"), (6, "3nn44nn3"), (14, "3nk")),       # chest cord
            mk((4, "k3"), (6, "33333333"), (14, "3k")),
            mk((4, "k3"), (6, "n333333n"), (14, "3k")),
            mk((5, "k33"), (7, "333333"), (13, "33k")),
            mk((6, "k22kk22k")),
            mk((6, "k22kk22k")),
            mk((6, "kbbkkbbk")),
        ],
        crest=[(5, "nn"), (15, "nn")],                          # helmet horns
    )


def kit_ninja() -> dict:
    return dict(
        name="SHINOBI", col="#ff7a18", fx="fire", weapon="kunai",
        body=head(hair="v") + [
            mk((5, "kk"), (7, "vvvvvv"), (13, "kk")),
            mk((4, "kv"), (6, "vvvvvvvv"), (14, "vk")),
            mk((4, "kv"), (6, "vvrrrrvv"), (14, "vk")),         # sash
            mk((5, "k"), (6, "vvvvvvvv"), (14, "k")),
            mk((5, "k"), (6, "vvvvvvvv"), (14, "k")),
            mk((6, "kvvkkvvk")),
            mk((6, "k22kk22k")),
            mk((6, "kbbkkbbk")),
        ],
        mask=True,
    )


def kit_dragon() -> dict:
    return dict(
        name="TIDECALLER", col="#5fd6ff", fx="dragon", weapon="",
        body=head() + [
            mk((5, "kk"), (7, "CCCCCC"), (13, "kk")),
            mk((4, "kC"), (6, "CccccccC"), (14, "Ck")),
            mk((4, "kC"), (6, "cCiiiiCc"), (14, "Ck")),
            mk((5, "k"), (6, "CCCCCCCC"), (14, "k")),
            mk((5, "k"), (6, "cCCCCCCc"), (14, "k")),
            mk((6, "kCCkkCCk")),
            mk((6, "k22kk22k")),
            mk((6, "kbbkkbbk")),
        ],
    )


def kit_seraph() -> dict:
    return dict(
        name="SERAPH", col="#ffe14d", fx="light", weapon="spear",
        body=head() + [
            mk((5, "kk"), (7, "wwwwww"), (13, "kk")),
            mk((4, "kw"), (6, "wwwwwwww"), (14, "wk")),
            mk((4, "kw"), (6, "wwyyyyww"), (14, "wk")),
            mk((5, "k"), (6, "wwwwwwww"), (14, "k")),
            mk((5, "k"), (6, "Wwwwwwww"), (14, "k")),
            mk((6, "kwwkkwwk")),
            mk((6, "k44kk44k")),
            mk((6, "kbbkkbbk")),
        ],
        wings=True,
    )


def kit_blades() -> dict:
    return dict(
        name="BLADEDANCER", col="#dfe6f2", fx="swords", weapon="",
        body=head() + [
            mk((5, "kk"), (7, "2n22n2"), (13, "kk")),
            mk((4, "k2"), (6, "n222222n"), (14, "2k")),
            mk((4, "k2"), (6, "2n4444n2"), (14, "2k")),
            mk((5, "k"), (6, "22222222"), (14, "k")),
            mk((5, "k"), (6, "n222222n"), (14, "k")),
            mk((6, "k22kk22k")),
            mk((6, "k22kk22k")),
            mk((6, "kbbkkbbk")),
        ],
    )


def kit_arcanist() -> dict:
    return dict(
        name="ARCANIST", col="#b79cff", fx="arcane", weapon="staff",
        body=[
            mk((6, "kPPPPPPPPk")),
            mk((5, "kPP"), (8, "PPPPPP"), (14, "PPk")),
            mk((4, "kPP"), (6, "Pssssssss"), (15, "PPk")),
            mk((4, "kPp"), (6, "ssssssss"), (14, "pPk")),
            mk((4, "kPp"), (6, "sessesss"), (14, "pPk")),
            mk((4, "kPp"), (6, "ssssssss"), (14, "pPk")),
            mk((4, "kPP"), (6, "sssmmsss"), (14, "PPk")),
            mk((5, "kPP"), (7, "ssssss"), (13, "PPk")),
            mk((5, "kPPPPPPPPPPk")),
        ] + [
            mk((4, "kP"), (6, "PPPPPPPP"), (14, "Pk")),
            mk((3, "kPP"), (6, "PppppppP"), (14, "PPk")),
            mk((3, "kPP"), (6, "PpyyyypP"), (14, "PPk")),       # rune belt
            mk((3, "kPP"), (6, "PPPPPPPP"), (14, "PPk")),
            mk((2, "kPP"), (5, "PPPPPPPPP"), (14, "PPk")),
            mk((2, "kPPP"), (6, "PPPPPPPP"), (14, "PPPk")),
            mk((3, "kPPPPPPPPPPPPPPk")),
            mk((4, "kkkkkkkkkkkkkk")),
        ],
        hood=True,
    )


FIGHTERS = [kit_samurai(), kit_ninja(), kit_dragon(), kit_seraph(), kit_blades(), kit_arcanist()]
# Kits differ in height. Pad each at the top so every pair of feet sits on the same row.
SH = max(len(f["body"]) for f in FIGHTERS)
for _f in FIGHTERS:
    _f["body"] = [mk()] * (SH - len(_f["body"])) + _f["body"]

# ---------------------------------------------------------------- pixel helpers
def grid_path(rows: list[str], x0: float = 0, y0: float = 0, s: float = PX) -> str:
    by: dict[str, list[tuple[int, int]]] = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != "." and ch in PAL:
                by.setdefault(PAL[ch], []).append((r, c))
    return "".join(
        f'<path fill="{col}" d="' +
        "".join(f"M{x0 + c * s:g} {y0 + r * s:g}h{s:g}v{s:g}h{-s:g}z" for r, c in cells) + '"/>'
        for col, cells in by.items())


def blocks(cells, size: float, fill: str, op: float = 1.0) -> str:
    d = "".join(f"M{x:g} {y:g}h{size:g}v{size:g}h{-size:g}z" for x, y in cells)
    return f'<path fill="{fill}" opacity="{op}" d="{d}"/>'


def anim(attr: str, frames: list[tuple[float, str]], tag: str = "animate", extra: str = "") -> str:
    frames = sorted(frames)
    if frames[0][0] > 0:
        frames = [(0.0, frames[0][1]), *frames]
    if frames[-1][0] < T:
        frames = [*frames, (T, frames[0][1])]
    kt = ";".join(f"{max(0.0, min(1.0, t / T)):.4f}" for t, _ in frames)
    vals = ";".join(v for _, v in frames)
    spl = ";".join([".35 0 .65 1"] * (len(frames) - 1))
    return (f'<{tag} attributeName="{attr}" dur="{T}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="{kt}" values="{vals}" keySplines="{spl}" {extra}/>')


TR = 'type="translate" additive="sum"'
RO = 'type="rotate" additive="sum"'
SC = 'type="scale" additive="sum"'

# ---------------------------------------------------------------- background
def background() -> str:
    o = [f'<rect width="{W}" height="{H}" fill="#07080f"/>']
    for cx, cy, rad, col in ((230, 150, 240, "#3a2a6b"), (560, 350, 250, "#1f3a6b"),
                             (980, 110, 210, "#512a5e"), (790, 420, 190, "#23305e")):
        cells = [(gx, gy) for gy in range(0, H, BG) for gx in range(0, W, BG)
                 if ((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2 < 1
                 and rng.random() > (((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2) * 1.2]
        o.append(blocks(cells, BG, col, 0.45))
    # pixel planet, part-way off the bottom-left corner
    pcx, pcy, pr = 110, 440, 160
    dark, lit = [], []
    for gy in range(0, H, BG):
        for gx in range(0, W, BG):
            dx, dy = gx + BG / 2 - pcx, gy + BG / 2 - pcy
            if dx * dx + dy * dy < pr * pr:
                (lit if dx - dy < -50 else dark).append((gx, gy))
    o.append(blocks(dark, BG, "#1e1733"))
    o.append(blocks(lit, BG, "#342a55"))
    # background debris
    for rx, ry, rw in ((880, 240, 7), (1020, 330, 4), (320, 70, 5), (660, 120, 3)):
        o.append(blocks([(rx + i * BG, ry + (i % 2) * BG) for i in range(rw)], BG, "#272e52", .85))
        o.append(blocks([(rx + i * BG, ry - BG) for i in range(1, rw - 1)], BG, "#3b4577", .85))
    # two drifting star layers
    for count, size, speed, op in ((80, BG // 2, 95, .65), (38, BG, 150, .95)):
        pts = [(rng.randrange(0, W, BG), rng.randrange(0, H, BG)) for _ in range(count)]
        layer = blocks(pts, size, "#dfe8ff", op)
        for shift in (0, W):
            o.append(f'<g transform="translate({shift} 0)">{layer}'
                     f'<animateTransform attributeName="transform" type="translate" dur="{speed}s" '
                     f'repeatCount="indefinite" values="0 0;{-W} 0" additive="sum"/></g>')
    return "".join(o)


# ---------------------------------------------------------------- stage
SCX, STOP, SHW = 360, 330, 340


def stage() -> str:
    left = SCX - SHW
    o = ["<g>",
         f'<rect x="{left}" y="{STOP}" width="{SHW * 2}" height="{BG * 2}" fill="#2b3356"/>',
         f'<rect x="{left}" y="{STOP - BG // 2}" width="{SHW * 2}" height="{BG // 2}" fill="#8fa6d8"/>',
         f'<rect x="{left + BG * 2}" y="{STOP + BG}" width="{SHW * 2 - BG * 4}" height="{BG // 2}" '
         f'fill="#6fe3ff" opacity=".8">' + anim("opacity", [(0, ".4"), (T / 2, ".95")]) + "</rect>"]
    for step in range(1, 7):
        inset = step * 28
        o.append(f'<rect x="{left + inset}" y="{STOP + BG * 2 + (step - 1) * BG}" '
                 f'width="{SHW * 2 - inset * 2}" height="{BG}" fill="{["#232a4d", "#1b2140"][step % 2]}"/>')
    for dx, length in ((-280, 7), (-190, 11), (-70, 15), (40, 9), (160, 13), (270, 6)):
        x = SCX + dx
        for i in range(length):
            wdt = max(BG, (length - i) * 3)
            o.append(f'<rect x="{x - wdt / 2}" y="{STOP + BG * 8 + i * BG}" width="{wdt}" height="{BG}" '
                     f'fill="{"#2f4a7a" if i % 2 else "#263c66"}"/>')
    o.append(f'<circle cx="{SCX - 40}" cy="{STOP + 125}" r="30" fill="none" stroke="#ffd166" stroke-width="6">'
             + anim("r", [(0, "24"), (T / 2, "38")]) + anim("opacity", [(0, ".9"), (T / 2, ".3")]) + "</circle>")
    o.append("</g>")
    return "".join(o)


# ---------------------------------------------------------------- weapons
def weapon(kind: str) -> str:
    """Drawn to the right of the sprite box; the rig flips it for left-facing fighters."""
    x0 = (SW - 3) * PX
    if kind == "katana":
        blade = "".join(f'<rect x="{x0 + i * PX}" y="{(12 - i) * PX}" width="{PX}" height="{PX}" fill="#eaf2ff"/>'
                        for i in range(11))
        edge = "".join(f'<rect x="{x0 + i * PX}" y="{(13 - i) * PX}" width="{PX}" height="{PX}" fill="#9aa7bd"/>'
                       for i in range(11))
        return (edge + blade
                + f'<rect x="{x0 - PX}" y="{12 * PX}" width="{PX * 2}" height="{PX * 2}" fill="#ffd166"/>'
                + f'<rect x="{x0 - PX * 4}" y="{13 * PX}" width="{PX * 3}" height="{PX}" fill="#6b4a2a"/>')
    if kind == "kunai":
        return (f'<rect x="{x0 - PX * 2}" y="{12 * PX}" width="{PX * 4}" height="{PX}" fill="#6b4a2a"/>'
                f'<rect x="{x0 + PX * 2}" y="{11 * PX}" width="{PX * 3}" height="{PX * 3}" fill="#dfe6f2"/>'
                f'<rect x="{x0 + PX * 5}" y="{12 * PX}" width="{PX * 2}" height="{PX}" fill="#9aa7bd"/>')
    if kind == "spear":
        shaft = "".join(f'<rect x="{x0 + i * PX}" y="{(14 - i) * PX}" width="{PX}" height="{PX}" fill="#c98b4b"/>'
                        for i in range(11))
        return (shaft
                + f'<rect x="{x0 + 11 * PX}" y="{2 * PX}" width="{PX * 2}" height="{PX * 4}" fill="#ffe14d"/>'
                + f'<rect x="{x0 + 10 * PX}" y="{4 * PX}" width="{PX * 4}" height="{PX}" fill="#fff7c2"/>')
    if kind == "staff":
        shaft = "".join(f'<rect x="{x0}" y="{(7 + i) * PX}" width="{PX}" height="{PX}" fill="#6b4a2a"/>'
                        for i in range(11))
        return (shaft
                + f'<circle cx="{x0 + PX / 2}" cy="{5 * PX}" r="{PX * 2.4}" fill="#b79cff"/>'
                + f'<circle cx="{x0 + PX / 2}" cy="{5 * PX}" r="{PX * 1.1}" fill="#f4f0ff"/>')
    return ""


# ---------------------------------------------------------------- extra kit parts
def wings() -> str:
    """A swept wing arm with primary feathers hanging from it, mirrored on both sides."""
    B = 12
    lengths = [3, 4, 6, 7, 7, 6, 4]        # feather lengths, longest toward the tip
    out = []
    for side in (-1, 1):
        base_x = SW * PX / 2 + side * 16
        base_y = 5 * PX
        for i, ln in enumerate(lengths):
            x = base_x + side * i * B - (B if side > 0 else 0)
            y = base_y - i * 7                     # the arm sweeps upward as it goes out
            out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{B}" height="{B}" fill="#5b6480"/>')
            for j in range(1, ln + 1):
                shade = "#f4f7ff" if j < ln - 1 else ("#aab6cc" if j < ln else "#7d879b")
                out.append(f'<rect x="{x:.0f}" y="{y + j * B:.0f}" width="{B}" height="{B}" fill="{shade}"/>')
    return "".join(out)


def dragon_spirit() -> str:
    """A continuous water serpent that arcs behind the Tidecaller and sways."""
    cx, cy = SW * PX / 2, 11 * PX
    seg, step = [], 0.055
    t = 0.0
    while t <= 1.0001:
        ang = -2.5 + t * 4.6                      # sweep around the body
        rad = 34 + t * 54
        x = cx + math.cos(ang) * rad
        y = cy + math.sin(ang) * rad * 0.72
        size = 20 - int(t * 9)
        shade = "#1d6fb8" if int(t * 20) % 2 else "#2a86d4"
        seg.append(f'<rect x="{x - size / 2:.0f}" y="{y - size / 2:.0f}" width="{size}" height="{size}" fill="{shade}"/>')
        seg.append(f'<rect x="{x - size / 4:.0f}" y="{y - size / 4:.0f}" width="{size / 2:.0f}" '
                   f'height="{size / 2:.0f}" fill="#9fe8ff"/>')
        t += step
    ang = 2.1
    hx, hy = cx + math.cos(ang) * 88, cy + math.sin(ang) * 88 * 0.72
    seg.append(f'<rect x="{hx - 16:.0f}" y="{hy - 14:.0f}" width="32" height="26" fill="#1d6fb8"/>')
    seg.append(f'<rect x="{hx - 14:.0f}" y="{hy - 22:.0f}" width="9" height="9" fill="#5fd6ff"/>')
    seg.append(f'<rect x="{hx + 5:.0f}" y="{hy - 22:.0f}" width="9" height="9" fill="#5fd6ff"/>')
    seg.append(f'<rect x="{hx - 9:.0f}" y="{hy - 6:.0f}" width="7" height="7" fill="#ff5a5a"/>')
    seg.append(f'<rect x="{hx + 4:.0f}" y="{hy - 6:.0f}" width="7" height="7" fill="#ff5a5a"/>')
    seg.append(f'<rect x="{hx + 14:.0f}" y="{hy + 2:.0f}" width="16" height="7" fill="#9fe8ff"/>')
    body = "".join(seg)
    piv = f"{cx} {cy}"
    return (f'<g opacity=".95">{body}'
            f'<animateTransform attributeName="transform" type="rotate" dur="{T}s" '
            f'repeatCount="indefinite" values="-7 {piv};7 {piv};-7 {piv}"/></g>')


def orbiting_swords() -> str:
    """Five blades circling the Bladedancer."""
    out = []
    cx, cy = SW * PX / 2, 12 * PX
    for i in range(5):
        a0 = i * 72
        out.append(
            f'<g><animateTransform attributeName="transform" type="rotate" dur="{T / 1.5}s" '
            f'repeatCount="indefinite" values="{a0} {cx} {cy};{a0 + 360} {cx} {cy}"/>'
            f'<g transform="translate({cx + 54} {cy})">'
            f'<rect x="-3" y="-22" width="7" height="34" fill="#dfe6f2"/>'
            f'<rect x="-3" y="-26" width="7" height="5" fill="#9aa7bd"/>'
            f'<rect x="-9" y="10" width="19" height="5" fill="#ffd166"/></g></g>')
    return "".join(out)


# ---------------------------------------------------------------- attack effects
def fx(kind: str) -> str:
    x, y = (SW + 3) * PX, 11 * PX
    if kind == "slash":
        d = f"M{x - 34} {y - 54} Q{x + 54} {y} {x - 34} {y + 54}"
        return (f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="9"/>'
                f'<path d="{d}" fill="none" stroke="#ff5a5a" stroke-width="4"/>')
    if kind == "fire":
        # a tapering jet: dark edge, orange body, pale core
        out = []
        for col in range(9):
            half = max(1, 4 - abs(col - 2) // 2 - col // 4)
            for row in range(-half, half + 1):
                if col > 5 and abs(row) == half:
                    continue
                if abs(row) == half:
                    c = "#c2410c"
                elif abs(row) == half - 1 or col > 6:
                    c = "#ff7a18"
                else:
                    c = "#ffd166" if col < 5 else "#ffe9a8"
                out.append(f'<rect x="{x + col * 12}" y="{y + row * 12}" width="12" height="12" fill="{c}"/>')
        for col, row in ((9, 0), (9, -1), (10, 0)):
            out.append(f'<rect x="{x + col * 12}" y="{y + row * 12}" width="12" height="12" fill="#ff7a18"/>')
        return "".join(out)
    if kind == "dragon":
        return "".join(f'<rect x="{x + i * 11}" y="{y + math.sin(i * .6) * 13:.0f}" width="13" height="13" '
                       f'fill="{"#1d6fb8" if i % 2 else "#5fd6ff"}"/>' for i in range(12))
    if kind == "light":
        return "".join(f'<rect x="{x}" y="{y - 42 + i * 12}" width="{82 - abs(i - 3) * 16}" height="8" '
                       f'fill="{"#ffe14d" if i % 2 else "#fff7c2"}"/>' for i in range(7))
    if kind == "swords":
        return "".join(f'<rect x="{x + i * 14}" y="{y - 26 + i * 9}" width="11" height="40" fill="#dfe6f2" '
                       f'transform="rotate({25 + i * 8} {x + i * 14} {y})"/>' for i in range(4))
    if kind == "arcane":
        return (f'<circle cx="{x + 28}" cy="{y}" r="30" fill="none" stroke="#b79cff" stroke-width="8"/>'
                f'<circle cx="{x + 28}" cy="{y}" r="14" fill="#f4f0ff"/>'
                f'<circle cx="{x + 28}" cy="{y}" r="42" fill="none" stroke="#6c4bd8" stroke-width="4" opacity=".75"/>')
    return ""


def impact(col: str) -> str:
    spikes = "".join(
        f'<rect x="{math.cos(i * .785) * 22 - 5:.0f}" y="{math.sin(i * .785) * 22 - 5:.0f}" '
        f'width="11" height="11" fill="{col}"/>' for i in range(8))
    return (spikes + f'<rect x="-26" y="-6" width="52" height="12" fill="{col}"/>'
            f'<rect x="-6" y="-26" width="12" height="52" fill="{col}"/>'
            f'<rect x="-13" y="-13" width="26" height="26" fill="#ffffff"/>')


# ---------------------------------------------------------------- staging
# (x along the deck, height above it, facing, attack time)
# Duellists stand close enough that an attack actually reaches the other one.
SLOTS = [(10, 0, 1, 0.7), (150, 0, -1, 2.1),          # samurai vs shinobi, left of the deck
         (285, 175, 1, 3.5), (425, 190, -1, 4.8),     # tidecaller vs seraph, airborne
         (400, 0, 1, 6.2), (540, 0, -1, 7.5)]         # bladedancer vs arcanist, right of the deck
DUELS = {0: 1, 1: 0, 2: 3, 3: 2, 4: 5, 5: 4}


def fighter(i: int) -> str:
    f = FIGHTERS[i]
    x_deck, lift, face, t_atk = SLOTS[i]
    sx, sy = SCX - SHW + 24 + x_deck, STOP - SH * PX - lift
    t_hit = SLOTS[DUELS[i]][3]

    lunge = [(0.0, "0 0"), (t_atk - 0.5, "0 0"), (t_atk - 0.22, "-16 0"),
             (t_atk + 0.05, "70 0"), (t_atk + 0.5, "22 0"), (t_atk + 1.2, "0 0")]
    recoil = [(0.0, "0 0"), (t_hit + 0.02, "0 0"), (t_hit + 0.2, "-52 -16"), (t_hit + 1.0, "0 0")]
    bob = [(0.0, "0 0"), (T / 4, "0 -8"), (T / 2, "0 0"), (3 * T / 4, "0 -8")]
    swing = [(0.0, "0"), (t_atk - 0.34, "0"), (t_atk - 0.18, "-62"), (t_atk + 0.1, "74"), (t_atk + 0.7, "0")]
    flash = [(0.0, "0"), (t_atk - 0.14, "0"), (t_atk + 0.02, "1"), (t_atk + 0.5, "0")]
    burst = [(0.0, "0"), (t_hit, "0"), (t_hit + 0.05, ".95"), (t_hit + 0.34, "0")]
    pop = [(0.0, "1 1"), (t_atk - 0.1, "0.55 0.8"), (t_atk + 0.3, "1.3 1.12")]

    g = [f'<g transform="translate({sx} {sy})">',
         f"<g>{anim('transform', bob, tag='animateTransform', extra=TR)}",
         f"<g>{anim('transform', recoil, tag='animateTransform', extra=TR)}",
         f"<g>{anim('transform', lunge, tag='animateTransform', extra=TR)}"]

    flip = "" if face > 0 else f' transform="translate({SW * PX} 0) scale(-1 1)"'
    g.append(f"<g{flip}>")
    if f.get("wings"):
        g.append(wings())
    if f.get("fx") == "dragon":
        g.append(dragon_spirit())
    g.append(grid_path(f["body"]))
    if f.get("crest"):
        g.append(grid_path([mk(*f["crest"])] + [mk()] * (SH - 1)))
    if f.get("mask"):
        g.append(f'<rect x="{6 * PX}" y="{7 * PX}" width="{10 * PX}" height="{2 * PX}" fill="#3a2a46"/>'
                 f'<rect x="{6 * PX}" y="{7 * PX}" width="{10 * PX}" height="{PX}" fill="#ff5a5a"/>')
    if f.get("hood"):
        g.append(f'<path fill="{PAL["P"]}" d="M{7 * PX} {PX} L{11 * PX} {-3 * PX} L{15 * PX} {PX} Z"/>')
    if f.get("fx") == "swords":
        g.append(orbiting_swords())
    if f["weapon"]:
        g.append(f'<g transform="translate({SW * PX / 2} {13 * PX})">'
                 + anim("transform", swing, tag="animateTransform", extra=RO)
                 + f'<g transform="translate({-SW * PX / 2} {-13 * PX})">{weapon(f["weapon"])}</g></g>')
    g.append(f'<g opacity="0">{anim("opacity", flash)}'
             f'<g>{anim("transform", pop, tag="animateTransform", extra=SC)}{fx(f["fx"])}</g></g>')
    g.append("</g>")

    g.append(f'<g opacity="0">{anim("opacity", burst)}'
             f'<g transform="translate({SW * PX / 2} {11 * PX})">{impact(FIGHTERS[DUELS[i]]["col"])}</g></g>')
    g.append("</g></g></g></g>")
    return "".join(g)


# ---------------------------------------------------------------- stats overlay
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 752, 36, 426, 374
PAD = 16
STATS = [("PUBLIC REPOS", "8"), ("COMMITS SHIPPED", "58"),
         ("LANGUAGES", "PYTHON / R"), ("TESTS GREEN", "39 + 11")]
LINES = ["SINGLE-CELL  24,119 CELLS", "MOLECULES    AUROC .923>.847",
         "MRI          48 HELD-OUT PTS", "SLEEP EEG    KAPPA 0.73",
         "BIOSTATS     858 RECORDS"]
FOOTER = "BME + CS, UT AUSTIN"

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
    o = [f'<rect x="{PANEL_X + 6}" y="{PANEL_Y + 7}" width="{PANEL_W}" height="{PANEL_H}" fill="#04050c" opacity=".6"/>',
         f'<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" fill="#f7f8fb" opacity=".95"/>',
         f'<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" fill="none" stroke="#0f0b14" stroke-width="4"/>',
         f'<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="34" fill="#0f0b14"/>',
         f'<path fill="#f7f8fb" d="{text_path("FAHIM JAHINGIR", PANEL_X + PAD, PANEL_Y + 11, 2)}"/>',
         f'<path fill="#6fe3ff" d="{text_path("PLAYER 1", PANEL_X + PANEL_W - PAD - text_w("PLAYER 1", 2), PANEL_Y + 11, 2)}"/>']
    y = PANEL_Y + 56
    for label, value in STATS:
        o.append(f'<path fill="#4a5568" d="{text_path(label, PANEL_X + PAD, y, 2)}"/>')
        o.append(f'<path fill="#0f0b14" d="{text_path(value, PANEL_X + PANEL_W - PAD - text_w(value, 3), y - 4, 3)}"/>')
        y += 30
    o.append(f'<rect x="{PANEL_X + PAD}" y="{y - 4}" width="{PANEL_W - 2 * PAD}" height="2" fill="#c9cfdd"/>')
    y += 14
    o.append(f'<path fill="#0f0b14" d="{text_path("WHAT I BUILT", PANEL_X + PAD, y, 2)}"/>')
    y += 24
    for i, line in enumerate(LINES):
        o.append(f'<path fill="#2b3346" d="{text_path(line, PANEL_X + PAD + 10, y, 2)}"/>')
        o.append(f'<rect x="{PANEL_X + PAD}" y="{y + 1}" width="4" height="12" fill="#6fe3ff" opacity="0">'
                 + anim("opacity", [(0, "0"), (i * T / 5, "0"), (i * T / 5 + 0.1, "1"),
                                    ((i + 1) * T / 5 - 0.1, "1"), ((i + 1) * T / 5, "0")]) + "</rect>")
        y += 20
    y += 12
    o.append(f'<rect x="{PANEL_X + PAD}" y="{y}" width="{PANEL_W - 2 * PAD}" height="12" fill="#e4e8f0"/>')
    o.append(f'<rect x="{PANEL_X + PAD}" y="{y}" width="0" height="12" fill="#6fe3ff">'
             + anim("width", [(0, "0"), (T * 0.8, f"{PANEL_W - 2 * PAD}")]) + "</rect>")
    o.append(f'<path fill="#4a5568" d="{text_path(FOOTER, PANEL_X + PAD, y + 22, 2)}"/>')
    return "".join(o)


def build() -> str:
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'shape-rendering="crispEdges" role="img" aria-label="Pixel-art brawl: six fighters sharing one '
         f'face trade sword, fire, water, light and arcane attacks above a floating platform, beside a stats panel">',
         f'<clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
         '<g clip-path="url(#f)">', background(), stage()]
    o += [fighter(i) for i in range(len(FIGHTERS))]
    o.append(panel())
    o.append("</g></svg>")
    return "".join(o)


if __name__ == "__main__":
    for f in FIGHTERS:
        assert len(f["body"]) == SH and all(len(r) == SW for r in f["body"]), f"{f['name']}: bad grid"
    inner = PANEL_W - 2 * PAD
    for txt in [*LINES, FOOTER, "WHAT I BUILT"]:
        assert text_w(txt, 2) <= inner, f"{txt!r} overflows the panel"
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")


def sheet() -> str:
    """Debug view: every fighter drawn large, side by side, so designs can be judged."""
    s, gap = 9, 85
    cw = SW * s + gap * 4
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw * len(FIGHTERS)}" height="{SH * s + 180}" '
           f'shape-rendering="crispEdges"><rect width="100%" height="100%" fill="#1a1d2b"/>']
    for i, f in enumerate(FIGHTERS):
        ox = i * cw + gap * 2
        out.append(f'<g transform="translate({ox} 60)">')
        scale = s / PX
        out.append(f'<g transform="scale({scale})">')
        if f.get("wings"):
            out.append(wings())
        if f.get("fx") == "dragon":
            out.append(dragon_spirit())
        out.append(grid_path(f["body"]))
        if f.get("crest"):
            out.append(grid_path([mk(*f["crest"])] + [mk()] * (SH - 1)))
        if f.get("mask"):
            out.append(f'<rect x="{6 * PX}" y="{7 * PX}" width="{10 * PX}" height="{2 * PX}" fill="#3a2a46"/>'
                   f'<rect x="{6 * PX}" y="{7 * PX}" width="{10 * PX}" height="{PX}" fill="#ff5a5a"/>')
        if f.get("hood"):
            out.append(f'<path fill="{PAL["P"]}" d="M{7 * PX} {PX} L{11 * PX} {-3 * PX} L{15 * PX} {PX} Z"/>')
        if f.get("fx") == "swords":
            out.append(orbiting_swords())
        if f["weapon"]:
            out.append(weapon(f["weapon"]))
        out.append(f'<g opacity=".95">{fx(f["fx"])}</g>')
        out.append("</g>")
        out.append(f'<path fill="#dfe6f2" d="{text_path(f["name"], 0, SH * s + 24, 2)}"/>')
        out.append("</g>")
    out.append("</svg>")
    return "".join(out)
