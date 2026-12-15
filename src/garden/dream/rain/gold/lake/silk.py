"""Real pleated silk curtains with bound edges and a pair of alternating wind poses."""


def make_silk():
    teal = newmat("江绸 · 石青纬", (0.014, 0.079, 0.086), 0.46)
    back = newmat("江绸 · 青灰背衬", (0.046, 0.138, 0.158), 0.49)
    hem = newmat("库缎 · 香色金边", (0.54, 0.275, 0.077), 0.34, 0.62)
    verm = newmat("绶带 · 苏木", (0.23, 0.031, 0.016), 0.48)
    knot = newmat("绦结 · 藕荷", (0.32, 0.095, 0.043), 0.42, 0.06)
    for m in [teal, back, verm]:
        q = shader(m)
        q.inputs["Sheen Weight"].default_value = 0.38
        q.inputs["Sheen Roughness"].default_value = 0.59
        q.inputs["Subsurface Weight"].default_value = 0.085
        q.inputs["Subsurface Scale"].default_value = 0.0015
        g = m.node_tree
        ns = g.nodes
        grain = ns.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 373
        grain.inputs["Detail"].default_value = 2
        tx = ns.new("ShaderNodeTexCoord")
        bump = ns.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 0.00034
        bump.inputs["Strength"].default_value = 0.215
        g.links.new(tx.outputs["Object"], grain.inputs["Vector"])
        g.links.new(grain.outputs["Fac"], bump.inputs["Height"])
        g.links.new(bump.outputs["Normal"], q.inputs["Normal"])

    def fabric(j, x, sign, side, width):
        # u跨布幅，v从檐口向下。束带以下放开，金边随褶皱一起摆动。
        def point(u, v, wind):
            waist = 0.695
            d = v - waist
            shrink = abs(min(d, 0) / waist) ** 1.54
            fullness = 0.078 + width * shrink + 0.157 * (max(0, d) / 0.305) ** 1.58
            shift = 0.102 + 0.068 * sin(pi * v) + 0.052 * max(d, 0)
            fold = sin(tau * (4.62 * u + 0.043 * sin(11 * v + 1.3 * j + 3 * u) + 0.18 * v))
            weave = 0.034 * fold + 0.012 * cos(16 * pi * u - v * 1.2) + 0.019 * sin(2.3 * v + 2 * u)
            breeze = wind * (0.038 * sin(pi * v) * shrink + 0.069 * (max(0, d) / 0.305) ** 1.56)
            px = x + sign * (shift + u * fullness) + 0.41 * breeze
            py = side * (
                1.259
                + 0.019 * abs(d)
                + weave * (0.45 + 0.52 * shrink)
                + 0.026 * sin(2 * pi * v)
                + breeze
            )
            pz = (
                2.827
                - v * 1.392
                + 0.016 * v * v * fold
                + 0.074 * u * v * v
                + 0.038 * v * v * sin(4 * u + wind)
            )
            return (px, py, pz)

        def pose(wind):
            w = Work()
            cols = 35
            nr = 34
            pts = [point(c / (cols - 1), k / (nr - 1), wind) for k in range(nr) for c in range(cols)]
            surf = [
                (k, k + 1, k + cols + 1, k + cols)
                for k in range((nr - 1) * cols)
                if k % cols != cols - 1
            ]
            if sign * side < 0:
                surf = [tuple(reversed(x)) for x in surf]
            w.add(pts, surf, teal if side < 0 else back)
            for u in [0.915, 1]:
                w.tube(
                    [point(u, v, wind) for v in np.linspace(0, 1, 38)],
                    0.0057 if u == 1 else 0.0032,
                    hem,
                    6,
                )
            for v in [0.965, 0.996]:
                w.tube(
                    [point(u, v, wind) for u in np.linspace(0, 1, 55)],
                    0.005 if v == 0.996 else 0.0028,
                    hem,
                    6,
                )
            return w

        o = pose(0).finish("船窗 · 束帘 %02d" % j, boat)
        o.shape_key_add(name="垂帘")
        for signum, name in [(-1, "沿风"), (1, "回风")]:
            k = o.shape_key_add(name=name)
            k.data.foreach_set("co", np.asarray(pose(signum).v, dtype="f").ravel())
            for f in range(1076, 1258, 7):
                amp = 0.66 * sin(0.097 * (f - 1081) + j * 0.93) + 0.26 * cos(
                    0.143 * (f - 1081) - j * 0.37
                )
                key(k, "value", f, max(signum * amp, 0))
        w = Work()
        cx, cy, cz = point(0.42, 0.696, 0)
        for t in [-0.026, -0.016, -0.006, 0.005, 0.016, 0.026]:
            w.tube(
                [
                    (cx + 0.077 * cos(a), cy + 0.061 * sin(a), cz + 0.017 * cos(a) * sign + t)
                    for a in np.linspace(0, tau, 19)
                ],
                0.008,
                hem if abs(t) > 0.022 else verm,
                7,
            )
        e = Vector((cx + 0.048 * sign, cy + 0.037 * side, cz))
        for flip in (-1, 1):
            w.tube(
                [
                    e
                    + Vector(
                        (
                            flip * 0.044 * (1 - cos(a)),
                            0.023 * side * sin(a),
                            0.032 * sin(a) + 0.011 * cos(a),
                        )
                    )
                    for a in np.linspace(0, tau, 19)
                ],
                0.007,
                knot,
                6,
            )
        for k in range(2):
            h = 0.18 + 0.052 * k
            off = Vector((sign * (0.018 + 0.041 * k), 0.036 * side, -h))
            w.tube([e, e + off * 0.34, e + off * 0.66, e + off], [0.005, 0.006, 0.011, 0.015], verm, 8)
            w.ball(e + off * 0.51, (0.014, 0.014, 0.016), hem, 10)
        w.finish("船窗 · 盘长束带 %02d" % j, boat)

    for j, (x, d, side, width) in enumerate(
        [
            (-3.84, 1, -1, 0.559),
            (-1.92, -1, -1, 0.31),
            (3.84, -1, -1, 0.41),
            (-3.84, 1, 1, 0.51),
            (-1.92, -1, 1, 0.356),
            (0, -1, 1, 0.368),
            (1.92, -1, 1, 0.38),
            (3.84, -1, 1, 0.57),
        ]
    ):
        fabric(j, x, d, side, width)
    # Small openwork spandrels sit behind the glowing lamps and cast lace shadows.
    gold = newmat("描金 · 古铜粉", (0.503, 0.242, 0.051), 0.287, 0.72, 0.16)
    red = newmat("船窗 · 剔红", (0.17, 0.019, 0.009), 0.24, 0.04, 0.32)
    w = Work()
    for side in [-1, 1]:
        y = 1.409 * side
        for bay in range(4):
            x = -3.84 + 1.92 * bay
            for dx in [0, 1]:
                sign = 1 - 2 * dx
                start = x + dx * 1.92

                def scroll(p, q):
                    return (start + sign * p, y, 2.775 - q)

                line = [
                    scroll(0.068, 0.295),
                    scroll(0.141, 0.251),
                    scroll(0.172, 0.163),
                    scroll(0.24, 0.106),
                    scroll(0.387, 0.105),
                    scroll(0.452, 0.024),
                    scroll(0.56, 0.018),
                ]
                w.tube(line, [0.021, 0.026, 0.025, 0.019, 0.023, 0.015, 0.006], red, 9)
                w.tube([(X, Y + side * 0.018, Z) for X, Y, Z in line], 0.007, hem, 7)
                for r, x0, z0 in [(0.078, 0.186, 0.076), (0.053, 0.327, 0.052)]:
                    w.tube(
                        [
                            scroll(
                                x0 + r * (1 - 0.9 * t) * cos(t * 7.7),
                                z0 + r * (1 - 0.9 * t) * sin(t * 7.7),
                            )
                            for t in np.linspace(0, 1, 23)
                        ],
                        0.009,
                        gold,
                        7,
                    )
            for zz in [2.759, 3.073]:
                w.tube([(x, y, zz), (x + 1.92, y, zz)], 0.012, gold, 7)
    w.finish("船窗 · 如意透雕雀替", boat)


make_silk()
