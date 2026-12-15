def roof(L, D, a, lower, detail):
    H = 0.78 * D if L - D > 0.85 else 1.08 * D
    R = max(0, L - D)
    for axis in range(2):
        for sign in S:
            W = D if axis else L
            lim = 1.89 if lower else D

            def pt(u, v, h=0):
                t = max(0, v / D)
                up = max(0, (abs(u) - W + D) / D)
                dz = (0.27 * t + 0.73 * t * t) * H if not lower else v * 0.32
                z = h + dz + 0.172 * D * up**4 * max(0, 1 - t) ** 1.44
                return (sign * (L - v), u, z) if axis else (u, sign * (D - v), z)

            N = ceil(2 * W / (0.205 if detail else 0.245))
            unit = 2 * W / N
            for i in range(N):
                u = -W + unit * i

                def surf(v, h=0):
                    return [pt(max(-W + v, min(W - v, u + unit * k)), v, h) for k in (0, 1)]

                rows = 8 if lower else 16
                outer = [
                    pt((u + unit * k) * (1 - v / W), v, -0.054)
                    for v in [lim * j / rows for j in range(rows + 1)]
                    for k in (0, 1)
                ]
                add(outer, [(j, j + 1, j + 3, j + 2) for j in range(0, 2 * rows, 2)], a, True)
                u0, u1 = u, u + unit
                for h, d, c, width in [
                    (-0.24, 0.135, red, 0.118),
                    (-0.135, 0.082, blue, 0.139),
                    (-0.325, 0.04, gold, 0.13),
                    (-0.066, 0.05, a, 0.163),
                ]:
                    beam(pt(u0, 0, h), pt(u1, 0, h), width, d, c)
                v = min(lim, W - abs(u + 0.5 * unit))
                if v < 0.024:
                    continue
                mid = u + 0.5 * unit
                beam(pt(mid, -0.05, -0.22), pt(mid, min(1.85, v), -0.29), 0.091, 0.108, chest)
                if detail:
                    tube(pt(mid, -0.035, -0.223), pt(mid, -0.101, -0.223), 0.039, gold, 7)
                rows = max(1, ceil(v / 0.38))
                # Raised barrel tiles with overlapping cuffs
                ns = 6 if detail else 4
                vv = []
                for j in range(rows + 1):
                    b = v * j / rows
                    for dv, amp in [(0, 1.1), (0.045, 0.98)] if detail and j < rows else [(0, 1)]:
                        vv.extend(
                            pt(
                                mid + 0.069 * cos(pi * k / ns) * amp,
                                b + dv,
                                -0.045 + 0.091 * sin(pi * k / ns) * amp,
                            )
                            for k in range(ns + 1)
                        )
                add(
                    vv,
                    [
                        (j + i, j + i + 1, j + i + 2 + ns, j + i + 1 + ns)
                        for j in range(0, len(vv) - ns - 1, ns + 1)
                        for i in range(ns)
                    ],
                    a,
                    True,
                )
                tube(pt(mid, 0.054, -0.044), pt(mid, -0.088, -0.044), 0.083, a, 12 if detail else 7)
                if detail:
                    tube(pt(mid, -0.087, -0.044), pt(mid, -0.103, -0.044), 0.062, a, 12)
                    tube(pt(mid, -0.099, -0.044), pt(mid, -0.118, -0.044), 0.033, gold, 8)
                    add(
                        [
                            pt(u + du, -0.081, h)
                            for du, h in [(-0.052, -0.06), (0.052, -0.06), (0, -0.171)]
                        ],
                        [(0, 1, 2)],
                        a,
                    )
            if axis:
                continue
            for k in S:

                def hip(v, h=0):
                    return pt(k * (L - v), v, h)

                for dh, rad, c in [(0.105, 0.145, a), (0.249, 0.063, a), (0.203, 0.073, gold)]:
                    path([hip(lim * i / 17, dh) for i in range(18)], rad, c, 9)
                path(
                    [hip(-0.34, 0.63), hip(-0.21, 0.34), hip(0.05, 0.21), hip(0.45, 0.22)], 0.093, a, 9
                )
                for j in range(4 if lower else 6):
                    v = 0.16 + 0.25 * j
                    X, Y, Z = hip(v, 0.34)
                    ball(X, Y, Z, 0.112, 0.097, 0.13, a)
                    ball(X + k * 0.058, Y + sign * 0.071, Z + 0.13, 0.07, 0.07, 0.092, a)
                    tube((X, Y, Z), (X - k * 0.137, Y - sign * 0.136, Z + 0.143), 0.053, a, 6, 0.009)
                X, Y, Z = hip(-0.058, -0.335)
                tube((X, Y, Z), (X, Y, Z - 0.245), 0.009, bronze)
                lathe(X, Y, Z, [(-0.36, 0.088), (-0.33, 0.067), (-0.24, 0.051), (-0.22, 0.009)], bronze)
                tube((X, Y, Z - 0.34), (X, Y, Z - 0.43), 0.007, gold)
    if lower:
        return
    if R > 0.65:
        box(0, 0, H + 0.092, 2 * R + 0.38, 0.38, 0.34, a)
        for zz, rr in [(0, 0.22), (0.268, 0.118)]:
            tube((-R - 0.18, 0, H + zz), (R + 0.18, 0, H + zz), rr, a, 16)
        for i in S:
            for j in range(9):
                t = j / 8
                ball(
                    i * (R + 0.28 * sin(pi * t) - 0.27 * t * t),
                    0,
                    H + 0.23 + t * 0.8,
                    0.255 - 0.17 * t,
                    0.203 - 0.12 * t,
                    0.22 - 0.11 * t,
                    a,
                )
            for z in (0.26, 0.39, 0.52):
                tube((R * i, 0, H + z), ((R - 0.36) * i, 0, H + z + 0.095), 0.067, gold)
    else:
        lathe(
            0,
            0,
            H,
            [
                (-0.1, 0.31),
                (0.12, 0.39),
                (0.22, 0.26),
                (0.3, 0.34),
                (0.36, 0.23),
                (0.57, 0.16),
                (0.66, 0.25),
                (0.87, 0.13),
                (1.32, 0.012),
            ],
            gold,
            24,
        )
        ball(0, 0, H + 0.62, 0.22, 0.22, 0.22, gold)
