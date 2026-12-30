"""python check.py frames    damaged pictures: every picture is compared with its neighbours, block by block
python check.py film      length, cuts on the beat, loudness, and sheet.jpg to look at
python check.py paths     the product too close to an obstacle (needs bpy, reads OBSTACLES in places.py)"""

import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

from timeline import FPS, SHOTS, frame_count, frames, table

SAFE = 0.40  # metres between the middle of the product and the edge of an obstacle


def small(path):
    return np.asarray(Image.open(path).convert("RGB").resize((640, 360), Image.BOX)).astype(np.float32)


def check_frames():
    for name, _ in SHOTS:
        have = [f"frames/{name}/{f:04d}.jpg" for f in range(1, frame_count(name) + 1)]
        missing = [p for p in have if not os.path.exists(p)]
        if missing:
            print(name, "MISSING", len(missing), missing[:5])
            continue
        pictures = [small(p) for p in have]
        n, change = len(pictures), []
        for i, p in enumerate(pictures):
            before, after = pictures[i - 1 if i else 2], pictures[i + 1 if i + 1 < n else n - 3]
            least = np.minimum(np.abs(p - before).mean(2), np.abs(p - after).mean(2))
            change.append(least.reshape(18, 20, 32, 20).mean((1, 3)))
        change, scores = np.array(change), []
        for i in range(n):
            near = [j for j in range(max(0, i - 6), min(n, i + 7)) if j != i]
            normal = np.percentile(change[near], 60, axis=0)
            scores.append(np.sort(((change[i] - normal) / (normal * 0.6 + 2)).ravel())[-4])  # at least four blocks
        # with a moving camera every picture changes a lot: only what stands out in its own shot counts
        limit = max(1.6, 2.5 * float(np.median(scores)))
        bad = [(i + 1, round(float(score), 1)) for i, score in enumerate(scores) if score > limit]
        print(name, n, "pictures. Look at:" if bad else "pictures, nothing found.", bad or "")


def check_film(path="film-light.mp4"):
    info = json.loads(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,nb_frames", "-of", "json", path],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )["streams"]
    rows, last_cut, end = table()
    for s in info:
        print(s["codec_type"], s["duration"], "s, planned", round(frames(end) / FPS, 2))

    def run(*options):
        command = ["ffmpeg", "-hide_banner", "-i", path, *options, "-f", "null", "-"]
        return subprocess.run(command, capture_output=True, text=True).stderr

    # a cut is a much bigger change than the pictures around it
    log = run("-an", "-vf", "scale=480:-1,select='gte(scene,0)',metadata=print")
    times = [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]
    score = [float(x) for x in re.findall(r"scene_score=([\d.]+)", log)]
    for name, start, _ in rows[1:]:
        k = frames(start)
        window = range(max(1, k - 4), min(len(score), k + 5))
        found = max(window, key=lambda i: score[i])
        print("cut to", name, "planned", round(k / FPS, 2), "found", round(times[found], 2), "" if found == k else "  <- LOOK")
    print("\n".join(re.findall(r"Input (?:Integrated|True Peak).*", run("-vn", "-af", "loudnorm=print_format=summary"))))
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            path,
            "-vf",
            f"fps={40 / end},scale=480:-1,tile=5x8",
            "-frames:v",
            "1",
            "-update",
            "1",
            "sheet.jpg",
        ],
        check=True,
    )
    print("sheet.jpg: look at it")


def check_paths():
    import engine
    import shots  # noqa: F401
    from places import OBSTACLES

    for name, settings in engine.REGISTRY.items():
        for thing, (x, y, radius) in OBSTACLES.items():
            free = (
                min(np.hypot(*(np.array(settings["path"].at(f / FPS)[:2]) - (x, y))) for f in range(frame_count(name))) - radius
            )
            if free < SAFE:
                print(name, "comes close to", thing, round(float(free), 2), "m")
    print("paths checked")


if __name__ == "__main__":
    {"frames": check_frames, "film": check_film, "paths": check_paths}[sys.argv[1]]()
