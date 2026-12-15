import bpy as b, sys, os
from pathlib import Path
from mathutils import Vector
from math import *

out = Path(__file__).resolve().parent
s = b.context.scene
exec(compile((out.parent / "palette.py").read_text("utf8"), "palette.py", "exec"), globals())
old = {m.frame: m.camera for m in s.timeline_markers if m.camera}
s.timeline_markers.clear()
for o in list(s.objects):
    if o.type == "CAMERA":
        continue
    if o.animation_data and o.animation_data.action:
        delta = 0 if "画舫" in o.name else 0
        for fc in (
            o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []
        ):
            pass
seen = set()
for o in s.objects:
    if not o.animation_data or not o.animation_data.action or o.type == "CAMERA":
        continue
    a = o.animation_data.action
    if a in seen:
        continue
    seen.add(a)
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.co_ui.x += -41 if o.name.startswith("渡水") else 511
                    fc.update()
group("43 写意内景")
with b.data.libraries.load(str(out.parents[1] / "fuhai" / "Pavilion.blend"), link=False) as (src, dst):
    dst.collections = [n for n in src.collections if n.startswith("临水阁")]
study = dst.collections[0]
s.collection.children.link(study)
for o in study.all_objects:
    o.location.x += 1300


def area(x, y, z, X, Y, Z, w, pow, c):
    l = b.data.lights.new("窗光", "AREA")
    l.size = w
    l.energy = pow
    l.color = c
    ob = place(l, (x, y, z))
    ob.rotation_euler = Vector((X - x, Y - y, Z - z)).to_track_quat("-Z", "Y").to_euler()


area(1299, -2, 4.7, 1300, 1, 2.2, 2, 152, (1, 0.72, 0.42))
area(1303, 0.2, 3.5, 1300, 1, 2, 2, 100, (0.62, 0.78, 1))
# Western salon
cream = surface("灰泥", "907458", "f5e1bc", 0.68, 3, 0.004)
rug = surface("织毯", "371512", "91351c", 0.94, 37, 0.002)
glow = material("晨曦", "ffe1bd", 0.5, em=3)
X = 1400
box(X, 0, -0.12, 11, 14, 0.21, chest)
for i in range(28):
    for j in range(6):
        box(X + (j - 2.5) * 1.81, (i - 13.5) * 0.496, 0, 1.801, 0.49, 0.04, chest)
box(X, 6, 3, 11, 0.4, 6, blue)
box(X, 0, 6, 11, 13, 0.3, cream)
for k in S:
    box(X + k * 5, 0, 3, 0.23, 13, 6, cream)
    for j in range(4):
        y = -4 + j * 2.68
        box(X + k * 4.85, y, 3, 0.12, 1.66, 3.71, glow)
        for i in range(9):
            box(X + k * 4.74, y, 1.17 + i * 0.46, 0.13, 1.86, 0.045, bronze)
        for i in range(5):
            box(X + k * 4.74, y + (i - 2) * 0.41, 3, 0.133, 0.044, 3.76, bronze)
        for m in S:
            for i in range(9):
                tube(
                    (X + k * (4.4 + 0.093 * cos(i * 2)), y + m * (0.72 + 0.075 * i), 0.1),
                    (X + k * (4.4 + 0.074 * cos(i * 2)), y + m * (0.47 + 0.081 * i), 5.26),
                    0.091,
                    rug,
                    12,
                )
    for y in (-5.36, -2.65, 0.02, 2.68, 5.36):
        lathe(
            X + k * 4.06,
            y,
            0,
            [
                (0, 0.34),
                (0.31, 0.34),
                (0.36, 0.26),
                (0.47, 0.33),
                (0.6, 0.22),
                (4.97, 0.18),
                (5.22, 0.31),
                (5.34, 0.29),
                (5.43, 0.41),
            ],
            limestone,
            32,
        )
        for h in (0.35, 0.5, 5.12, 5.39):
            tube((X + k * 4.06, y, h), (X + k * 4.06, y, h + 0.061), 0.322, gold, 32)
    for h in (0.38, 1, 5.36, 5.66):
        box(X + k * 4.62, 0, h, 0.49, 13, 0.08, gold)
for i in range(5):
    x = X + (i - 2) * 1.75
    for d in (0, 0.11):
        for k in S:
            box(x + k * (0.776 - d), 5.72, 3, 0.033, 0.075, 4.8 - 2 * d, gold)
            box(x, 5.72, 3 + k * (2.4 - d), 1.553 - 2 * d, 0.075, 0.038, gold)
    for a in range(12):
        t = a * pi / 6
        tube((x, 5.63, 3), (x + 0.45 * cos(t), 5.63, 3 + 0.66 * sin(t)), 0.053, gold, 9, 0.013)
box(X, 0, 0.046, 4, 10, 0.03, rug)
for k in S:
    for d in (1.66, 1.74, 1.89):
        box(X + k * d, 0, 0.063, 0.028, 9.92, 0.008, gold)
for y in (0, 3.8):
    tube((X, y, 4), (X, y, 6), 0.036, gold)
    for i in range(12):
        t = i * pi / 6
        u = cos(t)
        v = sin(t)
        path(
            [(X + u * j * 0.085, y + v * j * 0.085, 4 - 0.37 * sin(pi * j / 10)) for j in range(11)],
            0.028,
            gold,
        )
        tube((X + 0.85 * u, y + 0.85 * v, 4), (X + 0.85 * u, y + 0.85 * v, 4.24), 0.049, limestone)
        ball(X + 0.85 * u, y + 0.85 * v, 4.29, 0.04, 0.04, 0.09, glow)
        ball(X + 0.55 * u, y + 0.55 * v, 3.483, 0.038, 0.038, 0.122, gold)
for k in S:
    for y in (-1, 2, 4):
        x = X + k * 2.9
        for d in S:
            for h in S:
                box(x + d * 0.34, y + h * 0.29, 0.46, 0.055, 0.055, 0.92, gold)
        box(x, y, 0.95, 0.98, 0.77, 0.091, ruby if "ruby" in globals() else chest)
        lathe(
            x,
            y,
            1,
            [(0, 0.126), (0.25, 0.216), (0.45, 0.19), (0.54, 0.076), (0.7, 0.091), (0.76, 0.125)],
            green,
            28,
        )
flush("西洋楼 · 陈设想象")
area(X - 3.99, 1, 3.9, X + 2, 1, 1, 3, 920, (1, 0.76, 0.51))
area(X + 4, 3, 4, X, 2, 2, 3, 620, (0.64, 0.8, 1))
area(X, -3, 5, X, 5, 2, 4, 440, (1, 0.73, 0.47))
# Wind undulations
for a in list(b.data.materials):
    if not a.node_tree or not any(w in a.name for w in ["池水"]):
        continue
    print("water", a.name)
    for n in a.node_tree.nodes:
        if n.type == "TEX_NOISE":
            n.noise_dimensions = "4D"
            for f in [1, 2160]:
                n.inputs["W"].default_value = f * 0.008
                n.inputs["W"].keyframe_insert("default_value", frame=f)
for j in range(3):
    R = 12.7 - j * 2.47
    for i in range(24):
        a = i * pi / 12

        def Q(u, d, h):
            return (193 + d * cos(u), -576 + d * sin(u), 4.48 + j * 5.39 + h)

        for h in (1.38, 2.23, 3.08):
            beam(Q(a + 0.024, R - 2.055, h), Q(a + pi / 12 - 0.024, R - 2.055, h), 0.032, 0.786, paper)
        if i % 2 == 0:
            ball(*Q(a + 0.13, R + 0.21, 3.29), 0.29, 0.29, 0.43, silk)
            tube(Q(a + 0.13, R + 0.21, 2.57), Q(a + 0.13, R + 0.21, 3.95), 0.029, gold)
flush("夜泊 · 三重灯火")
for i in range(6):
    a = i * pi / 3
    area(193 + 19 * cos(a), -576 + 19 * sin(a), 9, 193, -576, 6, 6, 410, (1, 0.37, 0.09))
wake = material("船尾银波", "70948b", 0.22, 0.36)
for i in S:
    for j in range(4):
        path(
            [
                (
                    -4.5 - t,
                    i * (1.36 + t * (0.23 + j * 0.046) + 0.05 * sin(4 * t + j)),
                    0.015 + 0.015 * sin(t * 4),
                )
                for t in np.linspace(0, 8 - j, 50)
            ],
            0.014,
            wake,
        )
flush("画舫尾波").parent = b.data.objects["渡水 · 画舫总控"]
s.frame_start = 1
s.frame_end = 2160
s.render.fps = 24
sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
for f, e, c, pow in [
    (1, 2.25, (1, 0.64, 0.34), 0.63),
    (430, 5, (1, 0.78, 0.53), 0.75),
    (1300, 5.2, (1, 0.76, 0.51), 0.71),
    (1740, 4.84, (1, 0.52, 0.18), 0.51),
    (1890, 2.8, (1, 0.39, 0.11), 0.38),
    (2000, 0.32, (0.32, 0.56, 1), 0.14),
]:
    sun.data.energy = e
    sun.data.color = c
    for key in ["energy", "color"]:
        sun.data.keyframe_insert(key, frame=f)
    bg.inputs[1].default_value = pow
    bg.inputs[1].keyframe_insert("default_value", frame=f)
for a in b.data.materials:
    if a.name.startswith(("绢窗", "宫灯", "灯芯")):
        q = shader(a).inputs["Emission Strength"]
        for f, v in [(1, 0.34), (1600, 0.42), (1970, 4.7)]:
            q.default_value = v
            q.keyframe_insert("default_value", frame=f)


def cut(t, end, num, d, dx, dz, pos=None, target=None, lens=None):
    src = old[num]
    s.frame_set(num)
    m = src.matrix_world.copy()
    P = Vector(pos) if pos else m.translation
    T = Vector(target) if target else P + m.to_quaternion() @ Vector((0, 0, -d))
    cam = b.data.cameras.new("镜头 %02d" % t)
    cam.lens = lens or src.data.lens
    cam.clip_end = 4200
    cam.clip_start = 0.025
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 2.6 if d < 9 else 5.6
    obj = place(cam)
    s.timeline_markers.new(str(t) + "s " + src.name, frame=t * 24 + 1).camera = obj
    if not t:
        s.camera = obj
    for f, u in [(t * 24 + 1, -0.5), (end * 24, 0.5)]:
        obj.location = P + Vector((dx * u, 0, dz * u)) + (T - P) * u * 0.057
        v = T - obj.location
        obj.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
        cam.dof.focus_distance = v.length
        for k in ["location", "rotation_euler"]:
            obj.keyframe_insert(k, frame=f)
        cam.dof.keyframe_insert("focus_distance", frame=f)


cut(0, 5, 12, 130, 9, 4)
cut(5, 10, 162, 23, 4, 0.38)
cut(10, 15, 7, 110, 13, 7)
cut(15, 20, 13, 102, 10, 4)
cut(20, 25, 8, 169, 12, 7)
cut(25, 30, 90, 5, 0.8, 0.08)
cut(30, 35, 90, 5, 1.3, 0.21, (1299.68, -2.46, 2.4), (1300, 1.1, 2.53), 29)
cut(35, 39, 90, 2, 0.49, 0.12, (1300.93, -0.69, 2.66), (1300.18, 1.26, 2.47), 56)
cut(39, 44, 9, 50, 4, 3)
cut(44, 49, 5, 125, 11, 9)
cut(49, 54, 1, 43, 0, 3.2)
cut(54, 58, 1, 10, 1.54, 0.46, (1400.24, -5, 2.13), (1400, 4, 2.6), 25)
cut(58, 63, 2, 10, 0.77, 0.45)
cut(63, 68, 3, 44, 5, 1.63)
cut(68, 73, 4, 22, 2.8, 1.27)
cut(73, 78, 6, 710, 65, 88, (539, -1050, 353), (399, -566, 0), 39)
cut(78, 82, 7, 107, -9, 4)
cut(82, 90, 12, 127, -8, 1, lens=42)
s.frame_set(1)
s.render.use_persistent_data = True
s.cycles.device = "CPU"
s.cycles.use_denoising = True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.samples = 64
s.render.resolution_x = 3840
s.render.resolution_y = 2160
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 99
s.render.filepath = "//母版/"
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "Rooms.blend"), compress=True, relative_remap=False)
