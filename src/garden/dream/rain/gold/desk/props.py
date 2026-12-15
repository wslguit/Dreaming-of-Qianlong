def at(name, p, parent=None):
    o = obj(zoo, name, None)
    o.empty_display_size = 0.04
    if parent:
        o.parent = parent
    o.location = p
    return o


def bury(o):
    o.hide_render = True
    o.hide_viewport = True


def turn(w, profile, m, n=96, k=0, petals=0, zs=0, ctr=(0, 0)):
    pts = []
    for z, R in profile:
        for j in range(n):
            a = tau * j / n
            rr = R * (1 + k * cos(a * petals))
            pts.append((ctr[0] + rr * cos(a), ctr[1] + rr * sin(a), z + zs * cos(a * petals)))
    w.rings(pts, n, m, cap=False)


def ring(w, R, z, radius, m, n=128, pleat=0, folds=0):
    w.tube(
        [(R * cos(a), R * sin(a), z + pleat * cos(folds * a)) for a in np.linspace(0, tau, n + 1)],
        radius,
        m,
        8,
    )


def box(w, p, dim, m):
    x, y, z = p
    dx, dy, dz = [v * 0.5 for v in dim]
    w.add(
        [
            (x + dx * u, y + dy * v, z + dz * t)
            for t in (-1, 1)
            for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ],
        [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
    )
