import math

import bpy
import numpy as np

D = bpy.data


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = D.objects.new(name, None)
    o.location = loc
    o.rotation_euler = rot
    return link(o, parent)


def mat(
    name,
    col=(0.8, 0.8, 0.8),
    rough=0.5,
    metal=0,
    emit=None,
    es=0,
    spec=0.5,
    coat=0,
    bump=None,
    sss=0,
    sheen=0,
    trans=0,
    alpha=None,
):
    if name in D.materials:
        return D.materials[name]
    m = D.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    links = m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    if bump:  # (scale,strength,detail)
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = bump[0]
        t.inputs["Detail"].default_value = bump[2] if len(bump) > 2 else 3
        c = n.new("ShaderNodeTexCoord")
        links.new(c.outputs["Object"], t.inputs["Vector"])
        u = n.new("ShaderNodeBump")
        u.inputs["Strength"].default_value = bump[1]
        u.inputs["Distance"].default_value = 0.01
        links.new(t.outputs["Fac"], u.inputs["Height"])
        links.new(u.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*col, 1)
    return m


def nmat(name, fn):
    if name in D.materials:
        return D.materials[name]
    m = D.materials.new(name)
    m.use_nodes = True
    fn(m.node_tree, m.node_tree.nodes["Principled BSDF"])
    return m


def meshobj(name, v, f, m=None, parent=None, smooth=False, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = D.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], f)
    me.update()
    o = D.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    if m:
        me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return link(o, parent)


def bevel(o, w, seg=3, ang=0.6):
    b = o.modifiers.new("bev", "BEVEL")
    b.width = w
    b.segments = seg
    b.limit_method = "ANGLE"
    b.angle_limit = ang
    b.harden_normals = False
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    w_ = o.modifiers.new("wn", "WEIGHTED_NORMAL")
    w_.keep_sharp = False
    return o


def box(name, size, loc=(0, 0, 0), m=None, parent=None, bev=0, rot=(0, 0, 0), seg=3):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = meshobj(name, v, f, m, parent, loc=loc, rot=rot)
    if bev:
        bevel(o, bev, seg)
    return o


def lathe(name, prof, m=None, parent=None, n=48, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    v = []
    f = []
    k = len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, z in prof:
            v.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n):
        j = (i + 1) % n
        for q in range(k - 1):
            f.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
    o = meshobj(name, v, f, m, parent, smooth, loc, rot)
    if smooth:
        e = o.modifiers.new("es", "EDGE_SPLIT")
        e.split_angle = 0.7
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), bev=0.002, n=48):
    b = min(bev, h / 2.01, r / 2)
    return lathe(
        name, [(0, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2), (0, h / 2)], m, parent, n, loc, rot
    )


def poly(name, rings, thick, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bev=0, offset=0, fill="BOTH"):
    """2D polygon with holes, extruded, thickness centred"""
    c = D.curves.new(name, "CURVE")
    c.dimensions = "2D"
    c.fill_mode = fill
    c.extrude = max(thick / 2 - bev, 0)
    c.bevel_depth = bev
    c.bevel_resolution = 2
    c.offset = offset - bev if bev else offset
    for r in rings:
        s = c.splines.new("POLY")
        s.points.add(len(r) - 1)
        for p, q in zip(s.points, r):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    o = D.objects.new(name, c)
    o.location = loc
    o.rotation_euler = rot
    if m:
        c.materials.append(m)
    return link(o, parent)


def tube(name, pts, r, m=None, parent=None, cyc=False, loc=(0, 0, 0), smooth=True, rot=(0, 0, 0)):
    c = D.curves.new(name, "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = r
    c.bevel_resolution = 4
    c.use_fill_caps = True
    s = c.splines.new("NURBS" if smooth else "POLY")
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    if smooth:
        s.order_u = 3
        s.use_endpoint_u = True
    s.use_cyclic_u = cyc
    o = D.objects.new(name, c)
    o.location = loc
    o.rotation_euler = rot
    if m:
        c.materials.append(m)
    return link(o, parent)


def rrect(w, h, r, n=8, cx=0, cy=0):
    p = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            p.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return p


def cr(pts, n=12):
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = P[i - 1 : i + 3]
            out.append(
                tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t**3))
            )
    out.append(tuple(P[-2]))
    return out


def fillet(p0, p1, p2, r, n=8):
    p0, p1, p2 = map(lambda q: np.array(q, float), (p0, p1, p2))
    a = (p0 - p1) / np.linalg.norm(p0 - p1)
    b = (p2 - p1) / np.linalg.norm(p2 - p1)
    s = p1 + a * r
    e = p1 + b * r
    return [tuple((1 - t) ** 2 * s + 2 * (1 - t) * t * p1 + t * t * e) for t in np.linspace(0, 1, n)]
