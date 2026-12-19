"""Build a PowerPoint deck from the slide images, with page numbers.

    python build_pptx.py DECK_DIR [--out deck.pptx] [--no-numbers]

Each DECK_DIR/slides/NN.png becomes one full-bleed slide; the slide size follows the images' shape.
Page numbers go on every slide except the first and the last (--no-numbers to skip them).

Needs: python-pptx, Pillow.
"""
import argparse
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

SLIDE_W_IN = 13.333               # standard 16:9 width
INK = RGBColor(0x1C, 0x23, 0x4A)  # the style's dark navy


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--out")
    ap.add_argument("--no-numbers", action="store_true")
    a = ap.parse_args()
    deck = Path(a.deck).resolve()
    slides = sorted((deck / "slides").glob("[0-9][0-9].png"))
    if not slides:
        raise SystemExit(f"no slides/NN.png in {deck}")

    iw, ih = Image.open(slides[0]).size
    W, H = Emu(int(SLIDE_W_IN * 914400)), Emu(int(SLIDE_W_IN * ih / iw * 914400))
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    for i, img in enumerate(slides, 1):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(str(img), 0, 0, W, H)
        if not a.no_numbers and 1 < i < len(slides):
            tb = s.shapes.add_textbox(Emu(int(W * 0.945)), Emu(int(H * 0.935)), Emu(int(W * 0.045)), Emu(int(H * 0.05)))
            r = tb.text_frame.paragraphs[0].add_run()
            r.text, r.font.size, r.font.color.rgb = str(i), Pt(14), INK
    out = Path(a.out) if a.out else deck / "presentation.pptx"
    prs.save(out)
    print(f"{len(slides)} slides -> {out}")


if __name__ == "__main__":
    main()
