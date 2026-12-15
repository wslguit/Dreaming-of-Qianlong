group("33 湖上画舫")
for i in range(32):

    def section(t):
        x = 7 * t
        return [(x, d * 1.76 * (1 - 0.6 * t**4), 0.64 + 0.79 * t**6) for d in [-1, 1]] + [
            (x, d * 1.18 * (1 - 0.6 * t**4), -0.41 + 0.57 * t**6) for d in [-1, 1]
        ]

    a = section(i / 16 - 1)
    q = section((i + 1) / 16 - 1)
    add(
        a + q,
        [(0, 1, 5, 4), (0, 4, 6, 2), (1, 3, 7, 5), (2, 6, 7, 3), (0, 2, 3, 1), (4, 5, 7, 6)],
        wood,
    )
    for j in [0, 1]:
        tube(a[j], q[j], 0.064, gold)
for d in S:
    for i in range(5):
        x = (i - 2) * 1.92
        tube((x, d * 1.29, 0.63), (x, d * 1.29, 3.42), 0.098, clay, 12)
        if i < 4:
            for k in range(7):
                box(x + 0.24 * (k + 1), d * 1.3, 1.01, 0.064, 0.08, 0.72, wood)
    for z in (1.34, 2.92, 3.19):
        box(0, d * 1.29, z, 7.88, 0.16, 0.15, gold if z == 2.92 else wood)
    for i in range(50):
        x = (i - 25) * 0.19

        def roofp(x, t):
            return x, d * t * 1.86, 4.33 - 1.14 * t**0.65 + 0.39 * (abs(x) / 4.75) ** 5 * t

        for j in range(6):
            t = j / 6
            u = (j + 1) / 6
            add(
                [roofp(x, t), roofp(x + 0.19, t), roofp(x + 0.19, u), roofp(x, u)],
                [(0, 1, 2, 3)],
                glaze,
            )
            tube(roofp(x, t), roofp(x, u), 0.043, glaze)
    for k in S:
        p = (k * 3.93, d * 1.33, 2.69)
        ball(*p, 0.18, 0.18, 0.32, clay)
        tube(p, (k * 3.93, d * 1.33, 3.41), 0.019, gold)
boat = flush("碧瓦游舫", True)
for x, y, a in [
    (236, 526, 0.5),
    (152, 645, -0.48),
    (477, 485, -0.69),
    (602, 886, 0.21),
    (698, 483, 0.74),
]:
    put(boat, x, y, -0.54, 1, a)
for o in list(s.objects):
    if o.type == "MESH" and o.data.name.startswith("远树"):
        print("old tree")
exec((root / "bank.py").read_text(encoding="utf-8-sig"))
s.frame_set(7)
s.render.filepath = "//"
s.cycles.samples = 24
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "Groves.blend"), compress=True, relative_remap=False)
