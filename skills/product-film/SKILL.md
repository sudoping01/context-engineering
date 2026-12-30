---
name: product-film
description: Make a short cinematic 3D film of a physical product (robot, device, vehicle, furniture) with Blender as a Python module, a warm animated style, music on a beat grid, cuts exactly on the beats and an end card. Use when asked for a promo video, advert, brand film, teaser, launch or event film, a new scene, or product shots of something that can be modelled in 3D. For a tutorial that films the real screens of a software product, use product-tutorial-video.
---

# Product film

One product, one small story, 14 to 22 shots of 2 to 5 seconds, no voice, almost no text.
Everything is code, so any shot can be changed and rendered again. Quality comes from two
habits: decide the story before rendering, and look at the pictures instead of trusting
that they are fine.

## Steps

1. **Look at every input**: drawings, photos, data sheets, a reference video. Check the file
   dates and find out which design is the newest. List the folder again before each new film.
2. **Study the reference**: contact sheet, cut times, story, music. Borrow the feeling, not
   the content.
3. **Write the story as a shot list** and agree on it with the user. A small day in the life
   works: wake up, work, meet somebody, go home. The product may only do what the real one
   can do. Check the data sheet, and ask when unsure.
4. **Copy `scripts/`** to a working folder. Run everything from there.
5. **Model first** (`hero.py`). Compare it with the drawings from every side before anything
   moves. Drawings in a vector PDF can be read as outlines: `pdftocairo -svg`.
6. **Show the user full-size stills** of the places and the product. A style they do not like
   costs minutes now and hours after the final render.
7. **Small preview of all shots**, look at the sheet, fix. Then stills at full size.
8. **Final render**, music, edit.
9. **Every check below**, then deliver, and say what a person must still check.

## Scripts

`bpy` 4.x renders (`pip install bpy`, tested with Python 3.11 and EEVEE). The rest needs
numpy, Pillow and ffmpeg. Ask before downloading anything.

| File | What it does |
|---|---|
| `timeline.py` | order of the shots in beats, tempo, title, logo. Music and cuts both read it |
| `hero.py` | the product. A sample rover: replace it, keep what `build()` returns |
| `places.py` | materials, light, walls with arches, plants, lamps, one sample hall, obstacles |
| `mesh.py` | small modelling helpers: box, lathe, cylinder, extruded outline, tube |
| `shots.py` | path, camera, lens and focus of each shot. Three samples |
| `engine.py` | `preview N`, `still SHOT@SECOND`, `final`. Finished pictures are kept, so a stopped render continues |
| `music.py` | a small original piece on the beat grid, made with numpy only |
| `edit.py` | grade, end card, sound level, and three files: master, normal, light |
| `check.py` | `frames`, `film`, `paths` |

```bash
python engine.py still wake@2.8      # look
python check.py paths                # does it drive through the furniture?
python engine.py final && python check.py frames
python music.py && python edit.py && python check.py film   # then look at sheet.jpg
```

The sample is a complete film of 12 seconds. Run it once to see that the computer is ready.

## Look

- Long lens for close-ups, 24 to 32 mm for places, shallow focus, slow camera, one idea per
  shot. Low sun, warm walls, plants, a few strong colours.
- If the product has a face: look before turning, blink every 2 to 4 seconds, react when
  something happens. Small and simple reads better than realistic.
- When the product leads or carries something somewhere, the way must feel long enough. Hide
  the destination at the start and go through several different places.
- Texts inside the picture must be readable at the size of a phone.

## People

Rigged 3D people look like game characters, and generated video looks generated. Both can
make a whole film feel cheap. What works: make the camera the guest, and show others only as
dark shapes against a bright background, strong blur, or a shadow whose owner is outside the
picture. Never present animation as a recording of a real customer or event.

## Render safely

- Measure one full-size picture before promising a time.
- Use the strong graphics card. On a Linux laptop with two, EEVEE takes the weak one unless
  told otherwise:
  `__EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia python engine.py final`
  Do not mix two cards inside one shot.
- One render at a time. Two at once on one card are mostly hotter, not faster. `engine.py`
  pauses above 90 °C. A laptop that sleeps when its lid closes stops the render.
- Many lamps fill the shadow memory at full size: shadows vanish and the picture looks washed
  out, although the small preview was fine. Let only the sun and a few lights cast shadows.
- A hot graphics chip can damage pictures. The same picture rendered twice on the same card
  should be identical: that tells damage from fast motion.
- An angle that jumps by a full turn between two pictures smears everything through the motion
  blur. `engine.py` keeps angles continuous. Keep it that way.

## Checks before saying it is done

- `check.py frames`: look at every picture it names. Blinks, fast turns, and the first and last
  picture of a moving shot are reported too, without being damaged.
- `check.py film`: length, every cut on its beat, loudness near -15 LUFS, peak under -1 dB.
- `check.py paths`, and look: nothing passes through walls or furniture.
- The whole contact sheet: no black or pink areas (a missing picture), logo and texts right.
- The product matches the newest drawings.
- Say plainly that you cannot hear the music. A person must listen to it, confirm what the
  product is shown doing, and confirm the rights of every photo, logo and piece of music.

## Deliver

Send the light file, keep the master, and save the scripts next to the film. Never overwrite a
version the user approved. Rendered pictures and films do not belong in git.
