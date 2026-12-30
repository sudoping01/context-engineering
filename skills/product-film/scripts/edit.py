"""python edit.py  ->  film-master.mp4, film.mp4 and film-light.mp4 (under LIGHT_MB, for chat and mail).

Grades every shot, adds the end card, joins picture and music."""

import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

from timeline import FPS, LOGO, SHOTS, SUBTITLE, TITLE, frame_count, frames, table

LIGHT_MB = 28
FONT = os.environ.get("FILM_FONT", "DejaVuSans.ttf")
# light noise removal, contrast, warm highlights, glow around bright parts, vignette, fine grain
GRADE = (
    "hqdn3d=1.2:1.2:3.5:3.5,eq=contrast=1.05:saturation=1.15:gamma=1.08,colorbalance=rm=.024:bm=-.024:rh=.016:bh=-.016,"
    "split[a][b];[b]lutyuv=y='max(val-176,0)*3':u=val:v=val,format=gbrp,gblur=sigma=26:steps=2[g];"
    "[a]format=gbrp[c];[c][g]blend=all_mode=screen:all_opacity=.22,vignette=PI/8,noise=alls=4:allf=t"
)
X264 = ["-c:v", "libx264", "-pix_fmt", "yuv420p"]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def clip(name):
    count = frame_count(name)
    missing = [f for f in range(1, count + 1) if not os.path.exists(f"frames/{name}/{f:04d}.jpg")]
    if missing:
        raise SystemExit(f"{name}: pictures missing: {missing[:10]}")
    ffmpeg(
        "-framerate",
        FPS,
        "-start_number",
        1,
        "-i",
        f"frames/{name}/%04d.jpg",
        "-filter_complex",
        f"[0]{GRADE},format=yuv420p[o]",
        "-map",
        "[o]",
        "-frames:v",
        count,
        *X264,
        "-crf",
        10,
        "-preset",
        "fast",
        f"clips/{name}.mp4",
    )


def end_card(count):
    card = Image.new("RGB", (1920, 1080))
    draw = ImageDraw.Draw(card)
    if LOGO:
        logo = Image.open(LOGO).convert("RGBA")
        logo.thumbnail((640, 260), Image.LANCZOS)
        card.paste(logo, ((1920 - logo.width) // 2, 500 - logo.height), logo)
    draw.text(
        (960, 590 if LOGO else 520), TITLE, font=ImageFont.truetype(FONT, 46 if LOGO else 84), fill=(238, 240, 244), anchor="mm"
    )
    draw.text((960, 670), SUBTITLE, font=ImageFont.truetype(FONT, 30), fill=(150, 156, 166), anchor="mm")
    card.save("clips/card.png")
    ffmpeg(
        "-loop",
        1,
        "-framerate",
        FPS,
        "-i",
        "clips/card.png",
        "-vf",
        f"fade=in:0:12,fade=out:{count - 14}:13",
        "-frames:v",
        count,
        *X264,
        "-crf",
        12,
        "clips/end-card.mp4",
    )


def main():
    os.makedirs("clips", exist_ok=True)
    names = [n for n, _ in SHOTS]
    for name in names:
        clip(name)
    _, last_cut, end = table()
    end_card(frames(end) - frames(last_cut))
    with open("clips/list.txt", "w") as f:
        f.writelines(f"file '{n}.mp4'\n" for n in [*names, "end-card"])
    ffmpeg(
        "-f",
        "concat",
        "-safe",
        0,
        "-i",
        "clips/list.txt",
        "-i",
        "music.wav",
        "-filter_complex",
        "[1]loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[a]",
        "-map",
        "0:v",
        "-map",
        "[a]",
        *X264,
        "-crf",
        14,
        "-preset",
        "fast",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-t",
        frames(end) / FPS,
        "-movflags",
        "+faststart",
        "film-master.mp4",
    )
    ffmpeg(
        "-i",
        "film-master.mp4",
        *X264,
        "-crf",
        17,
        "-maxrate",
        "26M",
        "-bufsize",
        "40M",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        "film.mp4",
    )
    rate = min(12000, int(LIGHT_MB * 8000 / end * 0.97 - 160))
    for step in (1, 2):
        out = (
            ["-an", "-f", "null", "-"]
            if step == 1
            else ["-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "film-light.mp4"]
        )
        ffmpeg("-i", "film-master.mp4", *X264, "-b:v", f"{rate}k", "-pass", step, "-passlogfile", "clips/two-pass", *out)
    print("film-master.mp4, film.mp4, film-light.mp4", round(end, 2), "s")


if __name__ == "__main__":
    main()
