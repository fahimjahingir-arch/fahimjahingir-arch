"""Build profile.svg: the pixel character on the left, a player-select panel on the right.

The character art is a PNG made by pixel/reskin.js (the reference illustration with the skin
recoloured) and is embedded here; the panel is drawn as vectors so the text stays crisp.
Run:  python make_profile.py
"""

from __future__ import annotations

import base64
import random
from pathlib import Path

from make_hero import FONT, text_path, text_w  # shared 5x7 pixel font

W, H, T = 1200, 520, 10.0
OUT = Path(__file__).with_name("profile.svg")
ART = Path(__file__).with_name("pixel") / "reskin_full.png"

ART_X, ART_Y, ART_SCALE = 26, 18, 1.38
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 548, 28, 616, 478
TR = 'type="translate" additive="sum"'
PAD = 22

NAME = "FAHIM JAHINGIR"
CLASS_LINE = "RESEARCH ENGINEER"
STATS = [("REPOS", "8", .55), ("COMMITS", "58", .72),
         ("TESTS GREEN", "50", .66), ("LANGUAGES", "PY / R", .5)]
ABILITIES = [
    ("PSEUDOBULK ATLAS", "24,119 CELLS, 8 DONORS"),
    ("SCAFFOLD SPLIT", "AUROC .923 > .847"),
    ("ONCOSCOPE", "48 HELD-OUT PATIENTS"),
    ("SOMNUS", "KAPPA 0.73, UNSEEN PEOPLE"),
    ("SCREENING STATS", "858 PATIENT RECORDS"),
]


def anim(attr, frames, tag="animate", extra=""):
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


def background():
    rr = random.Random(5)
    B = 10
    o = [f'<rect width="{W}" height="{H}" fill="#070910"/>']
    for cx, cy, rad, col in ((300, 220, 320, "#16204a"), (190, 430, 230, "#1d1640"),
                             (880, 120, 240, "#191334")):
        cells = [(gx, gy) for gy in range(0, H, B) for gx in range(0, W, B)
                 if ((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2 < 1
                 and rr.random() > (((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2) * 1.15]
        o.append('<path fill="%s" opacity=".5" d="%s"/>' % (
            col, "".join(f"M{x} {y}h{B}v{B}h{-B}z" for x, y in cells)))
    stars = [(rr.randrange(0, W, B), rr.randrange(0, H, B)) for _ in range(95)]
    o.append('<path fill="#cfe0ff" opacity=".5" d="%s"/>' % "".join(
        f"M{x} {y}h5v5h-5z" for x, y in stars))
    return "".join(o)


def art():
    data = base64.b64encode(ART.read_bytes()).decode()
    w, h = 340 * ART_SCALE, 350 * ART_SCALE
    # a slow float, so the piece breathes without the art itself being re-drawn
    float_ = anim("transform", [(0, "0 0"), (T / 2, "0 -8")], tag="animateTransform", extra=TR)
    return (f'<g>{float_}'
            f'<image x="{ART_X}" y="{ART_Y}" width="{w:.0f}" height="{h:.0f}" '
            f'image-rendering="pixelated" preserveAspectRatio="xMidYMid meet" '
            f'href="data:image/png;base64,{data}"/></g>')


def panel():
    x, y, w = PANEL_X, PANEL_Y, PANEL_W
    o = [f'<rect x="{x + 7}" y="{y + 8}" width="{w}" height="{PANEL_H}" fill="#03040a" opacity=".65"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{PANEL_H}" fill="#f5f7fc" opacity=".96"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{PANEL_H}" fill="none" stroke="#0d0a14" stroke-width="5"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="44" fill="#0d0a14"/>',
         f'<path fill="#8fd9ff" d="{text_path("SELECT PLAYER", x + PAD, y + 15, 2)}"/>',
         f'<path fill="#ffd98a" d="{text_path("P1", x + w - PAD - text_w("P1", 3), y + 12, 3)}"/>']
    cy = y + 70
    o.append(f'<path fill="#0d0a14" d="{text_path(NAME, x + PAD, cy, 5)}"/>')
    cy += 46
    o.append(f'<path fill="#5a6678" d="{text_path(CLASS_LINE, x + PAD, cy, 2)}"/>')
    cy += 24
    o.append(f'<rect x="{x + PAD}" y="{cy}" width="{w - 2 * PAD}" height="3" fill="#0d0a14"/>')
    cy += 20
    for label, value, frac in STATS:
        o.append(f'<path fill="#5a6678" d="{text_path(label, x + PAD, cy, 2)}"/>')
        o.append(f'<path fill="#0d0a14" d="{text_path(value, x + w - PAD - text_w(value, 2), cy, 2)}"/>')
        cy += 17
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="{w - 2 * PAD}" height="12" fill="#dde3ee"/>')
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="0" height="12" fill="#3f8fd0">'
                 + anim("width", [(0, "0"), (T * .5, f"{(w - 2 * PAD) * frac:.0f}")]) + "</rect>")
        cy += 20
    cy += 10
    o.append(f'<path fill="#0d0a14" d="{text_path("SPECIAL ABILITY:", x + PAD, cy, 2)}"/>')
    cy += 26
    for i, (name, detail) in enumerate(ABILITIES):
        o.append(f'<path fill="#8f1f33" d="{text_path(name, x + PAD + 14, cy, 2)}"/>')
        o.append(f'<path fill="#5a6678" d="{text_path(detail, x + PAD + 14 + text_w(name, 2) + 16, cy, 2)}"/>')
        o.append(f'<rect x="{x + PAD}" y="{cy + 1}" width="7" height="12" fill="#8fd9ff" opacity="0">'
                 + anim("opacity", [(0, "0"), (i * T / 5, "0"), (i * T / 5 + .1, "1"),
                                    ((i + 1) * T / 5 - .1, "1"), ((i + 1) * T / 5, "0")]) + "</rect>")
        cy += 24
    assert cy + 8 <= y + PANEL_H, f"panel content runs to {cy}, panel ends at {y + PANEL_H}"
    for label, _, _ in STATS:
        assert text_w(label, 2) + 40 <= w - 2 * PAD, label
    for name, detail in ABILITIES:
        assert text_w(name, 2) + 16 + text_w(detail, 2) + 14 <= w - 2 * PAD, f"{name} line too wide"
    return "".join(o)


def build():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-label="Pixel-art character with a frost dragon spirit beside a '
            f'player-select panel listing Fahim Jahingir\'s projects and stats">'
            f'<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>'
            f'<g clip-path="url(#c)">{background()}{art()}{panel()}</g></svg>')


if __name__ == "__main__":
    assert ART.exists(), f"missing {ART}"
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")
