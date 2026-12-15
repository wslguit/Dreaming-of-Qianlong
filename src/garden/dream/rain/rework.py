"""Rebuild the foreground of the rain sequence on a separate, packed stage."""

from pathlib import Path
import bpy as b, os, sys, json
from mathutils import Vector

s = b.context.scene
here = Path(__file__).resolve().parent
os.chdir(here)
assert Path(b.data.filepath).name == "Rain.blend"
dest = here / "light"
dest.mkdir(exist_ok=True)
exec(compile((here / "layout.py").read_text("utf8"), "layout.py", "exec"), globals())
exec(compile((here / "weather.py").read_text("utf8"), "weather.py", "exec"), globals())

s.frame_set(1)
r.seed(1846)


def grad(t, n, params):
    return ramp(t, n, [(v, (u, u, u, 1)) for v, u in params])


def noise(t, v, f, detail=5, rough=0.63, dist=0):
    w = node(t, "TexNoise", Scale=f, Detail=detail, Roughness=rough, Distortion=dist)
    link(t, v, 0, w, 0)
    return w


def tint(t, q, c, fac):
    a = node(t, "MixRGB")
    a.blend_type = "MULTIPLY"
    a.inputs[0].default_value = fac
    pin = q.inputs["Base Color"]
    if pin.is_linked:
        t.links.new(pin.links[0].from_socket, a.inputs[1])
    else:
        a.inputs[1].default_value = pin.default_value
    a.inputs[2].default_value = c
    link(t, a, 0, q, "Base Color")


def scaled(m, name, f):
    a = m.copy()
    a.name = name
    tint(a.node_tree, shader(a), (f, f, f, 1), 1)
    return a


def course(o):
    o.parent = b.data.objects["01 海晏堂"]
    return o


def noise_tone(m, size, levels, strength):
    t = m.node_tree
    q = shader(m)
    c = coords(t, size, True)
    n = noise(t, c, 1.3, 6, 0.64, 0.23)
    multiply(t, q, ramp(t, n, levels), strength)


def wear(m):
    t = m.node_tree
    q = shader(m)
    noise_tone(m, (0.92, 0.92, 0.98), [(0.25, "796b59"), (0.46, "ced2c7"), (0.74, "ffffff")], 0.59)
    noise_tone(m, (12, 12, 12), [(0.26, "63594c"), (0.48, "d9d4c1"), (0.72, "ffffff")], 0.43)
    grain = noise(t, coords(t, (1, 1, 1), True), 153, 3.7, 0.61)
    bump(t, q, grain, 0.34, 0.00135)
    # Sparse run-off trails follow gravity and fade at the bottom of the wall.
    flows = noise(t, coords(t, (11, 11, 0.79), True), 1.58, 5.7, 0.57, 0.28)
    multiply(t, q, grad(t, flows, [(0.241, 0.33), (0.412, 0.76), (0.52, 1), (0.73, 1)]), 0.58)
    link(t, grad(t, flows, [(0.28, 0.34), (0.72, 0.67)]), 0, q, "Roughness")


for m in list(ma):
    if m.name.startswith(("青白石 · 风化", "石墙", "汉白玉", "石阶", "雕花底")):
        wear(m)
marble = ma["汉白玉"]
creamwall = ma["石墙"]
blocks = [
    scaled(creamwall, "海晏堂 · 石色 %02d" % i, k)
    for i, k in enumerate([0.72, 0.82, 0.87, 0.91, 0.94, 0.98, 1, 1.06, 1.1, 1.16, 1.22])
]
cuts = [scaled(marble, "海晏堂 · 精錾 %d" % i, k) for i, k in enumerate([0.8, 0.89, 0.93, 1, 1.04])]
reveal = scaled(marble, "窗洞 · 背阴", 0.49)
mortar = scaled(creamwall, "灰缝", 0.41)
group("70 · 海晏堂 · 砌体与滴水")


def skin(left, right, front, base, top, step, length, mat, thick=0.11):
    rows = round((top - base) / step)
    dz = (top - base) / max(1, rows)
    for row in range(rows):
        low = base + row * dz
        x = left
        while x < right - 0.016:
            width = length * U(0.69, 1.24) * (0.53 if x == left and row % 2 else 1)
            if x + width > right - length * 0.34:
                width = right - x
            depth = thick + U(-0.006, 0.006)
            box(
                x + width * 0.5,
                front + 0.004 - depth / 2,
                low + dz * 0.5,
                width - 0.011,
                depth,
                dz - 0.008,
                C(mat),
            )
            x += width


def frieze(x, y, z, w, h):
    # Thin cast shadows under the cornice between courses.
    for zz, d, q, m in [
        (0, 0.07, 0.044, reveal),
        (0.052, 0.135, 0.054, marble),
        (0.095, 0.092, 0.029, marble),
    ]:
        box(x, y - d * 0.5, z + zz, w, d, q, m)
    for k in range(12):
        a = k / 11 - 0.5
        box(x + a * w * 0.91, y - 0.041, z - h, 0.083, 0.087, h * 0.43, marble)


# The walls are thickened around the existing glazed panels, leaving a stepped reveal.
for bay in range(-5, 6):
    x = bay * 3.6
    y = -0.91 if abs(bay) >= 4 else -0.42 if abs(bay) <= 1 else 0
    for d in S:
        skin(x + d * 1.517 - 0.28, x + d * 1.517 + 0.28, y, 0, 9.86, 0.371, 0.75, blocks, 0.148)
    for h, z in [(0, 0.57), (4.19, 5.25), (8.833, 9.92)]:
        skin(x - 1.238, x + 1.238, y, h, z, 0.33, 0.79, blocks, 0.079)
    for h in (0.94, 5.61):
        for d in S:
            for off, dep, wd, mat in [
                (0.798, 0.143, 0.043, reveal),
                (0.847, 0.199, 0.036, marble),
                (0.91, 0.256, 0.086, marble),
                (1.01, 0.286, 0.058, marble),
                (1.18, 0.247, 0.063, marble),
                (1.223, 0.201, 0.041, reveal),
            ]:
                box(x + d * off, y - dep, h + 1.59, wd, 0.105, 3.183, mat)
            for j in range(10):
                box(x + d * 1.102, y - 0.231, h + 0.155 + j * 0.318, 0.149, 0.124, 0.31, C(cuts))
            for j in range(4):
                box(x + d * 1.355, y - 0.14, h + 0.22 + j * 0.83, 0.188, 0.107, 0.39, C(cuts))
        for i in range(21):
            a = pi * (i + 0.5) / 21
            posA = x + 1.136 * cos(a)
            Z = h + 3.31 + 0.612 * sin(a)
            if i == 10:
                box(posA, y - 0.31, Z, 0.204, 0.22, 0.36, marble)
            else:
                box(posA, y - 0.261, Z, 0.081, 0.12, 0.104, C(cuts))
        for zz, q, w, mat in [
            (-0.29, 0.136, 2.37, reveal),
            (-0.246, 0.212, 2.54, marble),
            (-0.205, 0.27, 2.61, marble),
            (-0.08, 0.219, 2.48, marble),
            (-0.036, 0.305, 2.59, marble),
        ]:
            box(x, y - q, h + zz, w, 0.126, 0.049, mat)
        for k in [-1, 1]:
            for j in range(3):
                box(
                    x + 0.83 * k,
                    y - 0.197 - j * 0.036,
                    h - 0.43 + j * 0.058,
                    0.223 + j * 0.029,
                    0.268 + j * 0.071,
                    0.049,
                    C(cuts),
                )
    for h in (4.95, 9.97):
        frieze(x, y - 0.206, h - 0.225, 3.595, 0.179)
    if abs(bay) <= 1:
        skin(x - 1.8, x + 1.8, y - 0.009, 10.1, 11.32, 0.31, 0.701, blocks, 0.085)
for d in S:
    for k in range(6):
        x = d * (1.8 + 3.6 * k)
        y = -1.21 if k >= 3 else -0.75
        for z in [0, 5]:
            for dz, rad, t in [
                (0.5, 0.418, 0.039),
                (0.613, 0.367, 0.043),
                (0.699, 0.382, 0.022),
                (3.9, 0.322, 0.037),
                (3.982, 0.362, 0.046),
                (4.5, 0.452, 0.025),
            ]:
                lathe(
                    x,
                    y,
                    z,
                    [
                        (dz - 0.025, rad - 0.047),
                        (dz, rad),
                        (dz + t, rad),
                        (dz + t + 0.015, rad - 0.038),
                    ],
                    marble,
                    40,
                )
            for i in range(13):
                a = pi * (1 + i / 12)

                def leafpt(v, u):
                    ang = a + u * sin(pi * v) * 0.104
                    rad = 0.293 + 0.19 * v + 0.061 * sin(v * 4.3)
                    return (
                        x + rad * cos(ang),
                        y + rad * sin(ang),
                        z + 3.917 + 0.511 * v + 0.023 * (1 - abs(u)) * sin(pi * v),
                    )

                vv = [leafpt(v, u) for v in np.linspace(0, 1, 11) for u in (-1, 0, 1)]
                add(vv, [(i, i + 1, i + 4, i + 3) for i in range(30) if i % 3 < 2], C(cuts), True)
                path([leafpt(k, 0) for k in np.linspace(0, 1, 10)], 0.012, marble, 6)
    # Add seams and coping along both curved stair walls.
    for i in range(30):
        u = (i + 0.5) / 32
        h = 5.04 * (1 - i / 32)
        x = d * (3.23 + 11.6 * u)
        y = -4.4 - 7.3 * (i / 32) ** 2 - 2.473
        if h > 0.55:
            skin(x - 0.178, x + 0.178, y, 0.036, h - 0.13, 0.31, 0.72, cuts, 0.042)
# Coursing below fountain pedestals is visible in the low opening lens.
for i in range(100):
    a = tau * (i + 0.5) / 100
    if sin(a) > -0.035:
        continue
    x = 9.35 * cos(a)
    y = -14.2 + 7.4 * sin(a)
    nx = cos(a) / 9.35
    ny = sin(a) / 7.4
    v = Vector((nx, ny, 0)).normalized()
    posA = Vector((9.35 * cos(a - pi / 100), -14.2 + 7.4 * sin(a - pi / 100), 0))
    B = Vector((9.35 * cos(a + pi / 100), -14.2 + 7.4 * sin(a + pi / 100), 0))
    for z, w, h, m in [
        (0.067, 0.246, 0.114, reveal),
        (0.238, 0.248, 0.192, C(cuts)),
        (0.353, 0.27, 0.036, marble),
        (0.386, 0.273, 0.021, reveal),
        (0.484, 0.289, 0.033, marble),
        (0.543, 0.299, 0.02, C(cuts)),
    ]:
        off = v * w + Vector((0, 0, z))
        beam(posA.lerp(B, 0.012) + off, B.lerp(posA, 0.012) + off, 0.024, h, m)
ob = course(flush("海晏堂 · 单块石料、滴水、柱头与窗洞"))
bevel(ob, 0.0045, 2)
# New individual panes have slightly different reflection, shadow and height.
panes = []
for k in range(9):
    a = material(
        "西窗 · 银灰 %02d" % k,
        C(["283335", "384145", "38464a", "4b4e4a", "242b31"]),
        U(0.126, 0.296),
        U(0.31, 0.53),
    )
    q = shader(a)
    q.inputs["Coat Weight"].default_value = U(0.23, 0.64)
    q.inputs["Coat Roughness"].default_value = U(0.076, 0.13)
    q.inputs["Emission Color"].default_value = color(C(["9e835f", "bac6cf", "637e89"]))
    q.inputs["Emission Strength"].default_value = U(0.012, 0.123)
    bump(a.node_tree, q, noise(a.node_tree, coords(a.node_tree, (1, 1, 2)), 3.6, 3), 0.076, 0.0023)
    panes.append(a)
for bay in range(-5, 6):
    x = bay * 3.6
    y = -0.91 if abs(bay) >= 4 else -0.42 if abs(bay) <= 1 else 0
    for h in (0.94, 5.61):
        ks = r.randrange(6)
        for i in range(6):
            for j in range(12):
                xx = x + 0.233 * 1.12 * (i - 2.5)
                box(
                    xx,
                    y - 0.116 - U(0.001, 0.006),
                    h + 0.265 * (j + 0.5),
                    0.229,
                    0.014,
                    0.232,
                    panes[ks if r.random() < 0.56 else r.randrange(9)],
                )
        for d in S:
            box(x + d * 0.776, y - 0.164, h + 1.59, 0.046, 0.04, 3.15, chest)
            for z in (0.27, 1.48, 2.65):
                box(x + d * 0.766, y - 0.205, h + z, 0.057, 0.042, 0.103, bronze)
        box(x, y - 0.17, h + 1.59, 0.043, 0.056, 3.18, chest)
        for z in (1.056, 2.121):
            box(x, y - 0.176, h + z, 1.625, 0.041, 0.045, chest)
course(flush("海晏堂 · 千片窗光"))
group("71 · 水光 · 石铺")
# posA jointed flagstone bed, with a continuous film confined to low patches.
old = b.data.objects["石径 · 湿面"]
old.hide_render = True
m = old.data.materials[0].copy()
m.name = "青方石 · 吸水斑与积水"
t = m.node_tree
q = shader(m)
p = coords(t, (1, 1, 1), True)
cl = noise(t, p, 0.784, 6, 0.624, 0.39)
f = noise(t, p, 5.43, 4, 0.62, 0.27)
field = mathn(t, "ADD", cl, mathn(t, "MULTIPLY", f, 0.147))
wet = grad(t, field, [(0.292, 0.019), (0.505, 0.038), (0.54, 0.224), (0.598, 0.447), (0.73, 0.768)])
link(t, wet, 0, q, "Roughness")
link(t, mathn(t, "MULTIPLY", wet, 0.79), 0, q, "Coat Roughness")
link(t, grad(t, field, [(0.31, 1), (0.48, 0.89), (0.563, 0.19), (0.715, 0.045)]), 0, q, "Coat Weight")
grain = noise(t, p, 64, 5, 0.6, 0.3)
b0 = bump(t, q, grain, 0.38, 0.00091)
link(t, b0, 0, q, "Coat Normal")
multiply(t, q, grad(t, field, [(0.28, 0.37), (0.55, 0.7), (0.8, 1.14)]), 0.88)
a = grad(t, f, [(0.3, 0.62), (0.55, 0.914), (0.74, 1.15)])
multiply(t, q, a, 0.51)
# Pointiness by slab rather than a second regular grid within each slab.
for nd in t.nodes:
    if nd.type == "TEX_IMAGE" and nd.image and "stone_tiles" in nd.image.name:
        alternate = next(
            (
                i
                for i in b.data.images
                if "rock_face_03" in i.name
                and ("diff" in i.name) == ("diff" in nd.image.name)
                and ("disp" in i.name) == ("disp" in nd.image.name)
            ),
            None,
        )
        if alternate:
            nd.image = alternate
q.inputs["IOR"].default_value = 1.49
tilem = [
    scaled(m, "雨石 · %02d" % i, w)
    for i, w in enumerate([0.68, 0.81, 0.894, 0.936, 0.977, 1, 1.04, 1.12, 1.2])
]
for row in range(51):
    y = -278.3 + 0.722 * row
    x = 223 - 0.64 * (row % 2)
    while x < 254:
        width = U(1.03, 1.52)
        g = U(0.006, 0.014)
        h = 0.0228 + U(-0.0018, 0.0018)
        box(x + 0.5 * width, y, h - 0.029, width - g, 0.722 - g, 0.058, C(tilem))
        x += width
ob = flush("海墁 · 独立铺石")
bevel(ob, 0.0044, 3)
# Keep the impact rings but soften their boundary through a broken edge.
film = ma["檐水 · 涟漪"]
t = film.node_tree
q = shader(film)
q.inputs["Metallic"].default_value = 0.085
q.inputs["Base Color"].default_value = (0.045, 0.051, 0.056, 1)
q.inputs["Transmission Weight"].default_value = 0.69
q.inputs["Coat Weight"].default_value = 0.72
q.inputs["Coat Roughness"].default_value = 0.075
# Low stones settle into the pool, no stacked decals.
for ob in s.objects:
    if ob.name.startswith("檐水 · 浅洼"):
        ob.location.z = -0.0035
for k in range(235):
    x = U(247, 251)
    y = U(-259.6, -255.55)
    d = U(0.001, 0.008)
    ball(x, y, 0.024, d * 1.53, d, d * 0.52, C([bronze, mortar, limestone]), 0.29)
flush("石屑 · 潮痕")


# Recessed camera positions and off-axis view of the zodiac sculpture.
def reshoot(n, lens, ap, start, end, p0, p1, t0, t1):
    c = next(o for o in s.objects if o.type == "CAMERA" and o.name.startswith(n + " "))
    c.animation_data_clear()
    c.data.animation_data_clear()
    c.data.lens = lens
    c.data.dof.aperture_fstop = ap
    prev = None
    for i in range(13):
        k = i / 12
        fr = round(start + k * (end - start))
        u = 0.66 * k + 0.34 * k * k * (3 - 2 * k)
        P = Vector(p0).lerp(Vector(p1), u)
        T = Vector(t0).lerp(Vector(t1), u)
        v = T - P
        e = v.to_track_quat("-Z", "Y").to_euler()
        if prev:
            e.make_compatible(prev)
        mark(c, "location", fr, P)
        mark(c, "rotation_euler", fr, e)
        mark(c.data.dof, "focus_distance", fr, v.length)
        prev = e


reshoot(
    "02",
    82,
    2.24,
    121,
    240,
    (256.94, -264.61, 3.22),
    (258.92, -264.03, 3.146),
    (262.54, -265.2, 2.85),
    (262.942, -265.28, 3.073),
)
reshoot(
    "03",
    34,
    5.6,
    241,
    408,
    (224.5, -251.65, 1.445),
    (228.81, -257.77, 5.19),
    (265.8, -258, 3.84),
    (270.3, -260, 5.362),
)
if Path("detail.py").exists():
    part("detail")
if Path("gardenlight.py").exists():
    part("gardenlight")
s.frame_set(1)
s.cycles.use_auto_tile = True
s.cycles.tile_size = 768
s.cycles.max_bounces = 6
s.cycles.transmission_bounces = 4
s.cycles.glossy_bounces = 3
s.cycles.diffuse_bounces = 2
s.cycles.sample_clamp_indirect = 3.8
s.cycles.samples = 144
s.cycles.adaptive_threshold = 0.022
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.use_animated_seed = False
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
s.render.filepath = "//母版临时/"
s["片名"] = "梦回乾隆 · 雨霁长春园 · 写实修订"
for fc in curves(s.world.node_tree):
    if "Background" in fc.data_path and "inputs[1]" in fc.data_path:
        fc.mute = False
if "save" in sys.argv:
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(dest / "Details.blend"), compress=True, relative_remap=False)
    marks = sorted([m for m in s.timeline_markers if m.camera], key=lambda x: x.frame)
    shots = [
        dict(
            first=m.frame,
            last=marks[i + 1].frame - 1 if i < 9 else 1440,
            name=m.camera.name,
            lens=m.camera.data.lens,
        )
        for i, m in enumerate(marks)
    ]
    (dest / "镜头表.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2), encoding="utf8")
