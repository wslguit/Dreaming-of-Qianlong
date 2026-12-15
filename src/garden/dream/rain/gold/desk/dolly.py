def reframe(shotno, fn):
    mark = next(
        m for m in s.timeline_markers if m.camera and m.camera.name.startswith("%02d " % shotno)
    )
    o = mark.camera
    l = o.data
    lo, hi = [(553, 624), (625, 682), (683, 792), (793, 936), (937, 1080)][shotno - 14]
    o.animation_data_clear()
    l.animation_data_clear()
    prev = None
    for f in range(lo, hi + 1):
        u = (f - lo) / (hi - lo)
        p, a, mm, stop, focus, bank = fn(u)
        p = Vector(p)
        a = Vector(a)
        r = ((a - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), radians(bank))).to_euler("XYZ")
        if prev:
            r.make_compatible(prev)
        prev = r.copy()
        key(o, "location", f, p)
        key(o, "rotation_euler", f, r)
        key(l, "lens", f, mm)
        key(l.dof, "focus_distance", f, focus or (p - a).length)
        key(l.dof, "aperture_fstop", f, stop)


def shell(t):
    u = sweep(t, 0.38)
    p = blendpt((1293.61, -7.92, 3.132), (1296.11, -6.25, 3.79), u)
    a = blendpt((1297.02, -2.74, 3.65), (1297.84, -2.655, 3.53), u)
    focus = (Vector((1297.24, -2.79, 3.62)) - p).length - 0.14 + 0.192 * ease(t, 0.71, 1)
    return p, a, 53 - 9 * u, 2.1, focus, 0.28 * sin(t * pi)


def stepin(t):
    # The old track ran through the post at (-1.625,-2.4). Start clear of the lacquered surface.
    u = sweep(t, 0.42)
    p = blendpt((1298.509, -3.042, 2.454), (1299.846, -1.205, 2.653), u)
    p.x += 0.284 * sin(pi * u)
    aim = blendpt((1299.481, 0.776, 2.562), (1299.944, 1.212, 2.473), u)
    return p, aim, 40 + 2.2 * u, 2.46, (p - Vector((1299.834, 1.115, 2.39))).length, 0


def infusion(t):
    p, a, mm, ap, dist, bank = shot6(t)
    a.z += 0.004 + 0.01 * sin(pi * t) - 0.025 * ease(t, 0.45, 0.862)
    p.z += 0.014 * sin(pi * t)
    a.x -= 0.025 * sin(t * pi)
    return (
        p,
        a,
        mm * (0.874 + 0.048 * ease(t, 0.62, 0.98)),
        ap + 0.49,
        dist + 0.005 * sin(t * pi),
        bank * 0.49,
    )


def rise(t):
    # The upturn eases into a nearly vertical circular cut. The roof opens at the same perspective.
    u = sweep(t, 0.425)
    lift = ease(t, 0.508, 1)
    az = radians(-17 + 61 * u)
    elev = radians(4.7 + 4 * u + 58 * lift)
    pivot = Vector((1300.054, 1.213, 2.412 + 0.076 * lift + 0.032 * sin(pi * t)))
    radius = 1.43 - 0.251 * u - 0.245 * lift
    p = pivot + radius * Vector((sin(az) * cos(elev), -cos(az) * cos(elev), sin(elev)))
    aim = pivot + Vector((0.04 * (1 - ease(t, 0.0, 0.54)), 0, 0.021 * (1 - lift) + 0.013 * lift))
    return (
        p,
        aim,
        49.4 + 5 * ease(t, 0.17, 0.65) - 6.42 * lift,
        2.45 + 2.74 * lift,
        radius - 0.132 + 0.09 * lift,
        0.655 * sin(2 * t * pi),
    )


reframe(14, shell)
reframe(15, stepin)
reframe(16, infusion)
reframe(17, rise)
