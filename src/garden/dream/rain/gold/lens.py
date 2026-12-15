from math import radians

s.timeline_markers.clear()
for oldcam in list(s.objects):
    if oldcam.type == "CAMERA":
        b.data.objects.remove(oldcam, do_unlink=True)
cams = coll("84 · 金晖摄影机")
takes = []
exec(compile((src / "camera_math.py").read_text("utf8"), "camera_math.py", "exec"), globals())


def take(title, last, fn):
    lo = 1 if not takes else takes[-1]["last"] + 1
    label = "%02d " % (len(takes) + 1) + title
    lens = b.data.cameras.new(label)
    o = obj(cams, label, lens)
    lens.dof.use_dof = True
    lens.dof.aperture_blades = 9
    lens.clip_start = 0.022
    lens.clip_end = 4050
    lens.sensor_width = 36
    lens.sensor_fit = "HORIZONTAL"
    s.timeline_markers.new(label, frame=lo).camera = o
    if lo == 1:
        s.camera = o
    prev = None
    ls = []
    for f in [*range(lo, last, 3), last]:
        u = (f - lo) / (last - lo)
        p, a, mm, ap, dist, bank = fn(u)
        p = Vector(p)
        a = Vector(a)
        q = (a - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), radians(bank))
        e = q.to_euler("XYZ")
        if prev:
            e.make_compatible(prev)
        prev = e.copy()
        key(o, "location", f, p)
        key(o, "rotation_euler", f, e)
        key(lens, "lens", f, mm)
        key(lens.dof, "aperture_fstop", f, ap)
        key(lens.dof, "focus_distance", f, dist or (p - a).length)
        ls.append(mm)
    takes.append(dict(name=label, first=lo, last=last, lens=[round(min(ls), 1), round(max(ls), 1)]))


def dawn(t):
    u = sweep(t, 0.39)
    p = blendpt((221.7, -248.4, 0.675), (227.8, -258.7, 4.7), u)
    a = blendpt((264, -257.2, -3.1), (272, -260, 8.35), u)
    a.z += 1.82 * sin(pi * u)
    return p, a, 36.5 - 10 * u, 3.8, None, 0


take("晴光 · 海晏堂", 120, dawn)


def animal(i, o):
    facing = [43, -27, 21, -37, 24, -29, 36, -27, 21, -33, 33, -20][i]
    turns = [-18, 24, -18, 16, -25, 25, -18, 29, -19, 18, -25, 20][i]
    width = [1.87, 2.65, 1.68, 2.85, 2.84, 1.78, 2.55, 2.37, 1.94, 2.42, 2.09, 1.94][i]
    tall = [1.33, 1.458, 1.35, 1.544, 1.474, 1.298, 1.435, 1.347, 1.32, 1.363, 1.37, 1.315][i]

    def track(t):
        u = sweep(t, 0.29)
        a = radians(facing + (u - 0.50) * turns)
        target = Vector((-0.022 * sin(a), -0.122 - 0.082 * abs(sin(a)), tall))
        zoom = [0.22, -0.06, 0.38, 0.1, 0.245, 0.115, -0.094, 0.22, 0.23, 0.095, 0.17, 0.10][i]
        mm = [78, 72, 83, 80, 74, 84, 75, 80, 77, 83, 75, 79][i]
        d = (1 + (1 - u) * zoom) * width * mm / 36
        height = [0.53, 1.14, 0.92, 0.79, 0.82, 0.963, 1.36, 0.85, 0.4, 1.45, 0.28, 0.52][i] + (
            0.5 - u
        ) * (0.57 if i % 2 == 0 else -0.38)
        p = target + Vector((d * sin(a), -d * cos(a), height))
        subj = Vector((0.139 * (1 if a > 0 else -1), -0.217, 1.408))
        df = (p - subj).length - 0.046
        return (
            o.matrix_world @ p,
            o.matrix_world @ target,
            mm,
            1.46 if i not in (4, 6, 7) else 1.85,
            df,
            0,
        )

    return track


statues = []
for i, nm in enumerate(names):
    statue = next(
        o
        for o in s.objects
        if nm + "首坐像" in o.name and not o.name.startswith("錾") and o.type == "MESH"
    )
    statues.append(statue)
    take(
        nm
        + " · "
        + [
            "探泉",
            "凝岳",
            "啸风",
            "望月",
            "腾云",
            "衔珠",
            "踏雪",
            "瑞角",
            "献寿",
            "报晓",
            "守夜",
            "迎福",
        ][i],
        takes[-1]["last"] + [32, 36, 40, 32, 44, 32, 40, 36, 32, 36, 32, 40][i],
        animal(i, statue),
    )
assert takes[-1]["last"] == 552


def lantern(t):
    u = sweep(t, 0.31)
    p = blendpt((1293.24, -7.58, 3.297), (1295.72, -7.14, 3.773), u)
    a = blendpt((1297.03, -2.83, 3.69), (1297.98, -2.63, 3.68), u)
    return p, a, 50 - 5 * u, 2.08, (p - Vector((1297.24, -2.93, 3.64))).length, 0


take("檐间绢灯", 624, lantern)


def enter(t):
    u = sweep(t, 0.48)
    return (
        blendpt((1298.28, -2.63, 2.43), (1299.37, -1.87, 2.64), u),
        blendpt((1299.62, 1, 2.66), (1299.87, 1.11, 2.59), u),
        34 + 6 * u,
        3.3,
        None,
        0,
    )


take("窗影入室", 682, enter)


def scope(fn, zoom, offset=0):
    def adj(t):
        p, a, m, h, d, z = fn(t)
        a.z += offset
        return p, a, m * zoom, h, d, z

    return adj


take("茶烟", 792, scope(shot6, 0.825, -0.013))
take("篆烟", 936, scope(shot7, 0.843, -0.003))


def lakeview(t):
    p, a, m, h, d, z = shot8(t)
    a.z += 1.3 * t
    return p, a, m * (0.96 - 0.107 * sin(pi * t) - 0.105 * t), h, d, z


take("暮云金顶", 1080, lakeview)
take("兰舟", 1248, scope(shot9, 0.84, 0.21))
take("海岳开襟", 1440, scope(shot10, 0.889, 1.42))
assert len(takes) == 20 and takes[-1]["last"] == 1440
