---
name: product-tutorial-video
description: Make a narrated tutorial video that shows how to use a software product by filming its real screens (web app and terminal), with a clear AI voice, captions, chapters, a visible cursor, and private data hidden before it is drawn. Use when asked for a tutorial, how-to video, walkthrough, product demo or screen recording with voice, or to redo or update one. For a cinematic advert of a physical product, use product-film.
---

# Product tutorial video

Film the real product, step by step, with an invented demo account. The risk is not the
editing. It is a secret visible for one frame, and a video that teaches a step that does
not work. Most of the rules below exist for those two.

## Rules

- **Film the released product**, the one viewers will use. Do not show or mention internal
  environments.
- **Hide** prices, revenue, staff, customers, admin menus, emails, IP addresses, keys and
  tokens. Hide them before the page is drawn, not afterwards in the edit.
- **A person types passwords and pastes keys.** The agent never types, prints or stores
  them. It checks only whether a field is filled, never its value.
- **Production is real.** Create only what the user approved, with demo names. Anything
  that costs money, deletes, revokes or cannot be undone needs a clear yes each time.
- **Do not touch the user's own installation.** Use a container as the demo machine
  (`scripts/box/`).
- When the product does something wrong, do not hide it with editing. Tell the user, and do
  not publish a video that teaches a broken step.
- A video is a draft until a person has watched it and listened to it.

## Steps

1. **Do the whole task once without filming**, following the public documentation. Note
   every click, wait and surprise.
2. **Write `script.py`** (copy `script_example.py`). Scenes of 1 to 4 short sentences. The
   intro says what you will have at the end. Then what is needed, numbered chapters, and a
   short outro with the address of the documentation. About 2.5 words per second.
3. **Prepare the demo**: container, neutral names, invented data.
4. **Film** in short takes, one per part of the task.
5. **Check for leaks**, before editing.
6. **Voice**, then listen by transcription.
7. **Edit, look, join, check.**

## Scripts

Copy `scripts/` to a private working folder outside git. Needs Python with `playwright`,
`Pillow` and `pyte`, Google Chrome, ffmpeg and the Inter font. Put your logo there as
`logo.png` (transparent background), or leave it out.

- `mask.js`: edit `CFG` first. It hides private things and shows a large cursor. The rows
  and menus are hidden only on the hosts you list.
- `python drv.py &` opens the filming window with its own browser profile. Then send steps,
  `./step < helpers.py` once, and for example:

  ```bash
  ./step <<'S'
  rec.start("p1"); mk("start"); ck(g.get_by_role("button",name="New project")); typ("demo-shop"); mk("typed"); g.wait_for_timeout(1200); end("p1")
  S
  ```

  `rec` films, `mk` marks a moment, `ck` scrolls and clicks with a smooth cursor, `typ`
  types like a person, `shot` takes one picture to look at, `wait_paste(id)` waits until a
  person has pasted. `step` runs any code it receives in the filming window: the socket is
  private to your user, keep it that way.
- Terminal: record `takes/NAME.json` as `[[seconds, text], ...]`. `termframes.py` draws it
  again and replaces secrets with dots. Extend `MASK` for the formats of your product.
- `leakcheck.py TAKE FROM TO X0 Y0 X1 Y1`: every distinct picture of one area. Look at the
  result yourself. If something shows, add the area to `BLUR` in `script.py`, or film again.
- `tts.py ENV_FILE`: one voice file per scene with Gemini. The key `GEMINI_API_KEY` stays in
  the env file. Paid service: ask first.
- `hear.py ENV_FILE`: writes down what the voice really says and shows the differences. Fix
  mispronounced words in the script ("example dot com") and make only that scene again.
  `CAPTIONS` turns them back for the captions.
- `edit.py sheet s.png`, then `edit.py scene ID...` (two or three at once), then
  `edit.py join`. Result: video, captions (`.srt`) and chapters in `out/`.

## What makes it feel good

- Voice and picture say the same thing at the same moment. If a take is much longer than its
  sentence, cut it instead of speeding it up a lot. Waiting gets a "Sped up" badge.
- The page fills the frame and its text is readable on a phone.
- Every take ends on a still, finished screen for a second.
- Show the result, not only the settings: data arriving, a light turning on.

## Checks before saying it is done

- Look at a sheet of every scene, at every area where a secret, email or address could be.
- The transcription matches the script. Loudness is about -16 LUFS. Sound and picture have
  the same length.
- Captions, chapters and the names on screen match the voice.
- Say what was not checked, and that a person must listen to the voice. A language you did
  not have reviewed by a native speaker is unreviewed: say so.
