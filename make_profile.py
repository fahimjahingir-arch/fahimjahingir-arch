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
FRAMES_DIR = Path(__file__).with_name("pixel") / "frames"

# the shot, in seconds on the shared loop
CHARGE_T, FIRE_T, HOLD_T, FADE_T = 2.3, 3.1, 6.3, 7.0
BEAM_X, BEAM_H, BEAM_W = 326, 164, 234          # the beam spans from his hand to the panel border
HAND_X, HAND_Y = 338, 322                       # where the charge glow gathers

ART_X, ART_Y, ART_SCALE = 8, 22, 1.30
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
    recoil = anim("transform", [(0, "0 0"), (CHARGE_T, "0 0"), (FIRE_T - 0.06, "7 0"),
                                (FIRE_T + 0.12, "-9 0"), (HOLD_T, "-5 0"), (FADE_T + 0.4, "0 0")],
                  tag="animateTransform", extra=TR)
    return (f'<g>{float_}<g>{recoil}'
            f'<image x="{ART_X}" y="{ART_Y}" width="{w:.0f}" height="{h:.0f}" '
            f'image-rendering="pixelated" preserveAspectRatio="xMidYMid meet" '
            f'href="data:image/png;base64,{data}"/></g></g>')


def beam():
    """Eight frames of the ice beam, shown one at a time while the shot is firing."""
    files = sorted(FRAMES_DIR.glob("beam_*.png"))[::2][:8]
    assert files, "no beam frames; run node pixel/beam.js first"
    n = len(files)
    slot = 0.085                                  # seconds each frame is on screen
    out = [f'<g>']
    for i, f in enumerate(files):
        data = base64.b64encode(f.read_bytes()).decode()
        # build the on/off pattern for this frame across the firing window
        times, vals = [0.0], ["0"]
        t = FIRE_T + i * slot
        while t < HOLD_T:
            times += [t, t + slot]
            vals += ["1", "0"]
            t += slot * n
        times.append(T)
        vals.append("0")
        kt = ";".join(f"{min(1.0, x / T):.4f}" for x in times)
        out.append(f'<image x="{BEAM_X}" y="{HAND_Y - BEAM_H // 2}" width="{BEAM_W}" height="{BEAM_H}" '
                   f'preserveAspectRatio="none" image-rendering="pixelated" opacity="0" '
                   f'href="data:image/png;base64,{data}">'
                   f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" '
                   f'calcMode="discrete" keyTimes="{kt}" values="{";".join(vals)}"/></image>')
    out.append("</g>")
    return "".join(out)


def charge():
    """A knot of frost gathering at his hand just before the shot."""
    o = []
    for r, col, op in ((26, "#2f8fd0", ".55"), (15, "#6fd0f5", ".8"), (7, "#eaf9ff", "1")):
        o.append(f'<circle cx="{HAND_X}" cy="{HAND_Y}" r="0" fill="{col}" opacity="{op}">'
                 + anim("r", [(0, "0"), (CHARGE_T, "0"), (FIRE_T - 0.08, str(r)),
                              (FIRE_T + 0.25, "0")]) + "</circle>")
    return "".join(o)


def impact():
    """The panel's left edge freezes over where the beam lands, then clears."""
    x, y, h = PANEL_X, PANEL_Y, PANEL_H
    on = [(0, "0"), (FIRE_T + 0.18, "0"), (FIRE_T + 0.42, "1"), (HOLD_T, "1"), (FADE_T, "0")]
    o = [f'<g>']
    # a sheet of ice climbing the border
    o.append(f'<rect x="{x - 3}" y="{y}" width="7" height="{h}" fill="#eaf9ff" opacity="0">'
             + anim("opacity", on) + "</rect>")
    o.append(f'<rect x="{x - 14}" y="{y}" width="34" height="{h}" fill="#6fd0f5" opacity="0" rx="3">'
             + anim("opacity", [(t, str(float(v) * 0.55)) for t, v in on]) + "</rect>")
    o.append(f'<rect x="{x - 4}" y="{y}" width="12" height="{h}" fill="#c9f0ff" opacity="0">'
             + anim("opacity", [(t, str(float(v) * 0.9)) for t, v in on]) + "</rect>")
    # frost spikes biting into the panel
    for i in range(9):
        yy = y + 18 + i * (h - 36) / 8
        ln = 26 if i % 2 else 44
        o.append(f'<path fill="#eaf9ff" opacity="0" d="M{x} {yy - 9:.0f} L{x + ln} {yy:.0f} '
                 f'L{x} {yy + 9:.0f} Z">' + anim("opacity", [(t, str(float(v) * 0.85)) for t, v in on])
                 + "</path>")
    # a brief flash at the point of contact
    o.append(f'<circle cx="{x}" cy="{HAND_Y}" r="0" fill="#ffffff" opacity=".9">'
             + anim("r", [(0, "0"), (FIRE_T + 0.16, "0"), (FIRE_T + 0.3, "46"),
                          (FIRE_T + 0.7, "0")]) + "</circle>")
    o.append("</g>")
    return "".join(o)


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
            f'<g clip-path="url(#c)">{background()}{art()}{charge()}{beam()}{panel()}{impact()}</g></svg>')


if __name__ == "__main__":
    assert ART.exists(), f"missing {ART}"
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")
