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
