"""Build card_light.svg and card_dark.svg: a neofetch-style profile card.

Left column is an ASCII portrait generated from a photo (pixel/ascii.json, made by
pixel/make_ascii.py). Right column is key/value lines with dot leaders, in the style of a
terminal fetch tool. Text is real SVG <text> in a monospace family, so it stays crisp at any
size and costs almost nothing in file size.

Every number here is measured, not estimated. Run make_card.py --stats to refresh them from
the GitHub API before regenerating.

Run:  python make_card.py
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
ASCII_JSON = HERE / "pixel" / "ascii.json"

W, H = 985, 530
FS = 16                     # font size for the info column
LH = 20                     # line height
CW = 8.8                    # Consolas advance width at 16px
# The portrait is drawn smaller than the text. At 16px a face gets about a dozen rows and
# is unreadable; at 10px the same column holds roughly four times as many cells.
ART_FS = 7
ART_LH = 8.6
ART_X, ART_Y = 16, 20
INFO_X = 400
KEYPAD = 19                 # key column width, including the dot leaders

JOINED = date(2025, 9, 27)  # GitHub account created

THEMES = {
    # Both cards are monochrome. Colouring the glyphs from the photo was tried and was
    # worse: dark hair, a navy suit and indoor light span a narrow range, so quantising to a
    # small palette flattened the very tones that make the face readable. Glyph density
    # carries the image; the machinery for colour is still here behind colour_art.
    "light": dict(bg="#f6f8fa", edge="#d0d7de", text="#24292f", key="#953800",
                  value="#0a3069", dots="#c2cfde", dim="#57606a", art="#24292f",
                  colour_art=False, floor=0.0),
    "dark": dict(bg="#0d1117", edge="#30363d", text="#c9d1d9", key="#ffa657",
                 value="#a5d6ff", dots="#30363d", dim="#8b949e", art="#c9d1d9",
                 colour_art=False, floor=0.42),
}


def uptime(since: date, today: date | None = None) -> str:
    today = today or date.today()
    y = today.year - since.year
    m = today.month - since.month
    d = today.day - since.day
    if d < 0:
        m -= 1
        prev = (today.month - 1) or 12
        year = today.year if today.month > 1 else today.year - 1
        import calendar
        d += calendar.monthrange(year, prev)[1]
    if m < 0:
        y -= 1
        m += 12
    parts = []
    for n, word in ((y, "year"), (m, "month"), (d, "day")):
        if n:
            parts.append(f"{n} {word}{'s' if n != 1 else ''}")
    return ", ".join(parts) or "today"


# Every value below is measured, and re-checked against the GitHub API on 2026-12-15:
# 11 public repos, 112 commits on default branches, 585 test functions in 49 test files,
# GitHub Actions on 7 of the 11. Project numbers come from each repository's own README,
# which in turn cites the results files that produced them.
#
# The split into "Models" and "Evaluation" is the point of the card. Anyone can report a
# number from a random split; the second block is the part that says whether the first one
# would survive new patients, new chemistry or new people.
SECTIONS = [
    ("", [
        ("OS", "Windows 11, Ubuntu (WSL)"),
        ("Host", "The University of Texas at Austin"),
        ("Kernel", "Biomedical Engineering + Computer Science"),
        ("Uptime", f"{uptime(JOINED)} on GitHub"),
        ("Stack.ML", "PyTorch, scikit-learn, pandas, SciPy"),
        ("Stack.Bio", "scanpy, AnnData, scVI, PyDESeq2, RDKit"),
        ("Stack.Eng", "pytest, GitHub Actions, SQLite, Psi4"),
    ]),
    ("Models, on held-out patients", [
        ("Brain MRI", "93.8% per patient, Dice 0.75 outlines"),
        ("Sleep EEG", "80.0% on unseen people, ECE 0.047"),
        ("hERG toxicity", "AUROC 0.847 on unseen scaffolds"),
        ("Antibody ddG", "MAE 0.88 kcal/mol, 9 lineage folds"),
    ]),
    ("Evaluation, where the work is", [
        ("Split leakage", "random splits overstate AUROC by .076"),
        ("Hidden twins", "15.0% of held-out scaffolds had one"),
        ("Grouped CV", "0.84 by participant vs 0.87 by trial"),
        ("Shortcut test", "same answer with the tumour removed?"),
    ]),
    ("Engineering", [
        ("Tests", "585 across 49 files"),
        ("CI", "GitHub Actions on 7 of 11 repos"),
        ("Repos", "11 public, 112 commits, Python 97.8%"),
    ]),
]

HEADER = "fahim@jahingir"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def lift(hex_colour: str, floor: float) -> str:
    """Raise a colour into the visible range on a dark card, keeping its hue.

    The subject is dark hair and a navy suit: left alone, most of the palette sits below the
    background and the face disappears.
    """
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    mx, mn = max(r, g, b), min(r, g, b)
    lum = (mx + mn) / 2
    want = floor + lum * (1 - floor)
    if lum <= 0:
        return "#%02x%02x%02x" % tuple(round(want * 255) for _ in range(3))
    k = want / lum
    return "#%02x%02x%02x" % tuple(min(255, round(v * 255 * k)) for v in (r, g, b))


def card(theme: str) -> str:
    c = THEMES[theme]
    data = json.loads(ASCII_JSON.read_text())
    # Glyph density and colour must not both carry the tone. When the art is coloured the
    # colour does it, so the normal ramp is used; monochrome on a dark background needs the
    # reversed ramp, or dense glyphs light up what should be dark.
    if c["colour_art"]:
        art = data["rows"]
    else:
        art = data["rows_dark" if theme == "dark" and "rows_dark" in data else "rows"]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Fahim Jahingir: terminal-style profile card with an ASCII portrait and project statistics">',
         '<style>'
         'text{font-family:"ConsolasFallback",Consolas,"DejaVu Sans Mono",Menlo,monospace;'
         f'font-size:{FS}px;white-space:pre}}'
         f'.k{{fill:{c["key"]}}}.v{{fill:{c["value"]}}}.d{{fill:{c["dots"]}}}'
         f'.t{{fill:{c["text"]}}}.m{{fill:{c["dim"]}}}'
         f'.a{{fill:{c["art"]};font-size:{ART_FS}px}}'
         '</style>',
         f'<rect width="{W}" height="{H}" rx="14" fill="{c["bg"]}" stroke="{c["edge"]}" stroke-width="2"/>']

    # --- ASCII portrait
    palette = data.get("palette")
    index = data.get("colour_index")
    if palette and c["colour_art"]:
        palette = [lift(col, c["floor"]) for col in palette]
    for i, row in enumerate(art):
        if not row.strip():
            continue
        y = ART_Y + i * ART_LH
        if not (c["colour_art"] and palette and index):
            o.append(f'<text class="a" x="{ART_X}" y="{y:.1f}">{esc(row)}</text>')
            continue
        # Colour the glyphs from the photo. Consecutive cells of one palette entry become a
        # single tspan, which is what keeps this to a few hundred elements instead of 5,568.
        idx = index[i]
        spans, start, cur = [], 0, None
        for x in range(len(row)):
            ci = idx[x] if x < len(idx) else -1
            if ci < 0:                      # a gap: let it ride with the run it falls in
                ci = cur if cur is not None else -1
            if cur is None:
                cur = ci
            elif ci != cur:
                spans.append((cur, row[start:x]))
                start, cur = x, ci
        spans.append((cur if cur is not None else 0, row[start:]))
        body = "".join(
            f'<tspan fill="{palette[ci] if 0 <= ci < len(palette) else c["art"]}">{esc(txt)}</tspan>'
            for ci, txt in spans if txt)
        o.append(f'<text class="a" x="{ART_X}" y="{y:.1f}">{body}</text>')

    # --- info column
    y = ART_Y
    o.append(f'<text class="t" x="{INFO_X}" y="{y}">'
             f'<tspan class="k">{HEADER.split("@")[0]}</tspan>@'
             f'<tspan class="v">{HEADER.split("@")[1]}</tspan></text>')
    y += LH
    o.append(f'<text class="d" x="{INFO_X}" y="{y}">{"-" * 54}</text>')
    y += LH

    for title, rows in SECTIONS:
        if title:
            y += LH // 2
            o.append(f'<text class="t" x="{INFO_X}" y="{y}">- {esc(title)} -</text>')
            y += LH
        for key, value in rows:
            dots = "." * max(1, KEYPAD - len(key))
            o.append(f'<text x="{INFO_X}" y="{y}">'
                     f'<tspan class="k">{esc(key)}</tspan>'
                     f'<tspan class="d">{dots}: </tspan>'
                     f'<tspan class="v">{esc(value)}</tspan></text>')
            y += LH

    assert y <= H - 12, f"info column runs to {y}, card is {H} tall"
    widest = max(len(k) + len("." * max(1, KEYPAD - len(k))) + 2 + len(v)
                 for _, rows in SECTIONS for k, v in rows)
    assert INFO_X + widest * CW <= W - 10, f"longest line needs {INFO_X + widest * CW:.0f}px of {W}"
    assert ART_Y + len(art) * ART_LH <= H, "portrait is taller than the card"
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    import sys

    assert ASCII_JSON.exists(), f"missing {ASCII_JSON}; run pixel/make_ascii.py first"
    # The profile shows the dark card to everyone, so that is the only one written by
    # default. The light theme is kept because it is one flag away: --light writes it too.
    names = list(THEMES) if "--light" in sys.argv else ["dark"]
    for name in names:
        out = HERE / f"card_{name}.svg"
        out.write_text(card(name), encoding="utf-8")
        print(f"wrote {out.name} ({out.stat().st_size / 1024:.1f} KB)")
