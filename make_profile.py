"""Build profile.svg: a character-select screen.

What this does and does not do, after several attempts that did not work:

* The artwork is left alone. Earlier versions pasted a hand-drawn arm and a rune circle onto
  it; side by side with the illustration those read as flat two-tone shapes in a different
  visual language, and they were the main reason the piece looked wrong.
* The one effect that did hold up is the beam, because it comes from the skill's effect
  system and shares the artwork's dithered, torn quality. So the frost now bursts out of the
  portrait frame itself and freezes the data panel: no invented anatomy, and the source of
  the power is the art.
* Everything else is interface, which is what code is actually good at: exact layout, type
  hierarchy, scanlines, bars, a cursor.

Run:  python make_profile.py
"""

from __future__ import annotations

import base64
import random
from pathlib import Path

from make_hero import FONT, text_path, text_w  # shared 5x7 pixel font

W, H, T = 1200, 560, 10.0
OUT = Path(__file__).with_name("profile.svg")
PIX = Path(__file__).with_name("pixel")
ART = PIX / "art_q.png"
FX = PIX / "fx"

INK = "#0b0a12"          # frame and text
PAPER = "#f3f6fb"        # panel fill
MUTE = "#5d6678"         # secondary text
ICE = "#6fd0f5"
ICE_PALE = "#c9f0ff"
ACCENT = "#9e2b38"       # the crimson from the artwork

# --- layout -------------------------------------------------------------------
PORT = dict(x=36, y=42, w=486, h=498)        # portrait frame
PANEL = dict(x=556, y=42, w=608, h=498)      # data panel
PAD = 24
ART_W, ART_H = 340, 350
ART_SCALE = min((PORT["w"] - 36) / ART_W, (PORT["h"] - 78) / ART_H)
ART_X = PORT["x"] + (PORT["w"] - ART_W * ART_SCALE) / 2
ART_Y = PORT["y"] + 16

# --- the shot, in seconds on the loop ------------------------------------------
# charge -> wind back -> snap forward -> fire -> settle, the shape of an anime special
CHARGE_T, SNAP_T, FIRE_T, HOLD_T, FADE_T = 1.9, 3.3, 3.5, 6.6, 7.6
ORB = dict(ax=289, ay=258, size=104)           # the charge, at his hand in artwork coordinates
FIGURE = dict(x=207, y=153, w=73, h=183)        # the patch that moves him, not the dragon

NAME = "FAHIM JAHINGIR"
TITLE = "RESEARCH ENGINEER"
PLATE = "TIDECALLER"
STATS = [("REPOS", "8", .55), ("COMMITS", "58", .72),
         ("TESTS GREEN", "50", .66), ("LANGUAGES", "PY / R", .50)]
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


def frames_anim(kind, x, y, w, h, t0, t1, mode, lo=0, hi=None, slot=0.075, extra=""):
    files = sorted(FX.glob(f"{kind}_*.png"), key=lambda f: int(f.stem.split("_")[1]))[lo:hi]
    assert files, f"no {kind} frames in {FX}"
    n, out = len(files), []
    for i, f in enumerate(files):
        data = base64.b64encode(f.read_bytes()).decode()
        times, vals = [0.0], ["0"]
        if mode == "cycle":
            t = t0 + i * slot
            while t < t1:
                times += [t, min(t1, t + slot)]
                vals += ["1", "0"]
                t += slot * n
        else:
            span = (t1 - t0) / n
            times += [t0 + i * span, t1 if i == n - 1 else t0 + (i + 1) * span]
            vals += ["1", "0"]
        times.append(T)
        vals.append("0")
        kt = ";".join(f"{min(1.0, max(0.0, v / T)):.4f}" for v in times)
        out.append(f'<image x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" '
                   f'preserveAspectRatio="none" image-rendering="pixelated" opacity="0" {extra} '
                   f'href="data:image/png;base64,{data}">'
                   f'<animate attributeName="opacity" dur="{T}s" repeatCount="indefinite" '
                   f'calcMode="discrete" keyTimes="{kt}" values="{";".join(vals)}"/></image>')
    return "".join(out)


# --- background ---------------------------------------------------------------
def background():
    rr = random.Random(11)
    B = 10
    o = [f'<rect width="{W}" height="{H}" fill="#05060d"/>']
    for cx, cy, rad, col in ((260, 250, 340, "#131c40"), (960, 180, 300, "#191233")):
        cells = [(gx, gy) for gy in range(0, H, B) for gx in range(0, W, B)
                 if ((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2 < 1
                 and rr.random() > (((gx - cx) / rad) ** 2 + ((gy - cy) / rad) ** 2) * 1.1]
        o.append('<path fill="%s" opacity=".45" d="%s"/>' % (
            col, "".join(f"M{x} {y}h{B}v{B}h{-B}z" for x, y in cells)))
    stars = [(rr.randrange(0, W, 5), rr.randrange(0, H, 5)) for _ in range(120)]
    o.append('<path fill="#c8d8ff" opacity=".42" d="%s"/>' % "".join(
        f"M{x} {y}h4v4h-4z" for x, y in stars))
    return "".join(o)


def scanlines():
    """One CRT treatment over everything, so the art and the interface share a surface."""
    rows = "".join(f'<rect y="{y}" width="{W}" height="2"/>' for y in range(0, H, 4))
    return f'<g fill="#000000" opacity=".16">{rows}</g>'


def brackets(x, y, w, h, size=22, col=ICE):
    """Corner brackets, the standard way a select screen marks a live slot."""
    o = []
    for cx, cy, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        o.append(f'<path fill="none" stroke="{col}" stroke-width="5" '
                 f'd="M{cx + sx * size} {cy} H{cx} V{cy + sy * size}"/>')
    return "".join(o)


# --- portrait -----------------------------------------------------------------
def portrait():
    p = PORT
    data = base64.b64encode(ART.read_bytes()).decode()
    aw, ah = ART_W * ART_SCALE, ART_H * ART_SCALE
    tr = 'type="translate" additive="sum"'
    float_ = anim("transform", [(0, "0 0"), (T / 2, "0 -5")], tag="animateTransform", extra=tr)
    plate_h = 46
    o = [f'<rect x="{p["x"]}" y="{p["y"]}" width="{p["w"]}" height="{p["h"]}" fill="#0a0f1e" '
         f'stroke="{INK}" stroke-width="5"/>',
         f'<rect x="{p["x"] + 8}" y="{p["y"] + 8}" width="{p["w"] - 16}" height="{p["h"] - 16}" '
         f'fill="none" stroke="#1d2744" stroke-width="2"/>',
         f'<g>{float_}<image x="{ART_X:.0f}" y="{ART_Y:.0f}" width="{aw:.0f}" '
         f'height="{ah:.0f}" image-rendering="pixelated" href="data:image/png;base64,{data}"/>'
         f'{figure()}{orb()}</g>']
    # name plate along the bottom of the frame
    py = p["y"] + p["h"] - plate_h - 10
    o.append(f'<rect x="{p["x"] + 10}" y="{py}" width="{p["w"] - 20}" height="{plate_h}" fill="{INK}"/>')
    o.append(f'<path fill="{ICE}" d="{text_path(PLATE, p["x"] + 26, py + 16, 3)}"/>')
    o.append(f'<path fill="{MUTE}" d="'
             f'{text_path("FROST SPIRIT", p["x"] + p["w"] - 26 - text_w("FROST SPIRIT", 2), py + 19, 2)}"/>')
    o.append(brackets(p["x"], p["y"], p["w"], p["h"]))
    return "".join(o)


def figure():
    """Only he winds back and lunges: a patch of the artwork resampled around his body,
    so the dragon behind him does not move with him."""
    fx_ = ART_X + FIGURE["x"] * ART_SCALE
    fy = ART_Y + FIGURE["y"] * ART_SCALE
    fw, fh = FIGURE["w"] * ART_SCALE, FIGURE["h"] * ART_SCALE
    wind = frames_anim("char", fx_, fy, fw, fh, CHARGE_T, FIRE_T, "progress", lo=0, hi=5)
    settle = frames_anim("char", fx_, fy, fw, fh, FIRE_T, FADE_T + 0.6, "progress", lo=5)
    return wind + settle


def orb():
    """The charge gathering in front of him, growing until the release."""
    cx = ART_X + ORB["ax"] * ART_SCALE
    cy = ART_Y + ORB["ay"] * ART_SCALE
    sz = ORB["size"]
    return frames_anim("orb", cx - sz / 2, cy - sz / 2, sz, sz, CHARGE_T, SNAP_T, "progress")


# --- the shot: frost bursts out of the frame and freezes the panel -------------
def blast():
    gap_x0 = ART_X + ORB["ax"] * ART_SCALE
    gap_x1 = PANEL["x"] + 10
    mid_y = ART_Y + ORB["ay"] * ART_SCALE
    beam = frames_anim("beam", gap_x0, mid_y - 78, gap_x1 - gap_x0, 156, FIRE_T, HOLD_T, "cycle")
    # frost on the panel's border, mirrored so the crystals grow back toward the beam
    x, w = PANEL["x"] - 54, 66
    ice = (f'<g transform="translate({2 * x + w} 0) scale(-1 1)">'
           + frames_anim("impact", x, PANEL["y"], w, PANEL["h"], FIRE_T + 0.25, HOLD_T, "progress")
           + "</g>")
    flash = (f'<circle cx="{PANEL["x"]}" cy="{mid_y}" r="0" fill="#ffffff" opacity=".8">'
             + anim("r", [(0, "0"), (FIRE_T + 0.18, "0"), (FIRE_T + 0.36, "60"), (FIRE_T + 0.9, "0")])
             + "</circle>")
    # the frame's own brackets flare as the power leaves it
    flare = (f'<g opacity="0">{anim("opacity", [(0, "0"), (FIRE_T - 0.2, "0"), (FIRE_T + 0.1, "1"), (HOLD_T, ".5"), (FADE_T, "0")])}'
             + brackets(PORT["x"], PORT["y"], PORT["w"], PORT["h"], 22, ICE_PALE) + "</g>")
    return ice + beam + flash + flare


# --- data panel ---------------------------------------------------------------
def panel():
    p = PANEL
    x, y, w = p["x"], p["y"], p["w"]
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{p["h"]}" fill="{PAPER}" opacity=".97"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{p["h"]}" fill="none" stroke="{INK}" stroke-width="5"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="46" fill="{INK}"/>',
         f'<path fill="{ICE}" d="{text_path("SELECT PLAYER", x + PAD, y + 16, 2)}"/>',
         f'<path fill="#ffd98a" d="{text_path("P1", x + w - PAD - text_w("P1", 3), y + 13, 3)}"/>']
    cy = y + 74
    o.append(f'<path fill="{INK}" d="{text_path(NAME, x + PAD, cy, 4)}"/>')
    cy += 40
    o.append(f'<path fill="{MUTE}" d="{text_path(TITLE, x + PAD, cy, 2)}"/>')
    cy += 22
    o.append(f'<rect x="{x + PAD}" y="{cy}" width="{w - 2 * PAD}" height="3" fill="{INK}"/>')
    cy += 18

    for label, value, frac in STATS:
        o.append(f'<path fill="{MUTE}" d="{text_path(label, x + PAD, cy, 2)}"/>')
        o.append(f'<path fill="{INK}" d="{text_path(value, x + w - PAD - text_w(value, 2), cy, 2)}"/>')
        cy += 16
        track = w - 2 * PAD
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="{track}" height="13" fill="#dde3ee"/>')
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="0" height="13" fill="#2f7fc0">'
                 + anim("width", [(0, "0"), (T * .45, f"{track * frac:.0f}")]) + "</rect>")
        # the bar's leading edge catches the ice colour
        o.append(f'<rect x="{x + PAD}" y="{cy}" width="0" height="13" fill="{ICE}" opacity=".9">'
                 + anim("width", [(0, "0"), (T * .45, f"{max(4, track * frac * 0.06):.0f}")])
                 + anim("x", [(0, f"{x + PAD}"), (T * .45, f"{x + PAD + track * frac - 6:.0f}")]) + "</rect>")
        cy += 18

    cy += 8
    o.append(f'<path fill="{INK}" d="{text_path("SPECIAL ABILITY", x + PAD, cy, 2)}"/>')
    cy += 24
    for i, (name, detail) in enumerate(ABILITIES):
        o.append(f'<path fill="{ACCENT}" d="{text_path(name, x + PAD + 18, cy, 2)}"/>')
        o.append(f'<path fill="{MUTE}" d="'
                 f'{text_path(detail, x + PAD + 18 + text_w(name, 2) + 18, cy, 2)}"/>')
        o.append(f'<path fill="{ICE}" opacity="0" d="'
                 f'M{x + PAD} {cy} l10 6 l-10 6 z">'
                 + anim("opacity", [(0, "0"), (i * T / 5, "0"), (i * T / 5 + .08, "1"),
                                    ((i + 1) * T / 5 - .08, "1"), ((i + 1) * T / 5, "0")]) + "</path>")
        cy += 23

    foot = y + p["h"] - 30
    o.append(f'<rect x="{x + PAD}" y="{foot - 16}" width="{w - 2 * PAD}" height="2" fill="#c9d1e0"/>')
    o.append(f'<path fill="{INK}" opacity="1" d="{text_path("PRESS START", x + PAD, foot, 2)}">'
             + anim("opacity", [(0, "1"), (T * .25, "0"), (T * .5, "1"), (T * .75, "0")]) + "</path>")
    o.append(f'<path fill="{MUTE}" d="'
             f'{text_path("BME + CS, UT AUSTIN", x + w - PAD - text_w("BME + CS, UT AUSTIN", 2), foot, 2)}"/>')
    assert cy < foot - 24, f"panel content runs to {cy}, footer at {foot}"
    return "".join(o)


def shake():
    """A short kick at the release. Two pixels is plenty; more reads as a glitch."""
    return anim("transform",
                [(0, "0 0"), (FIRE_T, "0 0"), (FIRE_T + 0.06, "-3 2"), (FIRE_T + 0.14, "3 -2"),
                 (FIRE_T + 0.22, "-2 1"), (FIRE_T + 0.34, "0 0")],
                tag="animateTransform", extra='type="translate" additive="sum"')


def build():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-label="Character select screen: a frost spirit portrait on the left, '
            f'and a panel listing Fahim Jahingir\'s projects and statistics on the right">'
            f'<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
            f'<g clip-path="url(#c)"><g>{shake()}{background()}{portrait()}{panel()}{blast()}</g>'
            f'{scanlines()}</g></svg>')


if __name__ == "__main__":
    assert ART.exists(), f"missing {ART}"
    assert PORT["x"] + PORT["w"] < PANEL["x"], "portrait and panel overlap"
    assert PANEL["x"] + PANEL["w"] <= W - 30, "panel runs off the canvas"
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB)")
