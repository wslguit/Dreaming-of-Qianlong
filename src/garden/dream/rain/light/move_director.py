"""Reblock only cameras 06--10. Preserve the edit, animated actors, and all earlier cameras."""

import os, sys, json, math
import bpy as b
from mathutils import Vector, Quaternion
from pathlib import Path
from math import sin, cos, pi, radians

root = Path(__file__).resolve().parent
os.chdir(root)
s = b.context.scene
assert Path(b.data.filepath).name == "Light.blend"
takes = json.loads(Path("镜头表.json").read_text(encoding="utf8"))
args = sys.argv[sys.argv.index("--") + 1 :]
folder = root / "导演监看"
folder.mkdir(exist_ok=True)


def mix(a, b, u):
    return a + (b - a) * u


def soft(u):
    u = max(0.0, min(u, 1.0))
    return u * u * (3 - 2 * u)


def ease(t, a, b):
    return soft((t - a) / (b - a))


def sweep(t, k=0.62):
    return mix(t, soft(t), k)


def blendpt(a, b, t):
    return Vector(a).lerp(Vector(b), t)


def shot6(t):
    u = sweep(t, 0.53)
    # Track past the label, drop to the glaze, and rise to see the surface of the tea.
    swing = sin(pi * u)
    p = Vector(
        (1299.173 + 0.803 * u, 0.364 - 0.162 * swing + 0.084 * u, 2.759 - 0.104 * u - 0.257 * swing)
    )
    pot = (1299.712, 1.271, 2.342)
    rim = (1299.817, 1.073, 2.315)
    aim = blendpt((1299.476, 1.184, 2.367), (1299.787, 1.127, 2.319), ease(u, -0.10, 0.865))
    aim.x += 0.026 * ease(t, 0.65, 1.1)
    aim.z += 0.017 * sin(pi * u) - 0.019 * ease(t, 0.5, 0.99)
    focus = blendpt((1299.472, 1.123, 2.389), pot, ease(t, 0.07, 0.395))
    focus = focus.lerp(Vector(rim), ease(t, 0.43, 0.743))
    return (
        p,
        aim,
        62 + 10 * ease(t, 0.18, 1),
        4.8 + 0.46 * swing,
        (p - focus).length,
        -1.1 * sin(2 * pi * t),
    )


def shot7(t):
    # The censer's crown is the anchor. Raise the eye on the drum roll.
    u = sweep(t, 0.39)
    surge = ease(t, 0.53, 1.0)
    az = radians(-14 + 57 * u)
    elev = radians(3.2 + 6 * u + 44 * surge)
    pivot = Vector((1300.054, 1.213, 2.415 + 0.083 * surge + 0.037 * sin(pi * t)))
    radius = 1.43 - 0.27 * u - 0.20 * surge
    p = pivot + radius * Vector((sin(az) * cos(elev), -cos(az) * cos(elev), sin(elev)))
    aim = pivot + Vector((0.062 * (1 - ease(t, 0.0, 0.58)), 0, 0.025 * (1 - surge)))
    return (
        p,
        aim,
        61 + 9 * ease(t, 0.17, 0.98),
        2.20 + 2.8 * surge,
        radius - 0.097 + 0.068 * surge,
        1.44 * sin(pi * t) * sin(1.35 * pi * t),
    )


def shot8(t):
    # Match the circular lid to the roof, bank over open water, reveal the banks, level out.
    u = sweep(t, 0.59)
    v = ease(t, -0.13, 1.045)
    yaw = radians(49.0 - 39.5 * u)
    r = 59.0 + 118.0 * v
    h = 148.0 - 108.0 * u
    p = Vector((193.0 + sin(yaw) * r, -576.0 - cos(yaw) * r, h))
    aim = Vector((193.0 + 6.2 * sin(pi * t), -576.0, 9.42 + 0.65 * sin(pi * t)))
    return p, aim, 61.0 - 15.5 * ease(t, 0, 0.97), 6.8, (p - aim).length, -2.45 * sin(pi * t) ** 2


def shot9(t):
    # The lane between the two foreground lotus groups is clear. The barge wipes the lanterns.
    u = sweep(t, 0.28)
    v = ease(t, 0.29, 1.02)
    p = Vector(
        (
            171.29 + 0.47 * sin(pi * u) - 3.67 * v,
            -695.38 + 12.6 * u,
            -0.256 + 0.89 * ease(t, 0.02, 0.61) - 0.31 * ease(t, 0.65, 1),
        )
    )
    az = radians(8.0 + 0.42 * u + 4.7 * v)
    tilt = radians(4.58 - 0.72 * sin(pi * t) + 1.12 * v)
    aim = p + Vector((sin(az) * cos(tilt), cos(az) * cos(tilt), sin(tilt))) * 20
    focus = (
        4.63 + 15.52 * ease(t, 0.007, 0.26) - 8.31 * ease(t, 0.34, 0.74) + 91 * ease(t, 0.731, 1.013)
    )
    return (
        p,
        aim,
        31.5 + 3.6 * ease(t, 0.04, 0.52) - 3.5 * v,
        2.36 + 0.94 * v,
        focus,
        -0.46 * sin(2 * pi * t),
    )


def shot10(t):
    # Arc gently into the hero angle; let the ending breathe before the calligraphy.
    u = 1.0 - (1.0 - t) ** 2.18
    r = 124.8 - 33.6 * u
    a = radians(14.0 + 19.0 * u)
    p = Vector((193 + sin(a) * r, -576 - cos(a) * r, 2.06 + 9.45 * u))
    aim = Vector((193 - 3.46 * (1 - u), -576.0, 8.28 + 0.66 * u))
    return p, aim, 43.2 - 6.25 * u, 4.35, (p - aim).length, 0


funcs = [shot6, shot7, shot8, shot9, shot10]


def curves(src):
    for layer in src.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves


def put(src, k, f, v):
    setattr(src, k, v)
    src.keyframe_insert(k, frame=f)


stats = []
for i, fn in enumerate(funcs, 6):
    sh = takes[i - 1]
    lo, hi = sh["first"], sh["last"]
    s.frame_set(lo)
    ob = s.camera
    assert ob.name == sh["name"]
    ob.animation_data_clear()
    ob.data.animation_data_clear()
    ob.data.dof.focus_object = None
    ob.data.dof.use_dof = True
    ob.rotation_mode = "XYZ"
    last = None
    speeds = []
    rots = []
    lenses = []
    focus = []
    for f in range(lo, hi + 1):
        t = (f - lo) / (hi - lo)
        pos, aim, lens, ap, dist, bank = fn(t)
        q = (aim - pos).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), radians(bank))
        e = q.to_euler("XYZ")
        if last:
            e.make_compatible(last[0])
            speeds.append(24 * (pos - last[1]).length)
            rots.append(math.degrees(last[2].rotation_difference(q).angle) * 24)
        last = e.copy(), pos.copy(), q.copy()
        lenses.append(lens)
        focus.append(dist)
        if (f - lo) % 4 == 0 or f == hi:
            put(ob, "location", f, pos)
            put(ob, "rotation_euler", f, e)
            put(ob.data, "lens", f, lens)
            put(ob.data.dof, "focus_distance", f, dist)
            put(ob.data.dof, "aperture_fstop", f, ap)
    for owner in [ob, ob.data]:
        for fc in curves(owner):
            for p in fc.keyframe_points:
                p.interpolation = "BEZIER"
                p.handle_left_type = p.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    sh["lens"] = round(lenses[0], 2)
    sh["lens_end"] = round(lenses[-1], 2)
    sh["lens_range"] = [round(min(lenses), 2), round(max(lenses), 2)]
    stats.append(
        dict(
            shot=sh["name"],
            first=lo,
            last=hi,
            speed_m_s=max(speeds),
            speed_deg_s=max(rots),
            focus_near=min(focus),
            focus_far=max(focus),
        )
    )
    print("MOTION", stats[-1], flush=True)
s.frame_set(1)
s["运镜方案"] = "案头下探转焦 · 炉顶升绕 · 圆形匹配剪辑 · 湖上俯冲 · 荷间移步 · 画舫遮挡 · 环岛定景"
target = root / "Lenses.blend"
if "save" in args:
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
    (folder / "镜头表新版.json").write_text(
        json.dumps(takes, ensure_ascii=False, indent=2), encoding="utf8"
    )
    (folder / "运镜实测.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf8"
    )
