"""Generate slide images with Gemini's image model, in the hand-drawn sketchnote style.

    python make_slides.py DECK_DIR                 # every slide in DECK_DIR/slides.json
    python make_slides.py DECK_DIR 3 7             # only slides 3 and 7 (regenerate after a fix)

DECK_DIR/slides.json is a list of slides:
    [{"n": 1, "title": "Title", "prompt": "Slide titled ...", "inputs": ["figures/chart.png"]}, ...]
or an object {"style_extra": "...", "slides": [...]} to add a deck-wide style note.
`inputs` are images the model must place as they are (paths relative to DECK_DIR).

Style references: DECK_DIR/style/*.png|jpg if that folder exists, else the skill's assets/style/.
Output: DECK_DIR/slides/NN.png, the latest attempt; every attempt is also kept as NN_vK.png.

API key: GEMINI_API_KEY from the environment, or from a .env file in DECK_DIR or the current folder.
The key is sent only to Google's API and never printed.
Model: SLIDE_MODEL (default gemini-3-pro-image).
"""
import base64, json, os, sys, time, urllib.request
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("SLIDE_MODEL", "gemini-3-pro-image")

STYLE = ("Make ONE presentation slide, 16:9, as a single finished image. Style: exactly like the reference slides: "
         "hand-drawn sketchnote on a warm off-white paper background, thin dark-navy ink outlines, a casual "
         "handwritten-style font, soft pastel watercolor highlights (butter yellow, sky blue, mint green, lilac, "
         "peach), rounded pastel boxes, small cute doodle icons, little ink tick marks around titles, "
         "clean generous layout, everything legible. Spell every word exactly as given, write each sentence "
         "once, no extra text, no watermark, no page number. Do not copy the reference slides' content, "
         "only their style.\n\n")


def api_key(deck):
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    for env in (deck / ".env", Path.cwd() / ".env"):
        if env.exists():
            for line in env.read_text().splitlines():
                if line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY not set (environment or .env)")


def image_part(path):
    path = Path(path)
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return {"inline_data": {"mime_type": mime, "data": base64.b64encode(path.read_bytes()).decode()}}


def style_refs(deck):
    folder = deck / "style" if (deck / "style").is_dir() else SKILL / "assets" / "style"
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))


def generate(deck, slide, style_extra, key):
    parts = [image_part(p) for p in style_refs(deck)]
    parts += [image_part(deck / p) for p in slide.get("inputs", [])]
    parts.append({"text": STYLE + (style_extra + "\n\n" if style_extra else "") + slide["prompt"]})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "16:9", "imageSize": "2K"}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
    out = json.loads(urllib.request.urlopen(req, timeout=300).read())
    for cand in out.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "inlineData" in part:
                return base64.b64decode(part["inlineData"]["data"])
    raise RuntimeError(json.dumps(out)[:500])


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    deck = Path(sys.argv[1]).resolve()
    spec = json.loads((deck / "slides.json").read_text())
    slides, style_extra = (spec, "") if isinstance(spec, list) else (spec["slides"], spec.get("style_extra", ""))
    want = {int(x) for x in sys.argv[2:]}
    key = api_key(deck)
    out = deck / "slides"
    out.mkdir(exist_ok=True)
    for slide in slides:
        if want and slide["n"] not in want:
            continue
        for attempt in range(3):
            try:
                t = time.time()
                img = generate(deck, slide, style_extra, key)
                break
            except Exception as e:
                print(f"slide {slide['n']}: {type(e).__name__}: {str(e)[:200]}", flush=True)
                time.sleep(5)
        else:
            continue
        n = slide["n"]
        v = len(list(out.glob(f"{n:02d}_v*.png"))) + 1
        (out / f"{n:02d}_v{v}.png").write_bytes(img)
        (out / f"{n:02d}.png").write_bytes(img)
        print(f"slide {n} v{v}: {time.time() - t:.0f} s -> {out / f'{n:02d}.png'}", flush=True)


if __name__ == "__main__":
    main()
