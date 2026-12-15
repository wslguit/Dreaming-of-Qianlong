# Entrained droplets. Stream centre follows the same ballistic arc as its parent's mesh.
def breakup():
    m = ma["水花"]
    rr = np.random.default_rng(945)
    buf = np.empty(len(strand.data.vertices) * 3, "f")
    strand.data.vertices.foreach_get("co", buf)
    path = buf.reshape(12, 124, 12, 3).mean(2)
    n = 127
    head = np.repeat(np.arange(12), n)
    count = len(head)
    u = rr.random((count, 1))
    zaxis = np.zeros((count, 3))
    zaxis[:, 2] = 1
    along = path[:, 9] - path[:, 0]
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    side = np.cross(along, zaxis[:12])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    upper = np.cross(side, along)
    a = rr.uniform(0, 2 * pi, (count, 1))
    spread = rr.uniform(0.002, 0.104, (count, 1)) * (0.32 + rr.random((count, 1)))
    offset = np.cos(a) * side[head] + np.sin(a) * upper[head]
    size = rr.uniform(0.00084, 0.0038, (count, 1))
    profile = []
    faces = []
    for l in range(5):
        for j in range(7):
            t = tau * j / 7
            v = (l / 4 - 0.5) * 3.117
            profile.append((cos(v) * cos(t), cos(v) * sin(t), sin(v)))
            if l == 4:
                continue
            k = l * 7 + j
            nextk = l * 7 + (j + 1) % 7
            faces.append((k, nextk, nextk + 7, k + 7))
    npts = len(profile)
    ff = (np.asarray(faces)[None, :, :] + np.arange(count)[:, None, None] * npts).reshape(-1, 4)
    local = np.array(profile)
    egg = (
        side[head, None, :] * local[None, :, 0:1]
        + upper[head, None, :] * local[None, :, 1:2]
        + along[head, None, :] * local[None, :, 2:3] * rr.uniform(1.1, 2.45, (count, 1, 1))
    )

    def points(j):
        t = (u + j / 9) % 1
        d = t * 32 + 0.027
        ids = d[:, 0].astype(int)
        p0 = path[head, ids]
        p1 = path[head, ids + 1]
        pos = (
            p0 + (p1 - p0) * (d - ids[:, None]) + offset * (0.014 + 0.0015 * np.cos(d * 2) + spread * t)
        )
        pos[:, 2] -= 0.083 * t[:, 0] ** 2
        pts = pos[:, None, :] + egg * (np.minimum(1, 6 * np.minimum(t, 1 - t)) * size)[:, None, :]
        return pts.astype("f").reshape(-1, 3)

    dots = newmesh(zoo, "微沫 · 临风散珠", points(0), ff, [m])
    # Prevent shutter streaks across the wrap seam of individual particle lives.
    dots.cycles.use_motion_blur = False
    dots.shape_key_add(name="流珠")
    for j in range(9):
        kb = dots.shape_key_add(name="流转%02d" % j, from_mix=False)
        kb.data.foreach_set("co", points(j).ravel())
        for f in sorted(set([0, 1, 9, 10, j, j + 1, j + 2])):
            key(kb, "value", f, 1 if (f - 1) % 9 == j else 0)
    for ly in dots.data.shape_keys.animation_data.action.layers:
        for st in ly.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:
                        pt.interpolation = "CONSTANT"
                    fc.modifiers.new("CYCLES")


breakup()
