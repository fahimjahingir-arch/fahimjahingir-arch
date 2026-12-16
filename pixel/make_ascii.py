"""Turn a photo into the ASCII portrait used by the profile card.

Writes ascii.json with, for each cell, a glyph chosen by luminance and an index into a small
colour palette. The card can render it monochrome or in colour.

Two details that matter:

* The crop is face-and-collar. At any sane grid size the face only gets so many rows, and
  including the torso spends them on a suit.
* Dense glyphs read as dark on a light background and as bright on a dark one, so a second
  set of glyphs with the ramp reversed is written for the dark card.

Run:  python pixel/make_ascii.py <photo> [--cols 96] [--rows 58] [--colours 14]
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

HERE = Path(__file__).parent
# Path to the pixel-art library's core/pixel.js, used only for background removal.
# Set PIXEL_LIB to point at your copy; without it that step is skipped and the photo is
# used as it is, which is fine for a plain backdrop.
PIXEL_LIB = os.environ.get("PIXEL_LIB", "")
RAMP = "@%#*+=-:. "          # dark to light


def cut_background(src: Path, dst: Path, tol: int = 72) -> bool:
    """Drop a plain backdrop so the figure reads against empty space."""
    if not PIXEL_LIB:
        print("PIXEL_LIB is not set; using the photo as it is", file=sys.stderr)
        return False
    js = f"""
    const P = require({PIXEL_LIB!r});
    const im = P.load({str(src)!r});
    const cut = P.removeBg(im, {{ tol: {tol}, erode: 2 }});
    const un = (v) => [v & 255, (v>>>8)&255, (v>>>16)&255, (v>>>24)&255];
    for (let i = 0; i < cut.px.length; i++) {{
      const [r, g, b, a] = un(cut.px[i]);
      if (a && g > r + 22 && g > b + 14) cut.px[i] = 0;   // leftover green backdrop
    }}
    P.save(cut, {str(dst)!r});
    """
    try:
        subprocess.run(["node", "-e", js], check=True, capture_output=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"background removal unavailable ({exc}); using the photo as it is", file=sys.stderr)
        return False


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("photo", type=Path)
    ap.add_argument("--cols", type=int, default=96)
    ap.add_argument("--rows", type=int, default=58)
    ap.add_argument("--colours", type=int, default=14)
    ap.add_argument("--box", type=float, nargs=4, default=[0.315, 0.075, 0.685, 0.45],
                    metavar=("L", "T", "R", "B"))
    a = ap.parse_args()

    im = Image.open(a.photo).convert("RGB")
    w, h = im.size
    box = (int(w * a.box[0]), int(h * a.box[1]), int(w * a.box[2]), int(h * a.box[3]))
    crop_path = HERE / "ascii_src.png"
    im.crop(box).save(crop_path)

    cut_path = HERE / "ascii_cut.png"
    used = cut_background(crop_path, cut_path)
    img = Image.open(cut_path if used else crop_path).convert("RGBA")

    # Sharpen at full size first. Downsampling to a character grid averages small features
    # away, and the eyes, the glasses frame and the jawline are exactly what carry a face.
    sharp = img.filter(ImageFilter.UnsharpMask(radius=3, percent=140, threshold=2))
    small = sharp.resize((a.cols, a.rows), Image.LANCZOS)
    rgb = small.convert("RGB")
    # lift saturation a little: skin and navy both go flat once reduced to a few colours
    rgb = ImageEnhance.Color(rgb).enhance(1.35)
    gray = ImageOps.autocontrast(rgb.convert("L"), cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.25)

    # a small palette keeps the SVG small, because runs of one colour become one <tspan>
    quant = rgb.quantize(colors=a.colours, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
    pal = quant.getpalette()[: a.colours * 3]
    palette = ["#%02x%02x%02x" % tuple(pal[i * 3:i * 3 + 3]) for i in range(a.colours)]

    # Background removal leaves a few specks floating beside the figure. Keep only the
    # largest connected island of ink so the portrait sits alone.
    solid = [[small.getpixel((x, y))[3] >= 110 for x in range(a.cols)] for y in range(a.rows)]
    seen = [[False] * a.cols for _ in range(a.rows)]
    best: list[tuple[int, int]] = []
    for sy in range(a.rows):
        for sx in range(a.cols):
            if not solid[sy][sx] or seen[sy][sx]:
                continue
            stack, blob = [(sx, sy)], []
            seen[sy][sx] = True
            while stack:
                x, y = stack.pop()
                blob.append((x, y))
                for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if 0 <= nx < a.cols and 0 <= ny < a.rows and solid[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if len(blob) > len(best):
                best = blob
    keep = set(best)
    dropped = sum(r.count(True) for r in solid) - len(keep)
    print(f"dropped {dropped} stray cells outside the main figure")

    rows, rows_dark, idx_rows = [], [], []
    for y in range(a.rows):
        line, dline, irow = [], [], []
        for x in range(a.cols):
            if (x, y) not in keep:
                line.append(" ")
                dline.append(" ")
                irow.append(-1)
                continue
            v = gray.getpixel((x, y))
            i = min(len(RAMP) - 1, v * len(RAMP) // 256)
            line.append(RAMP[i])
            dline.append(RAMP[len(RAMP) - 1 - i])
            irow.append(quant.getpixel((x, y)))
        rows.append("".join(line))
        rows_dark.append("".join(dline))
        idx_rows.append(irow)

    (HERE / "ascii.json").write_text(json.dumps({
        "cols": a.cols, "rows_n": a.rows, "palette": palette,
        "rows": [r.rstrip() for r in rows],
        "rows_dark": [r.rstrip() for r in rows_dark],
        "colour_index": idx_rows,
    }))
    ink = sum(1 for r in rows for ch in r if ch != " ")
    runs = sum(1 for row in idx_rows for i in range(len(row)) if i == 0 or row[i] != row[i - 1])
    print(f"wrote ascii.json: {a.cols}x{a.rows}, {ink} glyphs, {len(palette)} colours, {runs} colour runs")


if __name__ == "__main__":
    main()
