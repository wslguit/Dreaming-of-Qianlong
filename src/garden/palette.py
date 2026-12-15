import bpy as b, bmesh, random as r, os, sys, math, time, itertools
from mathutils import Vector
from math import *
from pathlib import Path
import numpy as np

r.seed(381)
U = r.uniform
C = r.choice
S = (-1, 1)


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
