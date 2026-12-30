"""Turns shots into pictures.

python engine.py preview N [SHOT...]     N small pictures per shot, in preview/
python engine.py still SHOT@SECOND ...   one full-size picture, in stills/
python engine.py final [SHOT...]         every picture, in frames/SHOT/. Finished pictures are kept.
"""

import glob
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

import hero as product
from mesh import D, cr, link, reset
from timeline import FPS, frame_count
from timeline import SHOTS as ORDER

SAMPLES = 16
HOT, COOL = 90, 80  # degrees: pause above HOT until COOL
REGISTRY = {}


def smooth(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def straight(u):
    return min(1, max(0, u))


def between(keys, t, ease=smooth):
    """keys: [(second, number or tuple)]"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, start), (b, end) in zip(keys, keys[1:]):
        if t <= b:
            k = ease((t - a) / (b - a))
            if isinstance(start, tuple):
                return tuple(p + (q - p) * k for p, q in zip(start, end))
            return start + (end - start) * k
    return keys[-1][1]


class Path:
    """A smooth line through points. drive: [(second, metres)], turns: [(from, to, angle)] turning on the spot."""

    def __init__(self, points, drive=((0, 0.0),), turns=(), heading=0.0, linear=False):
        self.line = np.array(cr(points, 40)) if len(points) > 1 else np.array([points[0], points[0]])
        steps = np.linalg.norm(np.diff(self.line, axis=0), axis=1)
        self.along = np.r_[0, np.cumsum(steps)]
        self.moving = len(points) > 1
        self.drive, self.turns, self.heading = list(drive), turns, heading
        self.ease = straight if linear else smooth

    def _point(self, metres):
        return np.array([np.interp(metres, self.along, self.line[:, i]) for i in (0, 1)])

    def at(self, t):
        metres = min(self.along[-1], max(0, between(self.drive, t, self.ease)))
        x, y = self._point(metres)
        angle = self.heading
        if self.moving:
            dx, dy = self._point(min(self.along[-1], metres + 0.06)) - self._point(max(0, metres - 0.06))
            angle = math.atan2(dy, dx)
        for start, end, turn in self.turns:
            angle += turn * smooth((t - start) / (end - start))
        return x, y, angle


def shot(name, **settings):
    REGISTRY[name] = settings


def camera_at(settings, t):
    ease = straight if settings.get("linear") else smooth
    place, target = (Vector(between(settings[k], t, ease)) for k in ("camera", "look"))
    # a very small movement, like a camera held by a person
    place += Vector((0.003 * math.sin(1.1 * t), 0.003 * math.sin(0.9 * t + 1), 0.002 * math.sin(1.3 * t + 2)))
    return place, target


def set_up(name, scale=1.0, samples=SAMPLES):
    s, count = REGISTRY[name], frame_count(name)
    scene = reset()
    item = product.build()
    s["place"]()
    lens = D.cameras.new("camera")
    camera = link(D.objects.new("camera", lens))
    scene.camera = camera
    lens.lens, lens.clip_start = s.get("lens", 35), 0.02
    lens.dof.use_dof, lens.dof.aperture_fstop = True, s.get("fstop", 4)
    rolled, last, angle, view = 0, s["path"].at(-1 / FPS), None, None
    for f in range(count + 2):  # one frame before and after, for the motion blur
        t = (f - 1) / FPS
        x, y, heading = s["path"].at(t)
        # keep angles continuous: a jump by a full turn smears the picture
        angle = heading if angle is None else angle + (heading - angle + math.pi) % (2 * math.pi) - math.pi
        rolled += (x - last[0]) * math.cos(angle) + (y - last[1]) * math.sin(angle)
        last = (x, y)
        root = item["root"]
        root.location, root.rotation_euler = (x, y, 0), (0, 0, angle)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        for wheel in item["wheels"]:
            wheel.rotation_euler = (0, rolled / item["radius"], 0)
            wheel.keyframe_insert("rotation_euler", frame=f)
        item["animate"].frame = f
        item["animate"](t, s.get("hero", {}))
        place, target = camera_at(s, t)
        turn = (target - place).to_track_quat("-Z", "Y")
        view = turn.to_euler() if view is None else turn.to_euler("XYZ", view)
        camera.location, camera.rotation_euler = place, view
        focus = s.get("focus", "hero")
        point = Vector((x, y, 0.4)) if focus == "hero" else Vector(focus)
        lens.dof.focus_distance = max(0.1, (point - place).dot((target - place).normalized()))
        camera.keyframe_insert("location", frame=f)
        camera.keyframe_insert("rotation_euler", frame=f)
        lens.dof.keyframe_insert("focus_distance", frame=f)
    for action in D.actions:
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
    render, eevee = scene.render, scene.eevee
    render.engine, eevee.taa_render_samples = "BLENDER_EEVEE_NEXT", samples
    eevee.use_raytracing, eevee.use_shadows, eevee.shadow_pool_size = True, True, "1024"
    render.fps, render.use_motion_blur, render.motion_blur_shutter = FPS, True, 0.5
    render.resolution_x, render.resolution_y, render.resolution_percentage = 1920, 1080, int(100 * scale)
    render.image_settings.file_format, render.image_settings.quality = "JPEG", 95
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = s.get("exposure", 0.2)
    return scene, count


def picture(scene, frame, path):
    """Written under another name first: a stopped render never leaves half a picture."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    part = path[:-4] + ".part.jpg"
    scene.frame_set(frame)
    scene.render.filepath = os.path.abspath(part)
    bpy.ops.render.render(write_still=True)
    os.replace(part, path)


def temperature():
    values = []
    for folder in glob.glob("/sys/class/hwmon/hwmon*"):
        with open(folder + "/name") as name:
            if name.read().strip() in ("coretemp", "k10temp"):
                with open(folder + "/temp1_input") as value:
                    values.append(int(value.read()) / 1000)
    return max(values, default=0)


def cool_down():
    if temperature() > HOT:
        until = time.time() + 60
        while temperature() > COOL and time.time() < until:
            time.sleep(1)


def main():
    import shots  # noqa: F401  fills REGISTRY

    mode, rest = sys.argv[1], sys.argv[2:]
    if mode == "still":
        for item in rest:
            name, second = item.split("@")
            scene, _ = set_up(name)
            picture(scene, int(float(second) * FPS) + 1, f"stills/{name}_{second}.jpg")
        return
    amount = int(rest.pop(0)) if mode == "preview" else 0
    for name in rest or [n for n, _ in ORDER]:
        start = time.time()
        if mode == "preview":
            scene, count = set_up(name, 0.33, 6)
            for k, f in enumerate(np.linspace(1, count, amount).round().astype(int)):
                picture(scene, int(f), f"preview/{name}_{k:02d}.jpg")
        elif mode == "final":
            scene, count = set_up(name)
            for f in range(1, count + 1):
                path = f"frames/{name}/{f:04d}.jpg"
                if not os.path.exists(path):
                    cool_down()
                    picture(scene, f, path)
        else:
            sys.exit(__doc__)
        print("FILM", name, "ready,", round(time.time() - start), "s", flush=True)


if __name__ == "__main__":
    sys.modules["engine"] = sys.modules["__main__"]  # shots.py registers into this module
    main()
