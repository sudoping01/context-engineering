"""Places for the film: materials, building blocks, and one sample room. Units are metres."""

import math
import random

import bpy
import numpy as np
from mathutils import Vector

from mesh import D, box, cyl, empty, lathe, link, mat, meshobj, nmat, poly, tube


# ---------- materials
def plaster(name, colour):
    return mat(name, colour, 0.88, bump=(9, 0.10, 6), spec=0.25)


def terrazzo(name="terrazzo", base=(0.66, 0.60, 0.52)):
    def build(tree, shader):
        nodes, links = tree.nodes, tree.links
        coords = nodes.new("ShaderNodeTexCoord")
        cells = nodes.new("ShaderNodeTexVoronoi")
        cells.inputs["Scale"].default_value = 26
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].color = (*base, 1)
        for at, c in ((0.80, (0.42, 0.24, 0.15)), (0.88, (0.80, 0.76, 0.70)), (0.95, (0.20, 0.18, 0.17))):
            ramp.color_ramp.elements.new(at).color = (*c, 1)
        links.new(coords.outputs["Object"], cells.inputs["Vector"])
        links.new(cells.outputs["Color"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value = 0.28

    return nmat(name, build)


def wood(name="wood", dark=(0.10, 0.05, 0.026), pale=(0.26, 0.15, 0.08)):
    def build(tree, shader):
        nodes, links = tree.nodes, tree.links
        coords = nodes.new("ShaderNodeTexCoord")
        stretch = nodes.new("ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = (1.2, 14, 14)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3
        noise.inputs["Detail"].default_value = 6
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.68
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*pale, 1)
        links.new(coords.outputs["Object"], stretch.inputs["Vector"])
        links.new(stretch.outputs["Vector"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value = 0.45

    return nmat(name, build)


# ---------- light
def area(at, target, width, height, power, colour=(1, 1, 1), shadow=True):
    lamp = D.lights.new("area", "AREA")
    lamp.shape, lamp.size, lamp.size_y = "RECTANGLE", width, height
    lamp.energy, lamp.color, lamp.use_shadow = power, colour, shadow
    o = link(D.objects.new("area", lamp))
    o.location = at
    o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


def sun(direction, power, colour=(1, 0.85, 0.65), softness=1.0):
    lamp = D.lights.new("sun", "SUN")
    lamp.energy, lamp.color, lamp.angle = power, colour, math.radians(softness)
    o = link(D.objects.new("sun", lamp))
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    return o


def world(colour, strength):
    w = D.worlds.new("world")
    bpy.context.scene.world = w
    w.use_nodes = True
    background = w.node_tree.nodes["Background"]
    background.inputs[0].default_value = (*colour, 1)
    background.inputs[1].default_value = strength


def sky(strength=1.5, radius=40):
    """A dome with a colour gradient. It gives no light and no shadow, it is only seen."""

    def build(tree, shader):
        nodes, links = tree.nodes, tree.links
        shader.inputs["Base Color"].default_value = (0, 0, 0, 1)
        coords = nodes.new("ShaderNodeTexCoord")
        split = nodes.new("ShaderNodeSeparateXYZ")
        ramp = nodes.new("ShaderNodeValToRGB")
        low, high = ramp.color_ramp.elements
        low.position, low.color = 0.10, (0.72, 0.78, 0.86, 1)
        high.position, high.color = 0.42, (0.12, 0.32, 0.72, 1)
        links.new(coords.outputs["Generated"], split.inputs[0])
        links.new(split.outputs[2], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = strength

    curve = [(radius * math.cos(a), radius * math.sin(a)) for a in np.linspace(-0.12, math.pi / 2, 24)]
    dome = lathe("sky", curve, nmat("sky", build), None, 64)
    dome.visible_shadow = dome.visible_diffuse = False
    return dome


# ---------- building blocks
def arch(centre, width, height, steps=24):
    r = width / 2
    top = [(centre + r * math.cos(a), height - r + r * math.sin(a)) for a in np.linspace(math.pi, 0, steps)]
    return [(centre - r, 0), *top, (centre + r, 0)]


def wall(start, end, height, material, arches=(), thickness=0.25):
    """The inner face is the line start-end, the thickness goes to its left. arches: (distance, width, height)"""
    start, end = Vector((*start, 0)), Vector((*end, 0))
    along = end - start
    angle = math.atan2(along.y, along.x)
    outline = [(0, 0)]
    for hole in sorted(arches):
        outline += arch(*hole)
    outline += [(along.length, 0), (along.length, height), (0, height)]
    left = Vector((-math.sin(angle), math.cos(angle), 0))
    return poly("wall", [outline], thickness, material, None, start + left * thickness / 2, (math.pi / 2, 0, angle))


def plant(at, height=1.8, leaves=11, seed=1):
    rng = random.Random(seed)
    base = empty("plant", None, at)
    clay = mat("clay", (0.55, 0.27, 0.16), 0.75, bump=(30, 0.2))
    green = mat("leaf", (0.045, 0.13, 0.035), 0.42, sheen=0.1)
    lathe("pot", [(0, 0), (0.15, 0), (0.21, 0.27), (0.21, 0.38), (0.185, 0.38), (0.18, 0.33), (0, 0.33)], clay, base)
    for i in range(leaves):
        turn, lean = i * 2.4 + rng.uniform(-0.3, 0.3), rng.uniform(0.10, 0.42)
        top = Vector((lean * math.cos(turn), lean * math.sin(turn), 0.33 + height * rng.uniform(0.45, 0.8)))
        tube("stalk", [(0, 0, 0.3), (top.x * 0.3, top.y * 0.3, top.z * 0.6), top], 0.009, green, base)
        length, width = height * rng.uniform(0.32, 0.42), height * rng.uniform(0.07, 0.09)
        points, faces = [], []
        for k in range(13):
            u = k / 12
            half = width * math.sin(math.pi * min(1, u * 0.92 + 0.06)) ** 0.8
            drop = -0.55 * length * u * u
            points += [(length * u, -half, drop + half * 0.35), (length * u, 0, drop), (length * u, half, drop + half * 0.35)]
        for k in range(12):
            faces += [(3 * k, 3 * k + 3, 3 * k + 4, 3 * k + 1), (3 * k + 1, 3 * k + 4, 3 * k + 5, 3 * k + 2)]
        meshobj("leaf", points, faces, green, base, True, top, (rng.uniform(-0.3, 0.3), -rng.uniform(0.3, 0.8), turn))
    return base


def pendant(at, ceiling, radius=0.35, power=25):
    base = empty("pendant", None, at)
    shade = mat("shade", (0.46, 0.29, 0.14), 0.8)
    lathe(
        "shade",
        [(0.03, 0.2), (radius * 0.6, 0.16), (radius, 0), (radius * 0.98, 0), (radius * 0.57, 0.15), (0.03, 0.19)],
        shade,
        base,
    )
    tube("cord", [(0, 0, 0.2), (0, 0, ceiling - at[2])], 0.003, mat("iron", (0.02, 0.02, 0.02), 0.5), base, smooth=False)
    glow = mat("bulb", (1, 1, 1), emit=(1, 0.72, 0.42), es=12)
    lathe("bulb", [(0, -0.02), (0.035, 0.01), (0.03, 0.06), (0, 0.08)], glow, base, 20)
    lamp = D.lights.new("pendant", "POINT")
    lamp.energy, lamp.color, lamp.use_shadow = power, (1, 0.72, 0.42), False
    link(D.objects.new("pendant", lamp), base).location = (0, 0, -0.06)


# ---------- sample place: replace it with places of your own story
OBSTACLES = {"table": (1.6, 1.75, 0.45), "plant 1": (4.0, 1.9, 0.25), "plant 2": (-4.2, 1.9, 0.25)}


def sunny_hall(day=1.0):
    """Long hall, arches open to the garden on the south side (camera side is y < 0)."""
    cream, terra = plaster("cream", (0.76, 0.63, 0.50)), plaster("terra", (0.50, 0.235, 0.135))
    world((0.85, 0.87, 1), 0.05 + 0.20 * day)
    box("floor", (14, 14, 0.1), (0, -2, -0.05), terrazzo())
    box("ceiling", (12, 5.4, 0.1), (0, 0, 3.65), plaster("white", (0.80, 0.77, 0.72)))
    wall((-6, 2.5), (6, 2.5), 3.6, terra)
    wall((6, 2.5), (6, -2.5), 3.6, cream, [(2.5, 2.2, 2.9)])
    wall((-6, -2.5), (-6, 2.5), 3.6, cream, [(2.5, 2.2, 2.9)])
    wall((6, -2.5), (-6, -2.5), 3.6, cream, [(1.6 + 2.2 * k, 1.7, 2.9) for k in range(5)])
    for x in (-3, 0, 3):
        pendant((x, 0, 2.6), 3.6)
    cyl("table", 0.45, 0.04, (1.6, 1.75, 0.74), wood())
    cyl("foot", 0.04, 0.72, (1.6, 1.75, 0.36), mat("iron", (0.02, 0.02, 0.02), 0.5))
    plant((4.0, 1.9, 0), 2.2, seed=3)
    plant((-4.2, 1.9, 0), 1.9, seed=8)
    sun((0.45, 0.9, -0.75), 6.5 * day)
    area((0, 0, 3.55), (0, 0, 0), 11, 4, 60 + 130 * day, (1, 0.88, 0.74), shadow=False).visible_glossy = False
    sky(1.5 * day)
