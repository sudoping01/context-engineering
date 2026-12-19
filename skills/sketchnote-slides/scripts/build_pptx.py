"""Build a PowerPoint deck from the slide images, with page numbers and embedded videos.

    python build_pptx.py DECK_DIR [--out deck.pptx] [--no-numbers]
    python build_pptx.py DECK_DIR --screens 12          # print the empty video screens found on slide 12

Each DECK_DIR/slides/NN.png becomes one full-bleed slide; the slide size follows the images' shape.
Page numbers go on every slide except the first and the last (--no-numbers to skip them).

Videos: DECK_DIR/videos.json, a list of
    {"slide": 12, "video": "videos/run.mp4", "poster": "videos/run.png", "box": [x, y, w, h]}
`box` is the screen in the slide image's pixels. Leave it out to use the empty screens found on that
slide, left to right (one entry per screen, in that order). `poster` is optional (the first frame shown
before playing). The video is fitted inside the screen, keeping its shape (needs ffprobe or
imageio-ffmpeg to read the size; otherwise it fills the screen).

Needs: python-pptx, Pillow, numpy.
"""
import argparse, json, shutil, subprocess
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Emu, Pt

SLIDE_W_IN = 13.333            # standard 16:9 width
INK = RGBColor(0x1C, 0x23, 0x4A)  # the style's dark navy


def find_screens(png, min_frac=0.04):
    """Large flat light-grey rectangles (the empty screens asked for in the prompt), left to right."""
    im = Image.open(png).convert("RGB")
    W, H = im.size
    k = 8
    small = np.asarray(im.resize((W // k, H // k), Image.BOX)).astype(int)
    grey = (np.abs(small - small.mean(axis=2, keepdims=True)).max(axis=2) < 8) & (small.min(axis=2) > 180) \
        & (small.max(axis=2) < 240)
    h, w = grey.shape
    seen = np.zeros_like(grey)
    boxes = []
    for y0 in range(h):
        for x0 in range(w):
            if not grey[y0, x0] or seen[y0, x0]:
                continue
            q, pts = deque([(y0, x0)]), []
            seen[y0, x0] = True
            while q:
                y, x = q.popleft()
                pts.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and grey[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            if len(pts) < min_frac * h * w:
                continue
            ys, xs = zip(*pts)
            bx, by, bw, bh = min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
            if len(pts) > 0.85 * bw * bh:              # filled rectangle, not a scattered region
                boxes.append([(bx + 1) * k, (by + 1) * k, (bw - 2) * k, (bh - 2) * k])
    return sorted(boxes)


def video_size(path):
    exe = shutil.which("ffprobe")
    if exe:
        out = subprocess.run([exe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                              "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
        if out:
            return tuple(int(v) for v in out.split(",")[:2])
    try:
        import imageio_ffmpeg
        meta = imageio_ffmpeg.read_frames(str(path))
        info = next(meta)
        meta.close()
        return tuple(info["size"])
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--out")
    ap.add_argument("--no-numbers", action="store_true")
    ap.add_argument("--screens", type=int, metavar="N", help="only print the screens found on slide N")
    a = ap.parse_args()
    deck = Path(a.deck).resolve()
    slides = sorted((deck / "slides").glob("[0-9][0-9].png"))
    if not slides:
        raise SystemExit(f"no slides/NN.png in {deck}")
    if a.screens:
        print(find_screens(deck / "slides" / f"{a.screens:02d}.png"))
        return

    iw, ih = Image.open(slides[0]).size
    W, H = Emu(int(SLIDE_W_IN * 914400)), Emu(int(SLIDE_W_IN * ih / iw * 914400))
    vfile = deck / "videos.json"
    videos = json.loads(vfile.read_text()) if vfile.exists() else []

    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    for i, img in enumerate(slides, 1):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(str(img), 0, 0, W, H)
        here = [v for v in videos if v["slide"] == i]
        found = find_screens(img) if any("box" not in v for v in here) else []
        for j, v in enumerate(here):
            box = v.get("box") or (found[j] if j < len(found) else None)
            if box is None:
                raise SystemExit(f"slide {i}: no empty screen found for {v['video']}; give its box")
            sx, sy = W / iw, H / ih
            x, y, w, h = box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy
            size = video_size(deck / v["video"])
            if size:
                f = min(w / size[0], h / size[1])
                x, y, w, h = x + (w - size[0] * f) / 2, y + (h - size[1] * f) / 2, size[0] * f, size[1] * f
            kw = {"poster_frame_image": str(deck / v["poster"])} if v.get("poster") else {}
            s.shapes.add_movie(str(deck / v["video"]), Emu(int(x)), Emu(int(y)), Emu(int(w)), Emu(int(h)),
                               mime_type="video/mp4", **kw)
        if not a.no_numbers and 1 < i < len(slides):
            tb = s.shapes.add_textbox(Emu(int(W * 0.945)), Emu(int(H * 0.935)), Emu(int(W * 0.045)), Emu(int(H * 0.05)))
            r = tb.text_frame.paragraphs[0].add_run()
            r.text, r.font.size, r.font.color.rgb = str(i), Pt(14), INK
    out = Path(a.out) if a.out else deck / "presentation.pptx"
    prs.save(out)
    print(f"{len(slides)} slides -> {out}")


if __name__ == "__main__":
    main()
