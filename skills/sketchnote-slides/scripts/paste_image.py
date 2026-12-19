"""Paste a real image (a chart, a screenshot, a camera frame) onto a generated slide, unchanged.

    python paste_image.py SLIDE.png FIGURE.png X Y W [H] [--out OUT.png]

The figure is scaled to fit the box (X, Y, W, H in the slide's pixels; H defaults to keeping the
figure's shape at width W) and centred in it on a white mat, so the model's redrawn copy underneath
is hidden. Use it when a generated slide got numbers, labels or a photo wrong: the data stays exact.
Without --out, SLIDE.png is overwritten (its previous version is kept as SLIDE.before-paste.png).
"""
import argparse
from pathlib import Path

from PIL import Image


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slide")
    ap.add_argument("figure")
    ap.add_argument("box", type=int, nargs="+", help="X Y W [H]")
    ap.add_argument("--out")
    ap.add_argument("--pad", type=int, default=8, help="white border around the figure, in pixels")
    a = ap.parse_args()
    slide, fig = Image.open(a.slide).convert("RGB"), Image.open(a.figure).convert("RGB")
    x, y, w = a.box[:3]
    h = a.box[3] if len(a.box) > 3 else round(w * fig.height / fig.width) + 2 * a.pad
    f = min((w - 2 * a.pad) / fig.width, (h - 2 * a.pad) / fig.height)
    fig = fig.resize((round(fig.width * f), round(fig.height * f)), Image.LANCZOS)
    slide.paste((255, 255, 255), (x, y, x + w, y + h))
    slide.paste(fig, (x + (w - fig.width) // 2, y + (h - fig.height) // 2))
    out = Path(a.out or a.slide)
    if not a.out:
        Image.open(a.slide).save(Path(a.slide).with_suffix(".before-paste.png"))
    slide.save(out)
    print(f"pasted {a.figure} at {x},{y} {w}x{h} -> {out}")


if __name__ == "__main__":
    main()
