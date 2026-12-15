"""Shot-specific refinements for the native 4K stage. Never overwrite the source."""

from pathlib import Path
import bpy as b, os, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
here = root.parent
assert Path(b.data.filepath) == root / "Details.blend"
os.chdir(here)
exec(compile((here / "layout.py").read_text("utf8"), "layout.py", "exec"), globals())
from math import sin, cos, pi, tau, sqrt
import numpy as np
import random as rnd

rnd.seed(7021)
r.seed(7021)
s.frame_set(1)


def n(t, kind):
    return t.nodes.new("ShaderNode" + kind)


def wire(t, src, sock):
    if isinstance(src, (float, int, tuple)):
        sock.default_value = src
    else:
        t.links.new(src, sock)


def op(t, oper, x, y=0):
    a = n(t, "Math")
    a.operation = oper
    wire(t, x, a.inputs[0])
    wire(t, y, a.inputs[1])
    return a.outputs[0]


def limit(t, v):
    return op(t, "MINIMUM", 1.0, op(t, "MAXIMUM", 0.0, v))


def field(t, vec, freq, detail=3, rough=0.57):
    size = n(t, "VectorMath")
    size.operation = "MULTIPLY"
    wire(t, vec, size.inputs[0])
    size.inputs[1].default_value = freq
    a = n(t, "TexNoise")
    a.inputs["Scale"].default_value = 1.0
    a.inputs["Detail"].default_value = detail
    a.inputs["Roughness"].default_value = rough
    wire(t, size.outputs[0], a.inputs[0])
    return a.outputs["Fac"]


def tint1(t, socket, rgb, weight, mode="MULTIPLY"):
    a = n(t, "MixRGB")
    a.blend_type = mode
    if socket.is_linked:
        t.links.new(socket.links[0].from_socket, a.inputs[1])
    else:
        a.inputs[1].default_value = socket.default_value
    wire(t, rgb, a.inputs[2])
    wire(t, weight, a.inputs[0])
    wire(t, a.outputs[0], socket)


def ramp1(t, x, lo, hi):
    v = n(t, "MapRange")
    wire(t, x, v.inputs[0])
    v.inputs[1].default_value = lo
    v.inputs[2].default_value = hi
    return v.outputs[0]


def scale1(t, socket, k):
    old = socket.links[0].from_socket if socket.is_linked else socket.default_value
    wire(t, op(t, "MULTIPLY", old, k), socket)


# Real glass: vary the reflection direction, thickness, and deposit only a few marks per pane.
for index, m in enumerate(
    sorted([m for m in ma if m.name.startswith("西窗 · 银灰")], key=lambda v: v.name)
):
    t = m.node_tree
    q = shader(m)
    xyz = n(t, "NewGeometry").outputs[0]
    ripple = field(t, xyz, (4.7, 4.4, 3.1), 2.7)
    streak = field(t, xyz, (35.0, 41.0, 3.5), 3.6)
    spot = ramp1(t, streak, 0.53, 0.74)
    tint1(t, q.inputs["Base Color"], (0.43, 0.47, 0.438, 1), op(t, "MULTIPLY", spot, 0.44))
    q.inputs["Emission Strength"].default_value = [
        0.022,
        0.048,
        0.027,
        0.068,
        0.016,
        0.032,
        0.079,
        0.042,
        0.036,
    ][index % 9]
    q.inputs["Roughness"].default_value = [0.144, 0.190, 0.172, 0.211, 0.128][index % 5]
    q.inputs["Coat Roughness"].default_value = 0.128
    bn = n(t, "Bump")
    bn.inputs["Strength"].default_value = 0.41
    bn.inputs["Distance"].default_value = 0.013
    wire(t, ripple, bn.inputs["Height"])
    wire(t, bn.outputs[0], q.inputs["Normal"])
    wire(t, bn.outputs[0], q.inputs["Coat Normal"])
# Restrained damp texture and mineral deposits close to the moving waterline.
for m in ma:
    if not m.name.startswith(
        ("海晏堂 · 精錾", "海晏堂 · 石色", "汉白玉", "青白石 · 风化", "石墙", "窗洞 · 背阴")
    ):
        continue
    t = m.node_tree
    q = shader(m)
    xyz = n(t, "NewGeometry").outputs[0]
    se = n(t, "SeparateXYZ")
    wire(t, xyz, se.inputs[0])
    x, y, z = se.outputs
    coarse = field(t, xyz, (3.0, 3.0, 6.5), 4.7)
    local = op(t, "MULTIPLY", ramp1(t, x, 250, 254), ramp1(t, x, 272, 268))
    local = op(t, "MULTIPLY", local, ramp1(t, op(t, "ABSOLUTE", op(t, "ADD", y, 260)), 13.0, 9.0))
    height = op(t, "ADD", z, op(t, "MULTIPLY", coarse, 0.119))
    edge = op(t, "MULTIPLY", local, ramp1(t, height, 0.608, 0.384))
    mixed = op(t, "MULTIPLY", edge, op(t, "ADD", 0.26, op(t, "MULTIPLY", coarse, 0.88)))
    tint1(t, q.inputs["Base Color"], (0.25, 0.396, 0.288, 1), mixed)
    scale1(t, q.inputs["Roughness"], op(t, "SUBTRACT", 1.0, op(t, "MULTIPLY", 0.50, edge)))
group("72 · 水法 · 雕铜")
# Evaluate the actual casting to seat water beads against the sculpted bronze, along its local normals.
s.frame_set(193)
o = b.data.objects["龙首 · 整体铜铸"]
dep = b.context.evaluated_depsgraph_get()
ev = o.evaluated_get(dep)
mesh = ev.to_mesh()
tree = BVHTree.FromPolygons([p.co for p in mesh.vertices], [list(p.vertices) for p in mesh.polygons])
film = material("新雨 · 凝露", "ebf1ed", 0.052)
q = shader(film)
q.inputs["Transmission Weight"].default_value = 0.97
q.inputs["IOR"].default_value = 1.333
positions = []
for k in range(680):
    start = Vector((U(-0.29, 0.29), U(-0.51, 0.15), 2.0))
    p0, no, fi, dist = tree.ray_cast(start, Vector((0, 0, -1)))
    if p0 is None or no.z < 0.39 or p0.z < 1.268:
        continue
    rad = U(0.0008, 0.0036) * (1.32 if k % 11 == 0 else 1)
    if any((p0 - g).length < rad + rs + 0.001 for g, rs in positions):
        continue
    positions.append((p0, rad))
    if len(positions) > 159:
        break
    pos = p0 + no * rad * 0.23
    rot = Vector((0, 0, 1)).rotation_difference(no)
    vs, fs = ico2
    add([pos + rot @ Vector((i * rad, j * rad, l * rad * 0.79)) for i, j, l in vs], fs, film, True)
ev.to_mesh_clear()
if positions:
    ob = flush("雨珠 · 铜额")
    ob.parent = o
# Capillary breakup on real, animated water meshes. The jet contracts before it begins to aerate.
strand = next(x for x in s.objects if x.name.startswith("十二道水法"))
u = np.linspace(0, 1, 124)[None, :, None, None]
individual = np.arange(12)[:, None, None, None]
for j, sk in enumerate(strand.data.shape_keys.key_blocks):
    vs = np.empty(len(sk.data) * 3, dtype="f")
    sk.data.foreach_get("co", vs)
    vv = vs.reshape(12, 124, 12, 3)
    center = vv.mean(axis=2, keepdims=True)
    ph = tau * max(0, j - 1) / 9
    sep = (
        0.84
        - 0.23 * u
        + 0.065 * np.sin(128 * u + individual - ph * 2)
        + 0.13 * u * np.sin(86 * u - ph + individual)
    )
    waves = np.concatenate(
        [
            np.sin(29 * u + individual - 2 * ph),
            np.cos(36 * u + individual - ph),
            np.sin(86 * u + individual - ph * 3),
        ],
        axis=-1,
    )
    updated = center + (vv - center) * sep + waves * (0.0015 + 0.004 * u) * np.minimum(1, 19 * u)
    sk.data.foreach_set("co", np.asarray(updated, dtype="f").ravel())
    if j == 0:
        strand.data.vertices.foreach_set("co", np.asarray(updated, dtype="f").ravel())
        paths = center[:, :, 0, :].copy()
q = shader(ma["水花"])
q.inputs["IOR"].default_value = 1.333
q.inputs["Roughness"].default_value = 0.066
q.inputs["Transmission Weight"].default_value = 0.937
q.inputs["Coat Weight"].default_value = 0.29
# Animated satellite droplets over the streams, with a progressive spread and a short ballistic return.
rng = np.random.default_rng(4811)
N = 1488
idx = np.arange(N) % 12
arrival = rng.random(N)
startu = rng.uniform(0.015, 0.55, N)
distance = rng.uniform(0.012, 0.085, N)
angle = rng.random(N) * tau
speed = rng.uniform(0.71, 1.28, N)
R = rng.uniform(0.0011, 0.0059, N)
basis = np.array(ico2[0])
faces = [tuple(k * len(basis) + v for v in face) for k in range(N) for face in ico2[1]]


def flurry(tick):
    frac = (arrival + tick / 23) % 1
    u1 = startu + (1.0 - startu) * frac
    seg = u1 * 122.99
    lo = seg.astype(int)
    a = paths[idx, lo, :]
    b1 = paths[idx, lo + 1, :]
    centroid = a + (b1 - a) * (seg % 1)[:, None]
    lateral = np.stack([np.cos(angle), np.sin(angle), 0.5 * np.cos(2 * angle)], axis=-1)
    centroid += lateral * (0.012 + distance * frac * speed)[:, None]
    centroid[:, 2] -= 0.049 * frac**2
    radius = np.minimum(1, np.minimum(frac, 1 - frac) * 12) * R
    return centroid[:, None, :] + basis[None, :, :] * radius[:, None, None] * np.array(
        [1.12, 1.0, 1.37]
    )


add(flurry(0).reshape(-1, 3), faces, ma["泉沫 · 透水"], True)
beads = flush("雨霁 · 离束飞沫")
beads.shape_key_add(name="水珠")
for j in range(23):
    key = beads.shape_key_add(name="行水 %02d" % j)
    key.data.foreach_set("co", flurry(j).astype("f").ravel())
    for frame in range(j - 23, 435, 23):
        for dt, val in [(-1, 0), (0, 1), (1, 0)]:
            mark(key, "value", frame + dt, val)
# Celadon glaze, layered underglaze filigree, and localized patina near the censer lid.
s.frame_set(555)
m = ma["天青小开片"]
t = m.node_tree
q = shader(m)
xyz = n(t, "NewGeometry").outputs[0]
geo = n(t, "SeparateXYZ")
wire(t, xyz, geo.inputs[0])
x, y, z = geo.outputs


def minus(x, y):
    return op(t, "SUBTRACT", x, y)


def mult(x, y):
    return op(t, "MULTIPLY", x, y)


def plus(x, y):
    return op(t, "ADD", x, y)


def absn(x):
    return op(t, "ABSOLUTE", x)


def stroke(co, width, soft):
    return ramp1(t, absn(co), width + soft, width)


dx = minus(x, 1299.818)
dy = minus(y, 1.078)
theta = op(t, "ARCTAN2", dy, dx)
ring = mult(ramp1(t, absn(dx), 0.076, 0.067), ramp1(t, absn(dy), 0.079, 0.064))
leaf = mult(0.5, plus(1.0, op(t, "COSINE", mult(theta, 22))))
peak = mult(0.0097, op(t, "POWER", leaf, 0.64))
h = minus(z, 2.290)
lines = plus(
    stroke(minus(h, peak), 0.00028, 0.00036), stroke(plus(h, mult(peak, 0.66)), 0.00021, 0.00029)
)
dots = mult(stroke(minus(h, 0.00095), 0.0006, 0.00082), ramp1(t, leaf, 0.923, 0.985))
weight = mult(ring, limit(t, plus(lines, dots)))
tint1(t, q.inputs["Base Color"], (0.085, 0.261, 0.189, 1), mult(weight, 0.79))
grain = field(t, xyz, (813.0, 810.0, 614.0), 2.2)
bn = n(t, "Bump")
bn.inputs["Strength"].default_value = 0.083
bn.inputs["Distance"].default_value = 0.000079
wire(t, grain, bn.inputs["Height"])
if q.inputs["Normal"].is_linked:
    wire(t, q.inputs["Normal"].links[0].from_socket, bn.inputs["Normal"])
wire(t, bn.outputs[0], q.inputs["Normal"])
for m in ma:
    if not m.name.startswith(("包浆铜.002", "包浆铜.003", "铜鎏金.003", "铜鎏金.002")):
        continue
    t = m.node_tree
    q = shader(m)
    xyz = n(t, "NewGeometry").outputs[0]
    vary = field(t, xyz, (71.0, 75.0, 89.0), 4.0, 0.66)
    fine = field(t, xyz, (378.0, 368.0, 216.0), 3.3)
    tint1(
        t,
        q.inputs["Base Color"],
        (0.37, 0.309, 0.209, 1),
        op(t, "MULTIPLY", 0.57, ramp1(t, vary, 0.382, 0.646)),
    )
    tint1(
        t,
        q.inputs["Base Color"],
        (0.192, 0.422, 0.313, 1),
        op(t, "MULTIPLY", 0.39, ramp1(t, fine, 0.607, 0.794)),
    )
    bn = n(t, "Bump")
    bn.inputs["Strength"].default_value = 0.21
    bn.inputs["Distance"].default_value = 0.00024
    wire(t, fine, bn.inputs["Height"])
    wire(t, bn.outputs[0], q.inputs["Normal"])
# The aerial passes low over the western water, keeping the island inside the frame on both cuts.
cam = next(o for o in s.objects if o.type == "CAMERA" and o.name.startswith("08 "))
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.data.lens = 54
cam.data.dof.aperture_fstop = 6.3
prev = None
for k in range(13):
    f = round(937 + 143 * k / 12)
    u = k / 12
    t0 = 0.78 * u + 0.22 * u**2 * (3 - 2 * u)
    P = Vector((305.4 + 22.4 * t0, -805.3 + 24.1 * t0, 69.1 - 13.9 * t0))
    T = Vector((218.2 - 31.4 * t0, -576.5 + 2.1 * t0, 6.5 + 3 * t0))
    d = T - P
    e = d.to_track_quat("-Z", "Y").to_euler()
    if prev:
        e.make_compatible(prev)
    mark(cam, "location", f, P)
    mark(cam, "rotation_euler", f, e)
    mark(cam.data.dof, "focus_distance", f, d.length)
    prev = e
# The far side of the lake is visible only on the evening pass. Place discontinuous groves
# on confirmed bank geometry, keeping all distant foliage below the ridge.
group("74 · 北岸远林")
from mathutils.bvhtree import BVHTree

s.frame_set(1080)
shore = b.data.objects["北岸"]
mm = shore.matrix_world
survey = BVHTree.FromPolygons(
    [mm @ v.co for v in shore.data.vertices], [list(p.vertices) for p in shore.data.polygons]
)
r.seed(9136)
placed = 0
centres = [(U(-485, -95), U(-340, -23)) for k in range(73)]
for k in range(940):
    cx, cy = C(centres)
    x = cx + U(-42, 42)
    y = cy + U(-34, 34)
    if x > -102 or y < -377:
        continue
    pt, no, fi, ds = survey.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))
    if pt is None:
        continue
    sc = U(1.37, 3.02) * (0.89 + 0.151 * cos(0.018 * cx + 0.023 * cy))
    tree = place(
        b.data.meshes[C(["虬松", "虬松", "虬松", "丹枫", "垂柳"])],
        (x, y, pt.z - 0.15),
        (sc, sc, sc * U(0.77, 1.27)),
        U(0, tau),
    )
    placed += 1
print("far grove", placed)
# Subtle haze on the far relief, preserving the silhouette after nightfall.
mat = ma.get("西山 · 层峦")
if mat:
    t = mat.node_tree
    q = shader(mat)
    if q:
        tint1(t, q.inputs["Base Color"], (0.027, 0.052, 0.097, 1), 0.14, "MIX")
s.frame_set(1)
s["制作说明"] = (
    "60 秒 · 24 fps · 三处主景。使用 Cycles 渲染原生画面，逐镜另行对彩色、深度与运动通道运行 BlenDLSS 5。"
)
s["通道校样"] = "保留原始可编辑合成节点。F12 可独立渲染 Cycles 原画，神经增强由外部合成流程完成。"
s["时间线"] = "1 至 408 海晏堂 / 409 至 936 书房 / 937 至 1440 海岳开襟"
s.render.resolution_x = 3840
s.render.resolution_y = 2160
s.render.resolution_percentage = 100
s.render.filepath = "//原生输出/"
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
b.context.preferences.filepaths.save_version = 0
dest = root / "Light.blend"
assert dest != Path(b.data.filepath)
print(
    "STUDIO", len(positions), "droplets", len(s.objects), "objects", len(b.data.materials), "materials"
)
b.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)
