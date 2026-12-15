def spring():
    rng = random.Random(5571)
    w = Work()
    leaf = [
        mat("雨霁 · 柳叶%02d" % i, c, 0.323)
        for i, c in enumerate(
            [
                (0.054, 0.103, 0.018),
                (0.106, 0.179, 0.021),
                (0.133, 0.203, 0.033),
                (0.213, 0.28, 0.055),
                (0.32, 0.244, 0.047),
            ]
        )
    ]
    twig = mat("细枝 · 湿褐", (0.053, 0.034, 0.017), 0.426)

    def single(p, t, dx, dz, L, W, col, fall=False):
        a = Vector((cos(t), sin(t), 0))
        b1 = Vector((-sin(t), cos(t), 0))
        verts = []
        faces = []
        for k in range(9):
            r = k / 8
            span = W * (0.011 + sin(r * pi) ** 0.75) * (1 + 0.32 * (0.5 - r))
            for sign in [-1, 0, 1]:
                mid = p + a * (r * dx * L) + b1 * (sign * span + 0.42 * W * sin(r * pi))
                mid.z += L * (r * dz + 0.128 * sin(r * pi)) + abs(sign) * span * 0.228
                verts.append(mid)
            if k == 0:
                continue
            k0 = 3 * k
            for x in [k0, k0 + 1]:
                faces.append((x - 3, x, x + 1, x - 2))
        w.add(verts, faces, col)
        if not fall and rng.random() < 0.27:
            w.ball(verts[-2], (0.0027, 0.0027, 0.0042), ma["新雨 · 凝露"], 8)

    # The branch and its moving curtain cross the top left of the opening only.
    branch = [
        Vector((228.2 + 0.47 * sin(i * 2), -243.2 - 4.22 * i, 3.62 - 0.66 * i + 0.10 * cos(7 * i)))
        for i in np.linspace(0, 1, 67)
    ]
    w.tube(branch, np.linspace(0.063, 0.008, len(branch)), twig, 10)
    for i in range(8, 67, 2):
        base = branch[i]
        u = i / 66
        L = rng.uniform(0.58, 2.63) * (1.45 - 0.76 * u)
        az = rng.uniform(0, tau)
        bend = rng.uniform(0.14, 0.52)
        pts = []
        for j in range(26):
            q = j / 25
            off = Vector((cos(az), sin(az), 0)) * bend * (1 - (1 - q) ** 3)
            p = base + off + Vector((0.062 * sin(6 * q), 0.021 * cos(11 * q), -q * L))
            pts.append(p)
            if j > 2:
                direction = az + pi * (j % 2) + rng.uniform(-1.02, 1.02)
                single(
                    p,
                    direction,
                    rng.uniform(0.42, 0.94),
                    rng.uniform(-0.87, -0.33),
                    rng.uniform(0.134, 0.257),
                    rng.uniform(0.010, 0.019),
                    rng.choice(leaf),
                )
        w.tube(pts, np.linspace(0.0063, 0.0006, len(pts)), twig, 6)
    shade = w.finish("掠过 · 柳帘", c=exterior)
    for f in range(1, 126, 5):
        key(
            shade,
            "location",
            f,
            (0.064 * sin(0.067 * f), 0.079 * sin(0.112 * f + 0.23), 0.018 * sin(0.074 * f)),
        )
    w = Work()
    dg = b.context.evaluated_depsgraph_get()
    # Lodged leaves lie against the actual paving of this scene.
    n = 0
    for j in range(87):
        x = rng.uniform(223, 241)
        y = rng.uniform(-262, -243)
        hit, p, normal, face, ob, obmat = s.ray_cast(
            dg, Vector((x, y, 0.36)), Vector((0, 0, -1)), distance=0.6
        )
        if not hit or normal.z < 0.85:
            continue
        if n == 0:
            print("pavement", ob.name, p, flush=True)
        n += 1
        for k in range(rng.randint(1, 5)):
            pos = p + Vector((rng.uniform(-0.29, 0.29), rng.uniform(-0.3, 0.30), 0.0026))
            single(
                pos,
                rng.uniform(0, tau),
                1,
                0.009,
                rng.uniform(0.076, 0.20),
                rng.uniform(0.012, 0.026),
                rng.choice(leaf[2:]),
                True,
            )
    if n:
        w.finish("石隙 · 雨叶", c=exterior)
    print("叶", n, flush=True)


spring()
