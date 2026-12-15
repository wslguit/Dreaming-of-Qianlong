from pathlib import Path

root = Path(__file__).resolve().parent


def run(file):
    exec(compile((root / file).read_text(encoding="utf-8-sig"), file, "exec"), globals())


run("base.py")
import re

white = surface("汉白玉", "c4b79e", "fff8e9", 0.44, 2, 0.003)
cream = surface("石墙", "a89a83", "ded1b9", 0.69, 1.1, 0.009)
shade = surface("雕花底", "766a56", "bbad94", 0.62, 2, 0.005)
glass = material("窗玻璃", "253b40", 0.18, 0.46)
wood = material("窗棂", "512d19", 0.4)
copper = surface("兽首铜", "301c12", "ab7849", 0.35, 5, 0.002, metal=0.72)
eye = material("乌铜", "171311", 0.23, 0.64)
water = surface("池水", "165762", "6e9c91", 0.13, 1.5, 0.012, (1, 2, 1), 0.38)
snow = material("水花", "c1e9f1", 0.15, 0.27, 0.24)
shader(snow).inputs["Transmission Weight"].default_value = 0.53
grassmat = surface("草坪", "3e491d", "84904c", 0.8, 0.49, 0.055)
paves = [
    surface("石砖" + str(i), v, "dbcfb8", 0.66, 2, 0.005)
    for i, v in enumerate(["978c79", "afa58f", "b1a995", "a39d8c"])
]
sites = [
    ("01 海晏堂", (0, 0, 0), -pi / 2),
    ("02 生肖水法", (0, 0, 0), -pi / 2),
    ("03 大水法", (92, 5, 0), 0),
    ("04 远瀛观", (92, 35, 4), 0),
    ("05 万花阵", (-144, 71, 0), 0),
    ("06 园路与树阵", (0, 0, 0), 0),
    ("07 视角与日照", (0, 0, 0), 0),
]
anchors = []
for name, xyz, ang in sites:
    group(name)
    a = b.data.objects.new(name, None)
    coll.objects.link(a)
    a.location = xyz
    a.rotation_euler.z = ang
    anchors.append(a)


def site(i):
    global anchor
    anchor = anchors[i - 1]
    group(anchor.name)


def place(data, xyz=(0, 0, 0), scale=(1, 1, 1), rot=0, name=None):
    o = b.data.objects.new(name or data.name, data)
    o.location = xyz
    o.scale = scale
    o.rotation_euler.z = rot
    coll.objects.link(o)
    o.parent = anchor
    return o


def inst(mesh, x, y, z, k=1, a=0):
    return place(mesh, (x, y, z), (k, k, k) if isinstance(k, (int, float)) else k, a)


def pave(x, y, z, L, D, d=1.1):
    box(x, y, z - 0.08, L, D, 0.13, shade)
    n, m = round(L / d), round(D / d)
    for i in range(n):
        for j in range(m):
            box(
                x + L * ((i + 0.5) / n - 0.5),
                y + D * ((j + 0.5) / m - 0.5),
                z - 0.036,
                L / n - 0.014,
                D / m - 0.014,
                0.071,
                C(paves),
            )


def ring(x, y, z, R, H, a=white, w=0.04):
    path([(x + R * cos(i * pi / 24), y, z + H * sin(i * pi / 24)) for i in range(49)], w, a)


def curl(x, y, z, k, d=1):
    path(
        [
            (
                x + d * k * (0.48 - 0.41 * t) * cos(2.9 * pi * t),
                y,
                z + k * (0.48 - 0.41 * t) * sin(2.9 * pi * t),
            )
            for t in np.linspace(0, 1, 38)
        ],
        0.048 * k,
        white,
    )


def fin(x, y, z, k=1):
    lathe(
        x,
        y,
        z,
        [
            (i * k, j * k)
            for i, j in [
                (0, 0.29),
                (0.08, 0.29),
                (0.14, 0.16),
                (0.21, 0.12),
                (0.28, 0.2),
                (0.47, 0.28),
                (0.64, 0.25),
                (0.75, 0.15),
                (0.8, 0.22),
                (0.9, 0.09),
                (0.94, 0),
            ]
        ],
        white,
    )
    ball(x, y, z + k, 0.083 * k, 0.083 * k, 0.135 * k, gold)


def jet(a, b, h, d=0.028):
    ps = [
        Vector(a).lerp(Vector(b), t) + Vector((0, 0, 4 * t * (1 - t) * h))
        for t in np.linspace(0, 1, 37)
    ]
    path(ps, d, snow)
    for p in ps[20:]:
        ball(
            *(p + Vector((U(-2, 2) * d, U(-2, 2) * d, U(-2, 2) * d))),
            d * 0.55,
            d * 0.55,
            d * 0.92,
            snow,
        )


def corn(x, y, z, L, D):
    for o, h, v, a in [
        (-0.36, 0.23, 0.19, white),
        (-0.2, 0.09, 0.35, shade),
        (-0.07, 0.18, 0.55, white),
        (0.06, 0.09, 0.65, white),
    ]:
        box(x, y, z + o, L + v, D + v, h, a)
    for i in range(round(L / 0.36)):
        box(x - L * 0.5 + 0.18 + i * 0.36, y - D / 2 - 0.16, z - 0.51, 0.15, 0.24, 0.19, white)


def fence(x, y, z, X, Y, Z):
    for t in np.linspace(0, 1, ceil(hypot(x - X, y - Y) / 0.37) + 1):
        lathe(
            x + (X - x) * t,
            y + (Y - y) * t,
            z + (Z - z) * t,
            [
                (0, 0.13),
                (0.16, 0.13),
                (0.2, 0.08),
                (0.31, 0.125),
                (0.42, 0.12),
                (0.63, 0.056),
                (0.69, 0.097),
                (0.76, 0.083),
                (0.8, 0.13),
                (0.88, 0.13),
            ],
            white,
            10,
        )
    for dz, w, h in [(0.075, 0.34, 0.15), (0.89, 0.36, 0.1), (0.97, 0.42, 0.08)]:
        beam((x, y, z + dz), (X, Y, Z + dz), w, h, white)


def pillar(x, y, z, h, R, vine=False):
    box(x, y, z + 0.21, R * 2.85, R * 2.85, 0.42, white)
    lathe(
        x,
        y,
        z,
        [
            (0.4, 1.34 * R),
            (0.55, 1.34 * R),
            (0.6, R),
            (0.71, R * 1.18),
            (0.79, R),
            (h - 0.95, 0.85 * R),
            (h - 0.89, R),
            (h - 0.74, 0.9 * R),
            (h - 0.35, 1.31 * R),
            (h - 0.27, 1.4 * R),
        ],
        white,
        32,
    )
    for i in range(16):
        a = i * pi / 8
        u, v = cos(a), sin(a)
        tube(
            (x + R * u, y + R * v, z + 0.8),
            (x + 0.85 * R * u, y + 0.85 * R * v, z + h - 1),
            0.042,
            white,
            6,
        )
        ball(x + R * u, y + R * v, z + h - 0.59, 0.14, 0.14, 0.28, white)
    box(x, y, z + h - 0.14, 3 * R, 3 * R, 0.28, white)
    for i in S:
        curl(x + i * R, y - R * 1.27, z + h - 0.43, R * 1.18, i)
    if vine:
        for d in S:
            pts = []
            for j in range(126):
                t = j / 125
                a = t * 5 * pi + d * pi / 2
                u, v = cos(a), sin(a)
                rr = R * (1 - 0.15 * t) + 0.05
                X, Y, Z = x + rr * u, y + rr * v, z + 1 + t * (h - 2)
                pts.append((X, Y, Z))
                if j % 9 == 0:
                    for k in range(4):
                        for l in range(4 - k):
                            q = (l - (3 - k) / 2) * 0.115
                            ball(
                                X + u * 0.08 + v * q,
                                Y + v * 0.08 - u * q,
                                Z - 0.13 * k,
                                0.082,
                                0.082,
                                0.096,
                                white,
                            )
                    for sign in S:
                        ball(
                            X + sign * v * 0.19,
                            Y - sign * u * 0.19,
                            Z + 0.15,
                            0.157,
                            0.139,
                            0.084,
                            white,
                        )
            path(pts, 0.047, white)


def window():
    box(0, 0, 1.5, 1.48, 0.12, 3, glass)
    for i in range(-3, 4):
        box(0.233 * i, -0.08, 1.5, 0.052 if i % 3 == 0 else 0.026, 0.07, 3, wood)
    for i in range(13):
        box(0, -0.08, 0.25 * i, 1.44, 0.06, 0.033, wood)
    for d in S:
        for dx, w, y, a in [
            (0.79, 0.15, -0.1, white),
            (0.94, 0.14, -0.05, shade),
            (1.04, 0.072, -0.14, white),
        ]:
            box(dx * d, y, 1.52, w, 0.22, 3.14, a)
        box(d * 0.91, -0.14, 3, 0.48, 0.38, 0.18, white)
        curl(d * 0.91, -0.21, 3.28, 0.55, d)
        for j in range(6):
            ball(d * (0.92 + 0.08 * sin(j)), -0.205, 2.77 - 0.126 * j, 0.08, 0.086, 0.1, white)
    for z, w, h in [(-0.12, 2.35, 0.18), (-0.28, 2.1, 0.12), (3.08, 1.73, 0.13)]:
        box(0, -0.1, z, w, 0.41, h, white)
    for k in (0, 0.12, 0.19):
        path(
            [((1 + k) * cos(a), -0.14, 3.15 + (0.49 + k) * sin(a)) for a in np.linspace(0, pi, 27)],
            0.062,
            white,
        )
    for j in range(9):
        a = j * pi / 8
        tube((0, -0.115, 3.12), (0.79 * cos(a), -0.115, 3.14 + 0.45 * sin(a)), 0.035, white)
    ring(0, -0.22, 3.68, 0.19, 0.23, white, 0.076)
    ball(0, -0.21, 3.68, 0.13, 0.09, 0.17, gold)
    return flush("拱眉 · 雕花格扇", True)


win = window()


def tiles(x, y, z, w, d, k=1):
    roof(w / 2, d / 2, green, False, True)
    inst(flush("孔雀绿琉璃 · 筒瓦垂脊", True), x, y, z, (1, 1, k))


def crest(x, y, z, k):
    for d in S:
        curl(x + d * k * 0.72, y, z + k * 0.46, k, d)
        path(
            [
                (x + d * u * k, y, z + v * k)
                for u, v in [(1.24, 0.43), (1.06, 0.99), (0.55, 1.18), (0.27, 1.56), (0, 1.64)]
            ],
            0.102 * k,
            white,
        )
    for j in range(11):
        t = pi * j / 10
        tube(
            (x, y, z + 0.26 * k),
            (x + 0.63 * k * cos(t), y, z + k * (0.37 + 0.79 * sin(t))),
            0.062 * k,
            white,
        )
    ring(x, y - 0.08, z + k * 0.58, k * 0.35, k * 0.43, white, k * 0.067)
    fin(x, y, z + 1.6 * k, k * 0.51)


def pool(x, y, R, D, z=0.36):
    a = [(x + R * cos(t), y + D * sin(t), z) for t in np.linspace(0, tau, 101)]
    add(a[:-1] + [(x, y, z)], [(i, (i + 1) % 100, 100) for i in range(100)], water)
    for p, q in zip(a, a[1:]):
        for dh, w, h, c in [
            (-0.2, 0.47, 0.65, cream),
            (0.15, 0.56, 0.11, white),
            (0.02, 0.51, 0.07, shade),
        ]:
            beam((*p[:2], z + dh), (*q[:2], z + dh), w, h, c)


def panel(x, y, z, w, h):
    box(x, y, z, w, 0.11, h, shade)
    for d in S:
        box(x + d * w * 0.48, y - 0.07, z, 0.065, 0.1, h, white)
        box(x, y - 0.07, z + d * h * 0.48, w, 0.1, 0.06, white)
    ring(x, y - 0.1, z, w * 0.3, h * 0.37)
    for i in range(8):
        a = i * pi / 4
        ball(x + 0.16 * cos(a), y - 0.1, z + 0.16 * sin(a), 0.085, 0.091, 0.08, white)
