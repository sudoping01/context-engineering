---
name: sketchnote-slides
description: Make presentation slides in a hand-drawn sketchnote style (warm paper, navy ink, handwriting, pastel watercolor cards, cute doodles), each slide generated as one image by Gemini's image model, checked one by one, then assembled into a PowerPoint deck with page numbers and playable videos. Use this whenever the user asks for slides, a deck, a presentation, a talk, a pitch or a project defense and wants it to look illustrated, hand-drawn, sketchnote, pastel or "in my style", or when they point to slides made this way before, even if they don't name the style.
---

# Sketchnote slides

Every slide is one finished image, drawn by an image model to look like a hand-made sketchnote. That gives
decks that look illustrated and consistent without any design work, but the model can misspell, repeat
words or invent numbers. So the work is: plan well, write precise prompts, **look at every slide**, fix,
then build the deck.

Two style references live in `assets/style/`. To match a different look, put your own reference slides
in `DECK_DIR/style/` and the script uses those instead.

## What you need

- `GEMINI_API_KEY` in the environment or in a `.env` file (never print it, never commit it).
- Python with `python-pptx`, `Pillow`, `numpy`. LibreOffice (`soffice`) to check the final deck.
- `ffprobe` or `imageio-ffmpeg` if the deck has videos.

## The deck folder

```
DECK_DIR/
├── slides.json        # one entry per slide: n, title, prompt, optional inputs
├── figures/           # real charts, photos, screenshots to show unchanged (optional)
├── videos/            # MP4 clips and their poster frames (optional)
├── videos.json        # which video goes on which slide (optional)
├── style/             # your own reference slides (optional)
└── slides/            # generated: NN.png, and every attempt as NN_vK.png
```

## Workflow

### 1. Plan the story first

Before any prompt, write the deck as a list of one-line slide ideas and agree on it with the user. A
talk that works usually goes: title → hook → background → the question → method → results (one result
per slide) → takeaways → next steps → thanks. One idea per slide: the images can't scroll, and a crowded
slide is where the model starts dropping words.

Gather the real material now: numbers, charts, photos, video clips. Results must come from the user's
data, never from the model's imagination.

### 2. Write `slides.json`

```json
[
  {"n": 1, "title": "Title", "prompt": "Title slide. Big hand-lettered title ..."},
  {"n": 8, "title": "Results", "inputs": ["figures/success_by_task.png"],
   "prompt": "Slide titled \"Results 1: ...\". In the middle, show the provided chart exactly as it is ..."}
]
```

Read `references/prompting.md` before writing the prompts. It has the patterns for each slide type
(title, pipeline, comparison, results table, video slide, takeaways...) and the fixes for what goes
wrong. The short version: put the title and every piece of text in quotes, name the layout, give each
card a pastel colour, describe icons as objects, end with a one-line takeaway bar, and keep text short.

### 3. Generate

```bash
python scripts/make_slides.py DECK_DIR          # all slides, about 20-30 s each
python scripts/make_slides.py DECK_DIR 4 9      # only some
```

### 4. Look at every slide

Open each `slides/NN.png` and read it as the audience will. Check:
- every word is spelled as in the prompt, and no sentence is repeated;
- every number matches the source data;
- nothing is claimed that isn't true (an old result, a step that no longer happens);
- input figures and photos were kept as they are;
- no page number, watermark or stray text.

Fix the prompt in `slides.json` if the problem came from it, then regenerate that slide. If the model
keeps redrawing a real figure wrongly, paste the original over it:

```bash
python scripts/paste_image.py DECK_DIR/slides/10.png DECK_DIR/figures/frame.png 235 360 2284
```

Don't move on with a slide that has an error you noticed: the deck goes in front of an audience.

### 5. Videos (optional)

Ask for empty flat grey screens in the slide prompt (pattern in `references/prompting.md`), trim and
compress the clips to H.264 MP4 (under a minute, a few MB each), extract a poster frame, then list them:

```json
[{"slide": 12, "video": "videos/sim.mp4", "poster": "videos/sim.png"},
 {"slide": 12, "video": "videos/real.mp4", "poster": "videos/real.png"}]
```

Without a `box`, the builder uses the empty screens it finds on that slide, left to right.
`python scripts/build_pptx.py DECK_DIR --screens 12` shows what it found.

### 6. Build and check the deck

```bash
python scripts/build_pptx.py DECK_DIR           # -> DECK_DIR/presentation.pptx
soffice --headless --convert-to pdf DECK_DIR/presentation.pptx --outdir /tmp/check
```

Look at the PDF pages: every slide is there, in order, page numbers sit in the corner without covering
anything, and the videos sit inside their screens.

Tell the user: embedded videos play in PowerPoint and Keynote; Google Slides doesn't play them, so there
the clips must be uploaded and inserted by hand. Also say which slides were regenerated or patched, and
that the deck should be reviewed before it's presented.

## Text on slides

Slides are images, so their text can't be edited afterwards; changing a word means regenerating the
slide. Keep the prompts in `slides.json` as the source of truth, and keep them in sync with every fix.
