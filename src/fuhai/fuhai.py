import bpy as b, bmesh, random as r, os, sys, math, time, itertools
from mathutils import Vector
from math import *
from pathlib import Path
import numpy as np

os.chdir(Path(__file__).resolve().parent)
r.seed(381)
U = r.uniform
C = r.choice
S = (-1, 1)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = "CYCLES"
cy = s.cycles
cy.device = "CPU"
cy.samples = 10
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 3
cy.diffuse_bounces = 1
cy.glossy_bounces = 2
cy.sample_clamp_indirect = 4
cy.blur_glossy = 0.7
cy.use_animated_seed = False
s.render.use_persistent_data = True
s.render.resolution_x = 1920
s.render.resolution_y = 816
s.render.resolution_percentage = 100
s.render.fps = 24
s.render.image_settings.file_format = "PNG"
s.render.image_settings.compression = 12
s.render.image_settings.color_mode = "RGB"
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
b.context.preferences.filepaths.save_version = 0


def group(name):
    global coll
    coll = b.data.collections.get(name)
    if not coll:
        coll = b.data.collections.new(name)
        s.collection.children.link(coll)


group("01  山川")


def node(t, k, **kw):
    n = t.nodes.new("ShaderNode" + k)
    for key, v in kw.items():
        n.inputs[key].default_value = v
    return n


def link(t, n, i, o, j):
    t.links.new(n.outputs[i], o.inputs[j])


def color(c):
    return (
        tuple((int(c[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
        if isinstance(c, str)
        else c
    )


def ramp(t, n, stops, idx=0):
    a = node(t, "ValToRGB")
    for i, (pos, c) in enumerate(stops):
        e = a.color_ramp.elements[i] if i < 2 else a.color_ramp.elements.new(pos)
        e.position = pos
        e.color = color(c)
    link(t, n, idx, a, 0)
    return a


def shader(a):
    return next(n for n in a.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def material(name, h, rough=0.52, metal=0, em=0):
    a = b.data.materials.new(name)
    a.use_nodes = True
    a.diffuse_color = color(h)
    q = shader(a)
    for k, v in zip(
        ["Base Color", "Roughness", "Metallic", "Emission Color", "Emission Strength"],
        [color(h), rough, metal, color(h), em],
    ):
        q.inputs[k].default_value = v
    return a


def surface(name, c1, c2, rough, scale, dist, stretch=(1, 1, 1), metal=0):
    a = material(name, c2, rough, metal)
    t = a.node_tree
    q = shader(a)
    tex = node(t, "TexCoord")
    w = node(t, "VectorMath")
    w.operation = "MULTIPLY"
    w.inputs[1].default_value = stretch
    link(t, tex, "Object", w, 0)
    n = node(t, "TexNoise", Scale=scale, Detail=4.2, Roughness=0.67)
    link(t, w, 0, n, 0)
    cr = ramp(t, n, [(0.265, c1), (0.74, c2)])
    link(t, cr, 0, q, "Base Color")
    fine = node(t, "TexNoise", Scale=scale * 13, Detail=2.4, Roughness=0.62)
    link(t, w, 0, fine, 0)
    bump = node(t, "Bump", Strength=0.42, Distance=dist)
    link(t, fine, 0, bump, "Height")
    link(t, bump, 0, q, "Normal")
    roughen = node(t, "MapRange")
    roughen.inputs[3].default_value = rough - 0.15
    roughen.inputs[4].default_value = rough + 0.18
    link(t, n, 0, roughen, 0)
    link(t, roughen, 0, q, "Roughness")
    return a


red = surface("大漆 · 朱砂", "461912", "b4361c", 0.31, 3, 0.0023, (4, 4, 0.45))
chest = surface("楠木油饰", "180e0b", "72311c", 0.46, 4.2, 0.0028, (0.35, 0.35, 3))
blue = surface("石青地仗", "0a2331", "215678", 0.53, 5, 0.0024)
jade = surface("石绿旋子", "143835", "377d70", 0.48, 6, 0.002)
gold = surface("铜鎏金", "884617", "f4c367", 0.32, 4, 0.0016, metal=0.77)
bronze = surface("包浆铜", "1f2824", "895729", 0.46, 5, 0.003, metal=0.66)
amber = surface("黄琉璃 · 蜜蜡", "874007", "efa32a", 0.255, 3, 0.0014)
green = surface("绿琉璃 · 翡翠", "0e302e", "38756a", 0.26, 3, 0.0016)
slate = surface("青筒瓦", "17252e", "535f63", 0.36, 3, 0.0022)
for a in [red, green, amber, gold]:
    shader(a).inputs["Coat Weight"].default_value = 0.26
    shader(a).inputs["Coat Roughness"].default_value = 0.18
limestone = surface("青白石 · 风化", "847867", "e0d7c0", 0.62, 2.4, 0.014)
gray = surface("水磨砖", "343734", "777670", 0.71, 3.4, 0.012)
edge = surface("石阶", "615e52", "b4ad97", 0.62, 2.8, 0.014)
bark = surface("松皮", "1e1712", "635443", 0.86, 3, 0.065, (2.8, 2.8, 0.52))
rock = surface("湖石", "252522", "807968", 0.78, 2, 0.054)
moss = surface("青苔", "192117", "5c5823", 0.88, 4, 0.033)
ground = surface("腐殖土", "201e12", "48501b", 0.91, 1.4, 0.055)
paper = material("绢窗透光", "ffae55", 0.82, em=0.86)
silk = material("宫灯红纱", "ff5118", 0.58, em=3.8)
silklight = material("灯芯", "ffb553", 0.52, em=6)


def twigmat(h):
    a = material("秋叶 · " + h, h, 0.67, em=0.085)
    shader(a).inputs["Specular IOR Level"].default_value = 0.21
    return a


foliage = [
    [twigmat(c) for c in h.split()]
    for h in [
        "14291e 223a20 3b5324 637036",
        "45290f 936019 cf8a16 f9bd27",
        "541e0e 852006 bd3d0d ec6310",
        "292f12 465019 6e7921 959631",
        "1b3527 304728 536634 6e7b30",
    ]
]
V = []
F = []
M = []
A = []
smooth = []


def add(v, f, a, sm=False):
    k = len(V)
    V.extend(v)
    F.extend([tuple(k + i for i in face) for face in f])
    if a not in A:
        A.append(a)
    M.extend([A.index(a)] * len(f))
    smooth.extend([sm] * len(f))


def place(data, xyz=(0, 0, 0), scale=(1, 1, 1), rot=0, name=None):
    obj = b.data.objects.new(name or data.name, data)
    obj.location = xyz
    obj.scale = scale
    obj.rotation_euler.z = rot
    coll.objects.link(obj)
    return obj


def flush(name, template=False):
    mesh = b.data.meshes.new(name)
    nv = len(V)
    nf = len(F)
    lengths = np.fromiter(map(len, F), np.int32, nf)
    mesh.vertices.add(nv)
    mesh.loops.add(int(lengths.sum()))
    mesh.polygons.add(nf)
    mesh.vertices.foreach_set("co", np.asarray(V, dtype="f").ravel())
    mesh.loops.foreach_set(
        "vertex_index", np.fromiter(itertools.chain.from_iterable(F), np.int32, int(lengths.sum()))
    )
    mesh.polygons.foreach_set("loop_start", np.cumsum(lengths, dtype="i") - lengths)
    for a in A:
        mesh.materials.append(a)
    mesh.polygons.foreach_set("material_index", np.array(M, dtype="i"))
    mesh.polygons.foreach_set("use_smooth", np.array(smooth, dtype="?"))
    mesh.update(calc_edges=True)
    V.clear()
    F.clear()
    M.clear()
    A.clear()
    smooth.clear()
    return mesh if template else place(mesh)


cube = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]


def box(x, y, z, l, d, h, a):
    add([(x + i * l * 0.5, y + j * d * 0.5, z + k * h * 0.5) for k in S for j in S for i in S], cube, a)


def beam(a, b, w, h, mat):
    u, v = Vector(a), Vector(b)
    n = (v - u).normalized()
    m = n.cross(Vector((0, 0, 1))).normalized()
    if not m.length:
        m = Vector((1, 0, 0))
    z = m.cross(n)
    add([p + m * i * w * 0.5 + z * j * h * 0.5 for j in S for i in S for p in (u, v)], cube, mat)


def tube(o, p, d, a, n=8, d2=None, sm=True):
    u = Vector(p) - Vector(o)
    if u.length < 0.00001:
        return
    u.normalize()
    v = u.orthogonal().normalized()
    h = u.cross(v)
    ring = [v * cos(i * tau / n) + h * sin(i * tau / n) for i in range(n)]
    add(
        [Vector(c) + t * rad for c, rad in ((o, d), (p, d if d2 == None else d2)) for t in ring],
        [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        + [tuple(reversed(range(n))), tuple(range(n, 2 * n))],
        a,
        sm,
    )


def lathe(x, y, z, prof, a, n=16):
    add(
        [
            (x + rr * cos(tau * i / n), y + rr * sin(tau * i / n), z + zz)
            for zz, rr in prof
            for i in range(n)
        ],
        [
            (j + i, j + (i + 1) % n, j + (i + 1) % n + n, j + i + n)
            for j in range(0, n * (len(prof) - 1), n)
            for i in range(n)
        ],
        a,
        True,
    )


def path(pts, w, a, n=7):
    for x, y in zip(pts, pts[1:]):
        tube(x, y, w, a, n)


def ico(sub):
    m = bmesh.new()
    bmesh.ops.create_icosphere(m, subdivisions=sub, radius=1)
    m.verts.index_update()
    return [tuple(v.co) for v in m.verts], [tuple(v.index for v in f.verts) for f in m.faces]


ico2 = ico(2)
ico3 = ico(3)


def ball(x, y, z, l, d, h, a, j=0, hi=False):
    vs, fs = ico3 if hi else ico2
    add(
        [
            (x + i * l * g, y + k * d * g, z + m * h * g)
            for i, k, m in vs
            for g in [U(1 - j, 1 + j) if j else 1]
        ],
        fs,
        a,
        True,
    )


def stamp(label):
    print(">>>", label, round(time.time() - start, 2), flush=True)


start = time.time()


def lantern(x, y, z, radius=0.26):
    R = radius
    lathe(
        x,
        y,
        z,
        [
            (-1.08 * R, 0.31 * R),
            (-0.94 * R, 0.67 * R),
            (-0.69 * R, 0.91 * R),
            (0, R),
            (0.69 * R, 0.91 * R),
            (0.94 * R, 0.67 * R),
            (1.08 * R, 0.31 * R),
        ],
        silk,
        24,
    )
    for j in S:
        for t, d, c in [(1, 0.59, bronze), (0.92, 0.71, gold), (1.13, 0.36, gold)]:
            tube((x, y, z + j * R * t - 0.019), (x, y, z + j * R * t + 0.019), R * d, c, 20)
    for sign in S:
        for j in range(2):
            rad = R * (0.868 - j * 0.018)
            t = sign * (0.75 + j * 0.036) * R
            lathe(x, y, z, [(t - 0.002, rad), (t + 0.002, rad)], gold, 32)
    for m in range(16):
        u = cos(tau * m / 16)
        v = sin(tau * m / 16)
        path(
            [
                (x + u * R * q, y + v * R * q, z + R * w)
                for q, w in [(0.7, -0.93), (0.92, -0.68), (1.01, 0), (0.92, 0.68), (0.7, 0.93)]
            ],
            0.0038,
            red,
            4,
        )
    tube((x, y, z - 1.1 * R), (x, y, z + 2.42 * R), 0.015, bronze)
    ball(x, y, z - 1.34 * R, 0.045, 0.045, 0.055, gold)
    for j in range(24):
        th = j * tau / 24
        tube(
            (x + 0.021 * cos(th), y + 0.021 * sin(th), z - 1.42 * R),
            (x + 0.048 * cos(th), y + 0.048 * sin(th), z - R * (2.351 + 0.06 * sin(j * 4))),
            0.0057,
            red,
            4,
        )
    tube((x, y, z - 1.42 * R), (x, y, z - 1.6 * R), 0.032, gold, 10, 0.03)
    for j in range(24):
        a = j * tau / 24
        b = (j + 1) * tau / 24
        for k in S:

            def ribbon(t, v):
                return x + 0.863 * R * cos(t), y + 0.863 * R * sin(t), z + k * R * (0.776 + v)

            tube(ribbon(a, -0.036), ribbon(b, 0.05), 0.003, gold, 4)
            tube(ribbon(a, 0.05), ribbon(b, -0.036), 0.003, gold, 4)


def roof(L, D, a, lower, detail):
    H = 0.78 * D if L - D > 0.85 else 1.08 * D
    R = max(0, L - D)
    for axis in range(2):
        for sign in S:
            W = D if axis else L
            lim = 1.89 if lower else D

            def pt(u, v, h=0):
                t = max(0, v / D)
                up = max(0, (abs(u) - W + D) / D)
                dz = (0.27 * t + 0.73 * t * t) * H if not lower else v * 0.32
                z = h + dz + 0.172 * D * up**4 * max(0, 1 - t) ** 1.44
                return (sign * (L - v), u, z) if axis else (u, sign * (D - v), z)

            N = ceil(2 * W / (0.205 if detail else 0.245))
            unit = 2 * W / N
            for i in range(N):
                u = -W + unit * i

                def surf(v, h=0):
                    return [pt(max(-W + v, min(W - v, u + unit * k)), v, h) for k in (0, 1)]

                rows = 8 if lower else 16
                outer = [
                    pt((u + unit * k) * (1 - v / W), v, -0.054)
                    for v in [lim * j / rows for j in range(rows + 1)]
                    for k in (0, 1)
                ]
                add(outer, [(j, j + 1, j + 3, j + 2) for j in range(0, 2 * rows, 2)], a, True)
                u0, u1 = u, u + unit
                for h, d, c, width in [
                    (-0.24, 0.135, red, 0.118),
                    (-0.135, 0.082, blue, 0.139),
                    (-0.325, 0.04, gold, 0.13),
                    (-0.066, 0.05, a, 0.163),
                ]:
                    beam(pt(u0, 0, h), pt(u1, 0, h), width, d, c)
                v = min(lim, W - abs(u + 0.5 * unit))
                if v < 0.024:
                    continue
                mid = u + 0.5 * unit
                beam(pt(mid, -0.05, -0.22), pt(mid, min(1.85, v), -0.29), 0.091, 0.108, chest)
                if detail:
                    tube(pt(mid, -0.035, -0.223), pt(mid, -0.101, -0.223), 0.039, gold, 7)
                rows = max(1, ceil(v / 0.38))
                # Raised barrel tiles with overlapping cuffs
                ns = 6 if detail else 4
                vv = []
                for j in range(rows + 1):
                    b = v * j / rows
                    for dv, amp in [(0, 1.1), (0.045, 0.98)] if detail and j < rows else [(0, 1)]:
                        vv.extend(
                            pt(
                                mid + 0.069 * cos(pi * k / ns) * amp,
                                b + dv,
                                -0.045 + 0.091 * sin(pi * k / ns) * amp,
                            )
                            for k in range(ns + 1)
                        )
                add(
                    vv,
                    [
                        (j + i, j + i + 1, j + i + 2 + ns, j + i + 1 + ns)
                        for j in range(0, len(vv) - ns - 1, ns + 1)
                        for i in range(ns)
                    ],
                    a,
                    True,
                )
                tube(pt(mid, 0.054, -0.044), pt(mid, -0.088, -0.044), 0.083, a, 12 if detail else 7)
                if detail:
                    tube(pt(mid, -0.087, -0.044), pt(mid, -0.103, -0.044), 0.062, a, 12)
                    tube(pt(mid, -0.099, -0.044), pt(mid, -0.118, -0.044), 0.033, gold, 8)
                    add(
                        [
                            pt(u + du, -0.081, h)
                            for du, h in [(-0.052, -0.06), (0.052, -0.06), (0, -0.171)]
                        ],
                        [(0, 1, 2)],
                        a,
                    )
            if axis:
                continue
            for k in S:

                def hip(v, h=0):
                    return pt(k * (L - v), v, h)

                for dh, rad, c in [(0.105, 0.145, a), (0.249, 0.063, a), (0.203, 0.073, gold)]:
                    path([hip(lim * i / 17, dh) for i in range(18)], rad, c, 9)
                path(
                    [hip(-0.34, 0.63), hip(-0.21, 0.34), hip(0.05, 0.21), hip(0.45, 0.22)], 0.093, a, 9
                )
                for j in range(4 if lower else 6):
                    v = 0.16 + 0.25 * j
                    X, Y, Z = hip(v, 0.34)
                    ball(X, Y, Z, 0.112, 0.097, 0.13, a)
                    ball(X + k * 0.058, Y + sign * 0.071, Z + 0.13, 0.07, 0.07, 0.092, a)
                    tube((X, Y, Z), (X - k * 0.137, Y - sign * 0.136, Z + 0.143), 0.053, a, 6, 0.009)
                X, Y, Z = hip(-0.058, -0.335)
                tube((X, Y, Z), (X, Y, Z - 0.245), 0.009, bronze)
                lathe(X, Y, Z, [(-0.36, 0.088), (-0.33, 0.067), (-0.24, 0.051), (-0.22, 0.009)], bronze)
                tube((X, Y, Z - 0.34), (X, Y, Z - 0.43), 0.007, gold)
    if lower:
        return
    if R > 0.65:
        box(0, 0, H + 0.092, 2 * R + 0.38, 0.38, 0.34, a)
        for zz, rr in [(0, 0.22), (0.268, 0.118)]:
            tube((-R - 0.18, 0, H + zz), (R + 0.18, 0, H + zz), rr, a, 16)
        for i in S:
            for j in range(9):
                t = j / 8
                ball(
                    i * (R + 0.28 * sin(pi * t) - 0.27 * t * t),
                    0,
                    H + 0.23 + t * 0.8,
                    0.255 - 0.17 * t,
                    0.203 - 0.12 * t,
                    0.22 - 0.11 * t,
                    a,
                )
            for z in (0.26, 0.39, 0.52):
                tube((R * i, 0, H + z), ((R - 0.36) * i, 0, H + z + 0.095), 0.067, gold)
    else:
        lathe(
            0,
            0,
            H,
            [
                (-0.1, 0.31),
                (0.12, 0.39),
                (0.22, 0.26),
                (0.3, 0.34),
                (0.36, 0.23),
                (0.57, 0.16),
                (0.66, 0.25),
                (0.87, 0.13),
                (1.32, 0.012),
            ],
            gold,
            24,
        )
        ball(0, 0, H + 0.62, 0.22, 0.22, 0.22, gold)


def railing(x, y, z, length, axis=0, stone=False):
    def P(u, w, v=0):
        return (x + v, y + u, z + w) if axis else (x + u, y + v, z + w)

    def B(u, w, l, h, d, a):
        box(*P(u, w), d if axis else l, l if axis else d, h, a)

    a = limestone if stone else red
    b = limestone if stone else chest
    n = ceil(length / 1.55)
    wid = length / n
    for j in range(n + 1):
        u = -length / 2 + j * wid
        B(u, 0.445, 0.135, 0.89, 0.135, a)
        B(u, 0.8, 0.161, 0.064, 0.161, b)
        lathe(*P(u, 0.88), [(-0.04, 0.08), (0.025, 0.103), (0.127, 0.056), (0.161, 0.006)], b, 9)
        if j == n:
            continue
        for k in range(1, 6):
            B(u + k * wid / 6, 0.43, 0.043, 0.43, 0.047, a)
        for dh in [0.17, 0.29, 0.62, 0.744]:
            B(u + wid / 2, dh, wid, 0.065, 0.092, b if dh > 0.7 else a)


def bracket(P, u):
    for level in range(3):
        h = 2.99 + 0.18 * level
        v = 0.14 + level * 0.179
        B = 0.57 + level * 0.35

        def bar(x, y, z, w, d, h, a):
            beam(P(x - w / 2, y, z), P(x + w / 2, y, z), d, h, a)

        bar(u, v * 0.5, h, 0.178, v + 0.37, 0.125, blue if level != 1 else jade)
        bar(u, v, h + 0.018, B, 0.166, 0.106, jade if level != 1 else blue)
        for k in S:
            bar(u + k * (B * 0.5 - 0.06), v, h + 0.102, 0.192, 0.188, 0.087, red)
            bar(u + k * (B * 0.5 - 0.06), v, h + 0.051, 0.119, 0.164, 0.029, gold)
            beam(P(u + k * 0.095, v, h - 0.035), P(u + k * B * 0.46, v, h + 0.045), 0.146, 0.084, blue)
        bar(u, v + 0.14, h, 0.12, 0.027, 0.071, gold)


def body(l, d, opened, up, detail):
    box(0, 0, 0.105, l + 1.48, d + 1.48, 0.21, chest if up else edge)
    if up:
        for j in S:
            railing(0, j * (d / 2 + 0.61), 0.215, l + 1.28)
            railing(j * (l / 2 + 0.61), 0, 0.215, d + 1.28, 1)
    box(0, 0, 3.485, l + 1.31, d + 1.31, 0.19, chest)
    if not opened:
        box(0, 0, 1.87, l - 1.52, d - 1.52, 3.29, chest)
    for ax in range(2):
        L, D = (d, l) if ax else (l, d)
        n = max(2, round(L / 2.86))
        w = L / n
        for sign in S:

            def P(u, v, h):
                return (sign * (D / 2 + v), u, h) if ax else (u, sign * (D / 2 + v), h)

            def B(u, y, z, l, d, h, a):
                box(*P(u, y, z), d if ax else l, l if ax else d, h, a)

            for h, v, d, H, a in [
                (2.77, 0, 0.29, 0.18, red),
                (2.937, 0, 0.32, 0.18, blue),
                (2.824, 0, 0.344, 0.027, gold),
                (3.53, 0.54, 0.18, 0.13, jade),
                (3.63, 0.63, 0.19, 0.057, gold),
            ]:
                B(0, v, h, L + d + max(0, v * 2), d, H, a)
            for i in range(n + 1):
                u = L * (i / n - 0.5)
                if ax == 0 or 0 < i < n:
                    lathe(
                        *P(u, 0, 0),
                        [
                            (0.185, 0.251),
                            (0.29, 0.251),
                            (0.317, 0.212),
                            (0.364, 0.25),
                            (0.418, 0.217),
                            (0.49, 0.187),
                        ],
                        limestone,
                        16,
                    )
                    lathe(
                        *P(u, 0, 0),
                        [(0.45, 0.174), (0.51, 0.181), (2.59, 0.16), (2.82, 0.198)],
                        red,
                        24,
                    )
                    for z, t, a in [
                        (0.5, 0.046, bronze),
                        (2.55, 0.037, gold),
                        (2.618, 0.086, jade),
                        (2.691, 0.033, gold),
                    ]:
                        tube(P(u, 0, z), P(u, 0, z + t), 0.183, a, 16)
                    B(u, 0, 2.84, 0.415, 0.432, 0.17, red)
                bracket(P, u)
                if i == n:
                    continue
                u += w / 2
                bracket(P, u)
                if not ax and sign < 0 and (opened or i % 2 == 0):
                    lantern(*P(u, 0.43, 2.238), 0.247)
                for j in S:
                    beam(
                        P(u + j * (w / 2 - 0.114), 0, 2.33),
                        P(u + j * (w / 2 - 0.57), 0, 2.74),
                        0.104,
                        0.088,
                        red,
                    )
                    beam(
                        P(u + j * (w / 2 - 0.114), 0, 2.42),
                        P(u + j * (w / 2 - 0.57), 0, 2.806),
                        0.122,
                        0.031,
                        gold,
                    )
                    B(u + j * w * 0.26, 0.177, 2.935, w * 0.286, 0.012, 0.025, gold)
                    for k in range(3):
                        beam(
                            P(u + j * (0.08 + k * 0.075), 0.173, 2.998),
                            P(u + j * (0.18 + k * 0.075), 0.173, 2.863),
                            0.016,
                            0.019,
                            jade,
                        )
                if opened and not ax and sign < 0 and detail:
                    # gilt fret and leaf motifs, painted faces of the tie beams
                    for j in S:
                        for dh in (0.867, 0.997):
                            B(u + j * w * 0.248, 0.172, 2 + dh, w * 0.448, 0.015, 0.009, gold)
                        for dx in (w * 0.095, w * 0.414):
                            for k in S:
                                beam(
                                    P(u + j * dx, 0.177, 2.942 + k * 0.053),
                                    P(u + j * (dx + 0.081), 0.177, 2.94),
                                    0.014,
                                    0.011,
                                    gold,
                                )
                        for k in range(5):
                            dx = w * 0.215 + 0.082 * k
                            beam(
                                P(u + j * dx, 0.178, 2.908),
                                P(u + j * (dx - 0.044), 0.178, 2.965),
                                0.013,
                                0.018,
                                jade,
                            )
                            beam(
                                P(u + j * dx, 0.178, 2.908),
                                P(u + j * (dx + 0.044), 0.178, 2.965),
                                0.013,
                                0.018,
                                jade,
                            )
                        for m in S:
                            beam(
                                P(u + j * 0.091, 0.177, 2.933),
                                P(u, 0.177, 2.93 + m * 0.055),
                                0.015,
                                0.013,
                                gold,
                            )
                        for mh in (2.637, 2.595, 2.564):
                            tube(
                                P(u + j * w / 2, 0, mh),
                                P(u + j * w / 2, 0, mh + 0.009),
                                0.185,
                                gold,
                                24,
                            )
                if opened:
                    continue
                W = w - 0.19
                if i == 0 or i == n - 1:
                    W -= 0.64
                    u += 0.32 if not i else -0.32
                B(u, -0.731, 1.625, W, 0.069, 2.06, paper)
                for z, h, a in [
                    (0.565, 0.69, red),
                    (0.93, 0.093, chest),
                    (2.405, 0.094, red),
                    (2.58, 0.042, gold),
                    (1.024, 0.055, red),
                ]:
                    B(u, -0.67, z, W + 0.059, 0.096, h, a)
                npan = max(2, round(W / 0.52))
                for j in range(npan + 1):
                    B(u - W * 0.5 + W * j / npan, -0.643, 1.43, 0.065, 0.12, 2.41, red)
                    if j == npan:
                        continue
                    center = u - W / 2 + W * (j + 0.5) / npan
                    B(center, -0.613, 0.596, W / npan - 0.121, 0.043, 0.422, chest)
                    B(center, -0.583, 0.596, W / npan - 0.16, 0.036, 0.356, red)
                    for k in range(-1, 2):
                        B(center + k * W / npan * 0.24, -0.66, 1.717, 0.021, 0.056, 1.36, chest)
                    if detail:
                        for h in [1.264, 2.11]:
                            for ii in S:
                                beam(
                                    P(center + ii * W / npan * 0.42, -0.621, h),
                                    P(center, -0.621, h + 0.188),
                                    0.022,
                                    0.024,
                                    red,
                                )
                                beam(
                                    P(center + ii * W / npan * 0.42, -0.621, h),
                                    P(center, -0.621, h - 0.188),
                                    0.022,
                                    0.024,
                                    red,
                                )
                for k in range(1, 8):
                    B(u, -0.656, 1.03 + 0.17 * k, W, 0.046, 0.021, chest)
                if up and not ax and sign < 0 and i == n // 2 and n % 2:
                    B(0, 0.53, 2.95, 1.64, 0.131, 0.68, gold)
                    B(0, 0.606, 2.95, 1.568, 0.062, 0.616, blue)


templates = {}


def instance(key, job, x, y, z, name):
    if key not in templates:
        job()
        templates[key] = flush(name, True)
    return place(templates[key], (x, y, z))


def foot(l, d, z):
    for i in range(ceil((z + 0.4) / 0.34)):
        h = z - 0.26 - 0.34 * i
        box(0, 0, h, l + 2.15, d + 2.15, 0.349, gray)
        for ax in range(2):
            L, D = (d, l) if ax else (l, d)
            n = ceil(L + 2.2)
            for j in range(n + 1):
                a = max(-0.5, (j - 0.51 * (i % 2)) / n - 0.5) * (L + 2.19)
                c = min(0.5, (j + 1 - 0.51 * (i % 2)) / n - 0.5) * (L + 2.19)
                if c - a < 0.03:
                    continue
                for k in S:
                    v = k * (D * 0.5 + 1.067)
                    if ax:
                        box(v, (a + c) / 2, h, 0.069, c - a - 0.014, 0.322, edge)
                    else:
                        box((a + c) / 2, v, h, c - a - 0.014, 0.069, 0.322, edge)
    box(0, 0, z - 0.085, l + 2.45, d + 2.45, 0.186, limestone)
    box(0, 0, z - 0.217, l + 2.29, d + 2.29, 0.097, gray)


def hall(x, y, z, l, d, f=1, a=green, opened=False, detail=True):
    instance(("base", l, d, z), lambda: foot(l, d, z), x, y, 0, "须弥石台")
    for k in range(f):
        h = z + k * 4.37
        instance(
            ("body", l, d, opened, k > 0, detail),
            lambda: body(l, d, opened, k > 0, detail),
            x,
            y,
            h,
            "朱柱 · 雀替 · 隔扇",
        )
        top = k == f - 1
        clay = a if top else green
        instance(
            ("roof", l, d, clay, top, detail),
            lambda: roof(l / 2 + 1.84, d / 2 + 1.84, clay, not top, detail),
            x,
            y,
            h + 3.946,
            "重檐 · 筒瓦与脊饰",
        )


def cluster(o, rad, pal, num, leaf):
    x, y, z = o
    for j in range(num):
        # Individual folded leaves occupy an ellipsoidal volume around each twig
        t = U(0, tau)
        w = U(-1, 1)
        q = U(0, rad) * sqrt(1 - w * w)
        X = x + q * cos(t)
        Y = y + q * sin(t)
        Z = z + rad * w * 0.74
        th = t + U(-1.8, 1.8)
        l = U(0.58, 1.26) * leaf
        v = cos(th) * l
        u = sin(th) * l
        dh = U(-0.88, 0.6) * l
        a = C(pal[1:]) if w > 0 else C(pal[:-1])
        add(
            [
                (X - v, Y - u, Z - dh),
                (X - u * 0.49, Y + v * 0.49, Z + l * 0.159),
                (X + v, Y + u, Z + dh),
                (X + u * 0.49, Y - v * 0.49, Z + l * 0.12),
            ],
            [(0, 1, 2), (0, 2, 3)],
            a,
        )


def make_tree(idx):
    pal = foliage[idx]
    wind = U(-0.8, 0.8)

    def sprout(o, vec, d, n):
        p = o + vec
        tube(o, p, d, bark, 9 if n > 2 else 5, 0.68 * d)
        if n == 0:
            cluster(p, 0.41, pal, 68, 0.091)
            return
        offs = U(0, tau)
        for j in range(3 if n <= 2 else 4):
            th = tau * j / 3.7 + offs
            L = U(0.68, 1.05) * vec.length
            v = vec.normalized() * 0.85 + Vector((cos(th), sin(th), U(-0.43, 0.63)))
            v.normalize()
            sprout(p, v * L * 0.83, d * 0.55, n - 1)

    o = Vector((0, 0, -0.4))
    for i in range(7):
        q = Vector((wind * i * 0.14 + U(-0.12, 0.12), U(-0.17, 0.17), 0.56 * i + 0.24))
        tube(o, q, 0.223 - 0.023 * i, bark, 10, 0.2 - 0.023 * i)
        if i >= 2:
            for k in S:
                angle = i * 2.36 + k * 1.33
                sprout(
                    q,
                    Vector(
                        (cos(angle) * (1.3 - i * 0.099), sin(angle) * (1.3 - i * 0.099), U(0.53, 0.99))
                    ),
                    0.076,
                    3,
                )
        o = q
    return flush("乔木 · " + ["松绿", "金叶", "丹枫", "柳绿", "深绿"][idx], True)


trees = [make_tree(i) for i in (0, 1, 2, 3, 4, 1, 2)]
stamp("trees")


def tree(x, y, z, h, idx):
    q = h / 6
    place(trees[idx], (x, y, z), (q * U(0.8, 1.2), q, q * U(0.83, 1.2)), U(0, tau))


def grass():
    for j in range(170):
        u = U(0, tau)
        h = U(0.12, 0.69)
        x = U(-0.32, 0.32)
        y = U(-0.32, 0.32)
        w = U(0.008, 0.024)
        dx = cos(u)
        dy = sin(u)
        add(
            [
                (
                    x + dx * h * t * t * 0.84 + dy * k * w * (1 - t),
                    y + dy * h * t * t * 0.84 - dx * k * w * (1 - t),
                    t * h,
                )
                for t in (0, 0.58, 1)
                for k in S
            ],
            [(0, 1, 3, 2), (2, 3, 5)],
            C(foliage[3]),
        )
    return flush("水草", True)


reed = grass()
bushes = []
for pal in (foliage[0], foliage[3], foliage[2]):
    for j in range(13):
        v = (U(-0.45, 0.45), U(-0.45, 0.45), U(0.24, 0.53))
        tube((0, 0, 0), v, 0.01, bark, 5)
        cluster(v, 0.32, pal, 123, 0.08)
    bushes.append(flush("灌丛", True))


def shrub(x, y, z, h):
    place(C(bushes[:2] if U(0, 1) < 0.84 else bushes), (x, y, z), (h, h, h), U(0, tau))


def land(x, y, l, d, N):
    for k in (1, 0.84):
        ball(x, y, -0.78, l * k, d * k, 1.83 / k, ground, 0.05, True)
    for j in range(N):
        a = j * tau / N
        X = x + cos(a) * l * 0.91
        Y = y + sin(a) * d * 0.91
        q = U(0.32, 1.18)
        ball(X, Y, 0.17, q * 1.6, q, q * U(0.64, 1.37), rock, 0.24, True)
        ball(X + U(-0.46, 0.46), Y + U(-0.71, 0.71), 0.1, q * 0.68, q * 0.48, q * 0.81, rock, 0.32)
        if q < 0.87:
            shrub(X, Y, 0.32, U(0.51, 1.46))
        for k in range(3):
            place(reed, (X + U(-1, 1), Y + U(-0.9, 0.9), 0.08), (q, q, q), a + k)
        if abs(cos(a)) > 0.61 and j % 3 == 0:
            shrub(x + 0.91 * (X - x), y + 0.89 * (Y - y), 0.68, U(1, 2))
    flush("叠石 · 岛岸")


def bridge(k):
    # stone arch & radial joints
    def P(u, v, h):
        return (k * (16.28 + u), 3 + v, h)

    def z(u):
        return 1.05 + 1.03 * (1 - min(1, abs(u) / 5.6) ** 2)

    def under(u):
        return -1.36 + 2.98 * sqrt(max(0, 1 - (u / 4.24) ** 2))

    for j in range(44):
        u = -5.6 + 11.2 * j / 44
        v = u + 11.2 / 44
        add(
            [
                P(i, y, h)
                for f in (0, 1)
                for y in (-1.05, 1.05)
                for i in (u, v)
                for h in [z(i) - 0.16 if f else under(i)]
            ],
            cube,
            edge,
        )
        beam(P(u, 0, z(u) - 0.073), P(v, 0, z(v) - 0.073), 2.36, 0.172, limestone)
    for sign in S:
        for j in range(27):
            t = pi * j / 27 + 0.002
            add(
                [
                    P(r * cos(a), sign * y, -1.36 + (r - 1.26) * sin(a))
                    for r in (4.22, 4.51)
                    for y in (1.04, 1.139)
                    for a in (t, t + pi / 27 - 0.005)
                ],
                cube,
                limestone,
            )
        for j in range(15):
            u = -5.6 + j * 0.8
            v = u + 0.8
            y = sign * 1.067
            lathe(
                *P(u, y, z(u)),
                [
                    (0, 0.117),
                    (0.064, 0.124),
                    (0.106, 0.086),
                    (0.72, 0.083),
                    (0.75, 0.11),
                    (0.8, 0.11),
                    (0.846, 0.068),
                    (0.92, 0.093),
                    (1.04, 0.019),
                ],
                limestone,
                8,
            )
            if j < 14:
                for h in [0.12, 0.51, 0.721]:
                    beam(P(u, y, z(u) + h), P(v, y, z(v) + h), 0.108, 0.107, limestone)
                for m in (1, 2, 3):
                    t = u + m * 0.2
                    tube(P(t, y, z(t) + 0.15), P(t, y, z(t) + 0.51), 0.045, limestone)
    flush("白石拱桥")


def shore():
    for i in range(-5, 6):
        x = 17 + i * 7
        for k in range(6):
            for j in range(6):
                box(x + j * 1.165 - 2.913, 46.43, 0.148 + k * 0.245, 1.159, 6, 0.24, edge)
        box(x, 46, 1.54, 7, 5.48, 0.16, limestone)
        if abs(i) >= 3:
            railing(x, 43.39, 1.62, 6.99, 0, True)
    for j in range(28):
        x = C((U(5.1, 12.4), U(22, 30)))
        y = U(38.1, 39.12)
        ball(x, y, 0.16, U(0.48, 1.42), 0.86, U(0.34, 1), rock, 0.29, True)
        shrub(x, y, 0.45, U(0.5, 1.48))
        place(reed, (x, y - 0.75, 0.19))
    for j in range(14):
        box(17, 36.46 - j * 0.383, 1.64 - j * 0.122, 5.23, 0.395, 0.182, limestone)
    for k in S:
        beam((17 + k * 2.77, 36.44, 1.68), (17 + k * 2.77, 31.13, -0.055), 0.343, 0.288, limestone)
    flush("码头 · 白石御阶")


def far():
    for j in range(4):
        pts = []
        faces = []
        n = 1470
        for i in range(n + 1):
            a = i * tau / n
            H = (6 + j * 7.12) * (
                1
                + 0.235 * cos(7 * a + j * 3)
                + 0.25 * sin(12 * a - j)
                + 0.1 * sin(a * 29)
                + U(-0.012, 0.013)
                + 0.027 * sin(a * 103)
                + 0.038 * sin(a * 43)
            )
            for m in range(11):
                R = 99 + j * 39.6 + m * 3.56 + U(-0.24, 0.24) + sin(a * 41 + m * 0.21) * 2.84
                pts.append((R * cos(a), R * sin(a), -2 + H * (m / 10) ** 0.62 + U(-0.22, 0.29)))
                z = 11 * i + m
                if i and m:
                    faces.append((z - 12, z - 1, z, z - 11))
        add(pts, faces, material("远岫", ["293726", "2a3a3e", "425463", "5b6b7b"][j], 0.96), True)
        flush("云山")
    for j in range(260):
        t = U(-0.42, pi + 0.4)
        d = U(87, 106)
        tree(d * cos(t), d * sin(t), -0.3, U(5, 13), C([0, 3, 4, 0, 4, 4, 5]))


def lake():
    water = material("福海 · 风纹", "092b27", 0.069, 0.32)
    t = water.node_tree
    q = shader(water)
    q.inputs["IOR"].default_value = 1.333
    texture = node(t, "TexCoord")
    prev = None
    for scale, stretch, strength, dist, speed in [
        (1.6, (0.49, 1.4, 1), 0.36, 0.026, 0.165),
        (7, (0.34, 1.03, 1), 0.25, 0.006, 0.26),
    ]:
        ma = node(t, "VectorMath")
        ma.operation = "MULTIPLY"
        ma.inputs[1].default_value = stretch
        link(t, texture, "Object", ma, 0)
        nn = node(t, "TexNoise", Scale=scale, Detail=2.1, Roughness=0.58)
        nn.noise_dimensions = "4D"
        for f in (1, 480):
            nn.inputs["W"].default_value = f / 24 * speed
            nn.inputs["W"].keyframe_insert(data_path="default_value", frame=f)
        link(t, ma, 0, nn, 0)
        bump = node(t, "Bump", Strength=strength, Distance=dist)
        link(t, nn, 0, bump, "Height")
        if prev:
            link(t, prev, 0, bump, "Normal")
        prev = bump
    link(t, bump, 0, q, "Normal")
    add([(-500, -500, 0), (500, -500, 0), (500, 500, 0), (-500, 500, 0)], [(0, 1, 2, 3)], water)
    flush("福海 · 微澜")


def lotus(x, y, count):
    for i in range(count):
        X = x + U(-3.2, 3.2)
        Y = y + U(-1.53, 1.53)
        rad = U(0.084, 0.228)
        z = U(0.01, 0.062)
        t = U(0, tau)
        a = C(foliage[4])
        for j in range(17):

            def p(k):
                return (
                    X + rad * cos(t + k * tau / 18),
                    Y + rad * sin(t + k * tau / 18),
                    z + 0.014 * sin(k * 4) + 0.014 * cos(k),
                )

            add([(X, Y, z - 0.013), p(j), p(j + 1)], [(0, 1, 2)], a)
        if i % 10 == 0:
            tube((X, Y, 0), (X + 0.05, Y, 0.32), 0.007, a, 5)
            tube((X + 0.05, Y, 0.32), (X + 0.062, Y, 0.4), 0.022, moss, 8, 0.058)
    flush("残荷")


def light(xyz, to, size, watts, c=(1, 0.59, 0.28), name="檐间反光"):
    a = b.data.lights.new(name, "AREA")
    a.color = c
    a.shape = "DISK"
    a.size = size
    obj = place(a, xyz)
    obj.rotation_euler = (Vector(to) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
    for f, p in zip((1, 245, 385, 460), watts):
        a.energy = p
        a.keyframe_insert(data_path="energy", frame=f)


def glow():
    t = silk.node_tree
    q = shader(silk)
    fres = node(t, "LayerWeight", Blend=0.31)
    c = ramp(t, fres, [(0, "ffad3b"), (0.28, "ed6619"), (0.72, "940b02"), (1, "5a0400")], "Facing")
    tex = node(t, "TexCoord")
    st = node(t, "VectorMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = (0.4, 0.4, 8)
    link(t, tex, "Object", st, 0)
    n = node(t, "TexNoise", Scale=20, Detail=3)
    link(t, st, 0, n, 0)
    g = node(t, "MixRGB")
    g.blend_type = "MULTIPLY"
    g.inputs[0].default_value = 0.74
    link(t, c, 0, g, 1)
    link(t, n, 0, g, 2)
    link(t, g, 0, q, "Emission Color")
    t = paper.node_tree
    q = shader(paper)
    tex = node(t, "TexCoord")
    n = node(t, "TexNoise", Scale=0.67, Detail=3)
    link(t, tex, "Object", n, 0)
    cr = ramp(t, n, [(0.15, "af400c"), (0.55, "ffb354"), (0.95, "ffd582")])
    link(t, cr, 0, q, "Emission Color")
    light((-5, -19, 7), (0, -3, 3), 13, [560, 530, 390, 177], (0.82, 0.87, 1), "湖光")
    light((4, -13, 2), (0, -10, 4), 3, [50, 90, 132, 96])
    light((-7, -11.75, 4), (-2, -10, 3.8), 2.5, [15, 52, 64, 60])
    light((14, 32, 12), (17, 50, 7), 20, [800, 1300, 1500, 900], (0.99, 0.81, 0.56))
    for x, y, z in [(0, -10, 2.65), (-26, 2, 3), (26, 2, 3), (17, 37, 3), (8, 41, 3), (26, 41, 3)]:
        light(
            (x, y - 0.22, z + 0.75),
            (x, y + 0.3, z - 2),
            2,
            [10, 18, 64, 117],
            (1, 0.337, 0.083),
            "灯下暖光",
        )
    for x in (-26, 0, 26):
        light((x - 2, -5, 11), (x, 2, 9), 5, [25, 65, 120, 200], (0.49, 0.685, 1), "天光")


def sky():
    glow()
    s.world = b.data.worlds.new("薄暮")
    s.world.use_nodes = True
    t = s.world.node_tree
    bg = next(n for n in t.nodes if n.type == "BACKGROUND")
    sky = node(t, "TexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = False
    sky.aerosol_density = 1.6
    sky.sun_rotation = -0.88
    tex = node(t, "TexCoord")
    st = node(t, "VectorMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = (2, 2, 7)
    link(t, tex, "Generated", st, 0)
    noise = node(t, "TexNoise", Scale=2.3, Detail=6.7, Roughness=0.59, Distortion=0.37)
    link(t, st, 0, noise, 0)
    grey = ramp(t, noise, [(0.34, (1, 1, 1, 1)), (0.66, (0.43, 0.46, 0.51, 1))])
    mult = node(t, "MixRGB")
    mult.blend_type = "MULTIPLY"
    mult.inputs[0].default_value = 0.86
    link(t, sky, 0, mult, 1)
    link(t, grey, 0, mult, 2)
    tint = node(t, "MixRGB")
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1
    link(t, mult, 0, tint, 1)
    link(t, tint, 0, bg, 0)
    sun = b.data.lights.new("夕照", "SUN")
    sun.angle = radians(2.25)
    o = place(sun, (70, 60, 23))
    s.view_layers[0].use_pass_mist = True
    mist = s.world.mist_settings
    mist.start = 4
    mist.depth = 424
    mist.falloff = "LINEAR"
    tree = b.data.node_groups.new("空气透视", "CompositorNodeTree")
    s.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layer = tree.nodes.new("CompositorNodeRLayers")
    fog = ramp(
        tree,
        layer,
        [
            (0, (0, 0, 0, 1)),
            (0.25, (0.217, 0.217, 0.217, 1)),
            (0.68, (0.704, 0.704, 0.704, 1)),
            (0.975, (0.792, 0.792, 0.792, 1)),
            (1, (0.55, 0.55, 0.55, 1)),
        ],
        "Mist",
    )
    mix = node(tree, "Mix")
    mix.data_type = "RGBA"
    link(tree, fog, 0, mix, 0)
    link(tree, layer, 0, mix, 6)
    out = tree.nodes.new("NodeGroupOutput")
    link(tree, mix, 2, out, 0)
    for i, n in enumerate([layer, fog, mix, out]):
        n.location = (i * 320, 0)

    def key(o, path, x):
        setattr(o, path, x)
        o.keyframe_insert(data_path=path, frame=f)

    for f, theta, power, ambient, tcolor, fc, pw, ld in [
        (1, 19, 8.9, 0.165, (0.78, 0.92, 1), (0.52, 0.49, 0.425), 0.26, 2.34),
        (194, 15, 7.4, 0.163, (0.75, 0.87, 1), (0.59, 0.445, 0.33), 0.54, 3.25),
        (306, 11, 6.2, 0.134, (0.66, 0.79, 1), (0.56, 0.365, 0.232), 0.997, 4.15),
        (385, 8, 3.54, 0.117, (0.51, 0.65, 1), (0.42, 0.334, 0.29), 1.67, 5.2),
        (460, 8, 1.12, 0.107, (0.25, 0.51, 1), (0.079, 0.133, 0.214), 2.75, 6.32),
    ]:
        key(sky, "sun_elevation", radians(theta))
        key(bg.inputs[1], "default_value", ambient)
        key(tint.inputs[2], "default_value", (*tcolor, 1))
        key(sun, "energy", power)
        key(
            sun,
            "color",
            (1, 0.455 + theta * 0.012, 0.156 + theta * 0.012) if f < 460 else (0.33, 0.59, 1),
        )
        key(
            o,
            "rotation_euler",
            Vector((-0.89, 0.42, -tan(radians(theta)))).to_track_quat("-Z", "Y").to_euler(),
        )
        key(mix.inputs[7], "default_value", (*fc, 1))
        for a, e in [(paper, pw), (silk, ld), (silklight, ld * 1.8)]:
            key(shader(a).inputs["Emission Strength"], "default_value", e)


def plaque(x, y, z, label):
    if not os.getenv("QIANLONG_FONT"):
        return
    font = b.data.fonts.load(os.environ["QIANLONG_FONT"])
    cv = b.data.curves.new("金字", "FONT")
    cv.body = label[::-1]
    cv.align_x = "CENTER"
    cv.align_y = "CENTER"
    cv.font = font
    cv.size = 0.341
    cv.extrude = 0.012
    cv.bevel_depth = 0.002
    cv.materials.append(gold)
    obj = place(cv, (x, y, z))
    obj.rotation_euler.x = pi * 0.5


def setup():
    group("01  烟波远山")
    lake()
    far()
    group("02  蓬岛瑶台")
    land(0, 1, 14, 10, 81)
    for k in S:
        land(k * 26, 5, 7.7, 7, 54)
        hall(26 * k, 5, 1.24, 5.4, 5.4, 2, green, True)
        hall(8.9 * k, -0.67, 1.36, 3.65, 3.65, 1, slate, True)
        bridge(k)
        for j, (x, y, H, col) in enumerate(
            [
                (12.06, -3.44, 7.2, 1),
                (6.37, -5.16, 4.1, 2),
                (10.8, 5.62, 7.8, 0),
                (7, 7.83, 9.3, 1),
                (22.1, 1, 4.2, 2),
                (30.6, 1.41, 6.9, 5),
                (28.8, 8, 9, 0),
                (21.9, 7.4, 8.6, 3),
                (30.8, 6.2, 6, 2),
                (24, 10, 7.4, 1),
            ]
        ):
            tree(k * x, y, 0.6, H + U(-0.9, 0.88), col)
        lotus(13 * k, -6, 51)
        lotus(k * 33, -2.6, 46)
    hall(0, 1.32, 1.67, 13, 7, 2, amber)
    plaque(0, 1.32 - 3.5 - 0.66, 1.67 + 4.37 + 2.95, "蓬岛瑶台")
    hall(0, -8, 1.21, 6.43, 4, 1, green, True)
    for k in S:
        railing(k * 3.88, -8, 1.492, 5.24, 1, True)
        railing(k * 2.896, -10.886, 1.424, 1.89, 0, True)
    for i in range(11):
        box(0, -11.17 - i * 0.287, 1.353 - i * 0.125, 3.72, 0.308, 0.158, edge)
        box(0, -11.17 - i * 0.287, 1.412 - i * 0.125, 3.742, 0.349, 0.047, limestone)
    for k in S:
        beam((k * 1.973, -11.045, 1.412), (k * 1.973, -14.211, 0.012), 0.238, 0.263, limestone)
        for j in (0, 10):
            lathe(
                k * 1.976,
                -11.21 - j * 0.285,
                1.424 - j * 0.125,
                [(0, 0.137), (0.1, 0.115), (0.52, 0.083), (0.57, 0.122), (0.69, 0.078), (0.759, 0.004)],
                limestone,
                9,
            )
    flush("水榭 · 踏跺")
    stamp("蓬岛")
    group("03  方壶胜境")
    land(17, 66, 43, 21, 188)
    shore()
    for j in range(3):
        for i in (-1, 0, 1):
            X = 17 + i * (18.7 + j * 1.52)
            Y = 51 + j * 12.73
            Z = 1.83 + j * 1.272
            hall(
                X,
                Y,
                Z,
                10 if i else 15,
                6,
                1 + int(j > 0) if i else (2 + int(j == 2)),
                green if i else amber,
                False,
                j == 0,
            )
            if not i:
                plaque(
                    X,
                    Y - 3 - 0.66,
                    Z + 4.37 + 2.95,
                    "方壶胜境" if j == 0 else ["", "宜春殿", "琼华楼"][j],
                )
    for k in S:
        hall(17 + k * 31, 54.35, 1.77, 6, 6, 2, green, False, False)
        hall(17 + k * 11.5, 42.8, 1.45, 12.15, 3, 1, slate, True)
        for j in range(28):
            x = U(20.8, 36)
            y = U(46, 66)
            if abs(x - 31) < 5 and abs(y - 54) < 6:
                continue
            tree(17 + k * x, y, 0.43, U(4, 10), C([0, 1, 2, 4]))
        for i in range(4):
            tree(17 + k * U(8.92, 10.1), U(47.68, 53), 1.15, U(3.3, 6), C([0, 1, 2]))
    hall(17, 40, 1.48, 6.6, 5, 1, green, True)
    sky()
    stamp("方壶")


def cameras():
    group("04  分镜")
    cam = b.data.cameras.new("变焦电影镜头")
    cam.clip_end = 1000
    obj = s.camera = place(cam)
    dof = cam.dof
    dof.use_dof = True
    dof.aperture_blades = 9
    shots = [
        ("水上蓬莱", (-15, -52, 1.29), (-3, -44, 2.78), (0, 1, 5.34), (0, 1, 5.3), 29, 3.5),
        ("虹桥秋色", (25, -17, 1.26), (17.2, -15, 1.85), (15.9, 3, 2.34), (16.43, 3, 2.52), 37, 2.8),
        (
            "檐下灯影",
            (-6.3, -16.1, 2.62),
            (-3.24, -16.34, 2.87),
            (-1.91, -10.43, 3.85),
            (-0.52, -10.43, 3.91),
            42,
            1.18,
        ),
        ("万瓦斜阳", (-9, 24, 10.4), (6, 25, 18.86), (13, 54, 11.53), (17, 56, 10.83), 29, 3.6),
        ("福海暮色", (-12, -58, 12), (-27, -74, 25), (1, 7, 5.5), (1, 14, 6.4), 31, 4),
    ]
    for j, (name, a, bp, c, d, lens, stop) in enumerate(shots):
        s.timeline_markers.new(name, frame=j * 96 + 1)
        for i in range(96):
            f = j * 96 + i + 1
            t = i / 95
            u = t - 0.04 * sin(tau * t)
            obj.location = Vector(a).lerp(Vector(bp), u)
            vec = Vector(c).lerp(Vector(d), u) - obj.location
            obj.rotation_euler = vec.to_track_quat("-Z", "Y").to_euler()
            cam.lens = lens
            dof.focus_distance = vec.length
            dof.aperture_fstop = stop
            for o, key in [
                (obj, "location"),
                (obj, "rotation_euler"),
                (cam, "lens"),
                (dof, "focus_distance"),
                (dof, "aperture_fstop"),
            ]:
                o.keyframe_insert(data_path=key, frame=f)
    s.frame_end = 480
    s.frame_set(48)


def node_layout():
    for nt in [m.node_tree for m in b.data.materials if m.node_tree] + [s.world.node_tree]:
        pos = {}

        def walk(n, d):
            if pos.get(n, -1) >= d:
                return
            pos[n] = d
            for socket in n.inputs:
                for edge in socket.links:
                    walk(edge.from_node, d + 1)

        for n in nt.nodes:
            if n.type.startswith("OUTPUT"):
                walk(n, 0)
        y = {}
        for n, d in pos.items():
            n.location = (380 - 320 * d, y.get(d, 240))
            y[d] = n.location.y - 508
    for sc in b.data.screens:
        for area in sc.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_perspective = "CAMERA"
                space.overlay.show_overlays = False
                space.shading.color_type = "MATERIAL"
                space.clip_end = 1000


setup()
cameras()
node_layout()
stamp("Complete")
print("Unique mesh faces", sum(len(m.polygons) for m in b.data.meshes), flush=True)
s.render.filepath = "//底片/"
if "save" in sys.argv:
    b.ops.wm.save_as_mainfile(
        filepath=os.path.abspath("Fuhai.blend"), compress=True, relative_remap=False
    )
