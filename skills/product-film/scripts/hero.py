"""The product. Replace this sample rover with your own model.

build() returns a dict:
  root      the object that moves along the path (origin on the floor, front towards +x)
  wheels    objects that roll, radius in `radius` (empty list if nothing rolls)
  animate   function(t, state) called for every frame; state is the `hero=` dict of the shot
"""

import math

from mesh import box, cyl, empty, mat, poly, rrect


def build():
    root = empty("hero")
    shell = mat("shell", (0.80, 0.78, 0.74), 0.35, coat=0.3)
    dark = mat("dark", (0.015, 0.016, 0.02), 0.3, coat=0.4)
    tyre = mat("tyre", (0.02, 0.02, 0.02), 0.8)
    light = mat("face", (0, 0, 0), 1, emit=(0.75, 0.93, 1), es=3.0)
    box("body", (0.62, 0.44, 0.34), (0, 0, 0.36), shell, root, 0.07, seg=6)
    box("lid", (0.54, 0.38, 0.03), (0, 0, 0.54), dark, root, 0.012)
    box("screen", (0.02, 0.32, 0.17), (0.309, 0, 0.39), dark, root, 0.008)
    eyes = []
    for side in (-1, 1):
        eye = empty("eye", root, (0.3205, side * 0.065, 0.39))
        shape = [rrect(0.030, 0.060, 0.0149)]
        poly("eye", shape, 0.001, light, eye, rot=(math.pi / 2, 0, math.pi / 2))
        eyes.append(eye)
    wheels = []
    for x in (-0.19, 0.19):
        for side in (-1, 1):
            axle = empty("axle", root, (x, side * 0.25, 0.11))
            cyl("tyre", 0.11, 0.06, m=tyre, parent=axle, rot=(math.pi / 2, 0, 0), bev=0.015)
            cyl("hub", 0.05, 0.064, m=shell, parent=axle, rot=(math.pi / 2, 0, 0), bev=0.004)
            wheels.append(axle)

    def animate(t, state):
        """state: wake=second the eyes open, blink=[seconds]"""
        wake = state.get("wake")
        opening = 1.0 if wake is None else min(1, max(0, (t - wake) / 0.35))
        for blink in state.get("blink", []):
            opening *= 1 - math.exp(-(((t - blink) / 0.055) ** 2))
        for eye in eyes:
            eye.scale = (1, 1, max(0.05, opening))
            eye.keyframe_insert("scale", frame=animate.frame)

    animate.frame = 0
    return dict(root=root, wheels=wheels, radius=0.11, animate=animate)
