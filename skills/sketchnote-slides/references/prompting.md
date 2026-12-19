# Writing slide prompts

The model sees the style references, any input images, the fixed style paragraph from
`make_slides.py`, then your prompt. Your prompt only has to say **what is on the slide and where**.
Everything about the look (paper, ink, pastel, handwriting) is already handled.

## Contents

1. What a good prompt looks like
2. Patterns by slide type
3. Mistakes the model makes, and the fix for each

---

## 1. What a good prompt looks like

- **Start with the title, in quotes.** `Slide titled "Results 1: simulation, Gemini writes the program".`
- **Quote every piece of text exactly.** The model copies quoted text. Unquoted text gets paraphrased.
- **Name the layout.** "Two big rounded panels side by side", "four pastel cards in a 2x2 grid",
  "left two thirds: a table; right third: two note cards stacked".
- **Give each card a colour** from the palette: butter yellow, sky blue, mint green, lilac, peach.
  Use the same colour for the same idea on every slide (for example, method A always sky blue,
  method B always mint green).
- **Describe icons as objects**, never as text: "a brain icon", "a soup can with a question mark",
  "a toolbox". Add "Icons must contain no text or letters." when a slide has several icons.
- **End with a bottom bar** carrying the slide's one-line takeaway, with a small icon
  (lightbulb, shield, target): `Bottom bar with a lightbulb: "..."`.
- **Keep text short.** About 40 words per slide is comfortable; past 70 the model starts dropping or
  repeating words. Move detail to the speaker's notes.

Example (a real prompt from a deck in this style):

```
Slide titled "Two complementary testbeds" with subtitle "Same question, two worlds". Two big rounded
panels side by side, number badges 1 and 2 in yellow circles.
Panel 1 (lilac) title "Simulation": drawing of a white robot arm in a simple 3D kitchen with a basket,
cans, a drawer and a wine bottle. Bullet lines: "LIBERO-Pro scenes, run through NVIDIA's ASPIRE" /
"Brain: Gemini writes the program" / "6 tasks x 3 seeds x 2 perception modes" / "Judge: the
simulator's goal check".
Panel 2 (peach) title "Real robot": drawing of a bimanual robot seen from a torso camera above a
wooden table, an orange capsule and a square of masking tape. Bullet lines: "OpenArm, torso depth
camera (ZED)" / "Brain: Claude writes the program" / "Every move is planned and collision-checked" /
"Judge: is the object inside the square?".
Bottom bar with a lightbulb: "Every episode is recorded: video, what perception saw, program, log."
```

---

## 2. Patterns by slide type

**Title.** Big hand-lettered title, one or two words highlighted with yellow marker; subtitle in
handwriting; a small line at the bottom left with author · course or event · date; one illustration on
the right that sums up the talk. If the illustration holds code, give the exact lines and say "in a
monospace hand font and nothing else".

**Hook / motivation.** One big question in a cloud or bubble in the middle, surrounded by small scenes
(robots, people, machines). Little text.

**Timeline or evolution.** Numbered cards left to right joined by arrows, each with a title, a doodle
and one short caption; highlight the last card (yours) with a star.

**How it works (pipeline).** Boxes left to right with arrows: input → brain → program → output. Put the
part your work changes in a circled or highlighted region with a handwritten note "our project lives
here".

**The question.** One big highlighted card with the question; two side-by-side cards below for the
two things being compared; bottom bar saying what is measured.

**Method / two setups.** Two panels side by side, each with a drawing and 4 bullet lines.

**Results: chart.** Do not ask the model to invent a chart. Make the chart yourself (matplotlib, etc.),
pass it in `inputs`, and say: "In the middle, show the provided chart exactly as it is: do not redraw,
restyle or relabel it." Then add note cards beside it with the two or three numbers that matter.

**Results: table.** Write the table row by row in the prompt (`"Task" | "Method A" | "Method B"`), say
which cells to tint green or lilac, and keep it to about eight rows. Check every number afterwards.

**Results: real photos or screenshots.** Pass them in `inputs` with "keep the photo exactly as it is";
if the model still redraws them, paste the original over them with `paste_image.py`.

**Video slide.** Ask for empty screens and fill them in the deck: "Two large empty video screens side by
side, each about 44% of the slide width and 16:10 in shape, drawn as simple hand-drawn monitor frames.
The inside of each screen must be completely empty, one flat uniform light grey colour (#E6E6E6), with
no drawing, no text, no play button and no texture inside." Put a small tag above each screen and a
caption under it. `build_pptx.py` finds the grey screens and places the videos.

**Takeaways.** Four cards in a 2x2 grid, numbered yellow badges, an icon each, a bold first sentence
then one line of explanation. Bottom bar with the single most important point.

**Next steps / research questions.** A vertical list of pill-shaped rows, each with a big coloured
label (RQ1, RQ2...) and one question.

**Thanks.** "Thank you" big in the middle, "Questions & open discussion" below, a link at the bottom,
doodles in the corners.

---

## 3. Mistakes the model makes, and the fix for each

| What goes wrong | Fix |
|-----------------|-----|
| A word or sentence is repeated ("clutter. clutter.", "Query Query") | Regenerate that slide; shorten the card's text if it happens twice |
| A word is misspelled or paraphrased | Make sure it was quoted; regenerate |
| Numbers in a table or chart differ from your data | Check every number against the source; regenerate, or paste the real chart |
| A photo or figure is redrawn, with wrong labels | `paste_image.py` the original over it |
| Icons contain letters or fake words | Add "Icons must contain no text or letters." |
| A vague drawing instruction gives a confusing picture ("colored mask blobs") | Describe what the viewer should recognise ("colored segmentation outlines drawn around small objects") |
| A page number appears in the image | The style paragraph forbids it; regenerate. Numbers are added by `build_pptx.py` |
| The video screen is not empty (play button, texture) | Repeat the "completely empty, one flat uniform light grey" sentence; regenerate |
| A slide says something no longer true (an old claim, an old number) | Fix the prompt in `slides.json` first, then regenerate, so the next rebuild doesn't bring it back |

Regenerating is cheap (about 20-30 s a slide) and every attempt is kept as `NN_vK.png`, so you can go
back to an earlier one by copying it over `NN.png`.
