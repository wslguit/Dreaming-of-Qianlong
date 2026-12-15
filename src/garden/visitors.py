from pathlib import Path

root = Path(__file__).parent
exec(compile((root / "botany.py").read_text("utf8"), "botany.py", "exec"), globals())
out = root / "people"
out.mkdir(exist_ok=True)


def runfile(name):
    exec(compile((root / name).read_text(encoding="utf-8-sig"), name, "exec"), globals())


r.seed(710)
(
    hair,
    ink,
    sole,
    pearl,
    ivory,
    brass,
    lilac,
    pink,
    tea,
    verm,
    blue,
    leafgreen,
    saffron,
    tan,
    coir,
    rouge,
) = [
    material("锦 · " + h, h, 0.52)
    for h in "1a1315 162336 2a201c fff4da f0dbc0 d3a455 83668a df777e 397e78 992e29 365784 8f9d5e e7a341 b17640 d8b571 983b36".split()
]
skin = [material("肤色" + h, h, 0.58) for h in ["e8ad83", "f3c29d", "c68b62", "c5946e"]]
plank = surface("花梨木", "4f281d", "9d542d", 0.43, 3, 0.004, (0.38, 3, 4))
cloth = [
    surface("缎" + h, h, H, 0.49, 10, 0.0003)
    for h, H in [
        ("1d565b", "409589"),
        ("a44253", "ea8791"),
        ("163254", "395575"),
        ("b67421", "f5b947"),
        ("937f97", "cdafca"),
        ("942121", "be4632"),
        ("556749", "91a36e"),
        ("e0c9a2", "fff7da"),
    ]
]
for m in cloth:
    shader(m).inputs["Sheen Weight"].default_value = 0.25


def nodeobj(name, p=(0, 0, 0), ang=0, parent=None):
    o = b.data.objects.new(name, None)
    coll.objects.link(o)
    o.parent = parent
    o.location = p
    o.rotation_euler.z = ang
    o.empty_display_size = 0.15
    return o


def finish(name, parent=None, p=(0, 0, 0)):
    o = flush(name)
    o.parent = parent
    o.location = p
    return o


def move(o, axis, values, start=18, gap=24, prop="rotation_euler"):
    for j, v in enumerate(values):
        getattr(o, prop)[axis] = v
        o.keyframe_insert(data_path=prop, index=axis, frame=start + gap * j)


def B(x, y, z, w, d, h, m):
    ball(x, y, z, w, d, h, m, 0, True)


def reg(profile, m, N=48, f=0):
    vs = []
    for z, w, h, y in profile:
        for i in range(N):
            t = i * tau / N
            q = 1 + f * cos(t * 16 + 0.9 * z)
            vs.append((w * sin(t) * q, y - h * cos(t) * q, z))
    add(
        vs,
        [
            (j + i, j + (i + 1) % N, j + N + (i + 1) % N, j + N + i)
            for j in range(0, len(vs) - N, N)
            for i in range(N)
        ]
        + [tuple(reversed(range(N))), tuple(range(len(vs) - N, len(vs)))],
        m,
        True,
    )


def blossom(x, y, z, R, c):
    for j in range(5):
        a = j * tau / 5
        ball(x + cos(a) * R * 0.61, y, z + sin(a) * R * 0.61, R * 0.41, R * 0.23, R * 0.41, c)
    ball(x, y - R * 0.19, z, R * 0.27, R * 0.24, R * 0.27, brass)


def face(female, m, hat):
    tube((0, 0, -0.042), (0, 0, 0.097), 0.048, m, 24)
    reg(
        [
            (0.048, 0.024, 0.038, -0.041),
            (0.066, 0.053, 0.068, -0.022),
            (0.112, 0.079, 0.089, -0.008),
            (0.152, 0.085, 0.096, 0),
            (0.217, 0.077, 0.083, 0.005),
            (0.245, 0.023, 0.028, 0),
        ],
        m,
    )
    for k in S:
        B(0.079 * k, 0, 0.129, 0.013, 0.017, 0.024, m)
        B(0.033 * k, -0.09, 0.135, 0.017, 0.005, 0.0048, hair)
        B(0.032 * k, -0.093, 0.135, 0.005, 0.004, 0.005, hair)
        path(
            [(0.014 * k, -0.095, 0.151), (0.038 * k, -0.089, 0.157), (0.057 * k, -0.075, 0.154)],
            0.0022,
            hair,
            5,
        )
        if female:
            tube((k * 0.08, -0.008, 0.12), (k * 0.08, -0.008, 0.075), 0.002, brass)
            ball(k * 0.08, -0.008, 0.074, 0.007, 0.007, 0.012, pearl)
    B(0, -0.096, 0.115, 0.011, 0.012, 0.012, m)
    B(0, -0.094, 0.092, 0.016, 0.0035, 0.004, rouge)
    B(0, 0.031, 0.181, 0.094, 0.099, 0.102, hair)
    if female:
        B(0, 0.008, 0.221, 0.095, 0.103, 0.067, hair)
        B(0, 0.059, 0.271, 0.076, 0.063, 0.059, hair)
        for k in S:
            B(k * 0.055, -0.046, 0.214, 0.054, 0.047, 0.043, hair)
            B(k * 0.078, 0.019, 0.162, 0.018, 0.066, 0.066, hair)
            B(k * 0.082, 0.026, 0.273, 0.064, 0.041, 0.036, hair)
            blossom(k * 0.093, -0.022, 0.273, 0.025, pink if k > 0 else pearl)
        tube((-0.16, 0.014, 0.252), (0.17, 0.02, 0.288), 0.005, brass)
        for k in range(3):
            z = 0.21 - 0.017 * k
            x = 0.145 + k * 0.011
            tube((x, 0.02, 0.28), (x, 0.02, z), 0.0015, brass)
            ball(x, 0.02, z, 0.004, 0.004, 0.008, pearl)
    else:
        for i in range(12):
            ball(0.009 * (-1) ** i, 0.114, 0.17 - 0.029 * i, 0.018, 0.018, 0.028, hair)
        if hat == "straw":
            lathe(0, 0, 0, [(0.191, 0.264), (0.198, 0.27), (0.319, 0.022), (0.33, 0)], coir, 44)
            for i in range(28):
                tube((0, 0, 0.329), vec(i * tau / 28, 0.265, 0.198), 0.0028, tan)
        else:
            lathe(
                0,
                0,
                0,
                [(0.18, 0.106), (0.194, 0.13), (0.22, 0.131), (0.281, 0.067), (0.29, 0)],
                ink,
                32,
            )
            lathe(
                0,
                0,
                0,
                [(0.217, 0.128), (0.269, 0.1), (0.295, 0.028), (0.298, 0)],
                verm if hat == "guard" else blue,
                32,
            )
            ball(0, 0, 0.306, 0.016, 0.016, 0.023, brass)


def robe(female, sit, silk, trim):
    z = 0.48 if sit else 0.92
    reg(
        [
            (-z + 0.114, 0.269, 0.247, -0.277 if sit else 0),
            (-z + 0.162, 0.264, 0.242, -0.277 if sit else 0),
            (-0.26, 0.224, 0.197, -0.28 if sit else 0),
            (-0.05, 0.193, 0.17, -0.275 if sit else 0),
            (0.084, 0.182, 0.154, -0.089 if sit else 0),
            (0.24, 0.145, 0.119, 0),
            (0.43, 0.177, 0.114, 0),
            (0.49, 0.167, 0.093, 0),
            (0.532, 0.066, 0.068, 0),
        ],
        silk,
        64,
        0.039,
    )
    if sit:
        B(0, -0.18, 0.025, 0.185, 0.289, 0.103, silk)
    for h, w, m in [(0.15, 0.036, trim), (0.207, 0.011, brass), (0.236, 0.007, trim)]:
        a = (h - 0.114) * 0.066
        reg(
            [
                (h - z, 0.276 - a, 0.254 - a, -0.277 if sit else 0),
                (h + w - z, 0.274 - a, 0.252 - a, -0.277 if sit else 0),
            ],
            m,
            64,
            0.04,
        )
    reg([(0.503, 0.083, 0.081, 0), (0.562, 0.069, 0.066, 0)], trim)
    reg([(0.552, 0.073, 0.07, 0), (0.561, 0.071, 0.069, 0)], brass)
    for d in [0.0, 0.009]:
        path(
            [
                (-0.016, -0.08, 0.527 + d),
                (0.018, -0.12, 0.481 + d),
                (0.099, -0.108, 0.426 + d),
                (0.148, -0.081, 0.372 + d),
                (0.15, -0.065, 0.19),
            ],
            0.005 if d else 0.009,
            brass if d else trim,
        )
    for i in range(4):
        ball(0.061 + i * 0.025, -0.126 + i * 0.012, 0.446 - i * 0.018, 0.006, 0.005, 0.006, brass)
    if not female:
        reg([(0.103, 0.186, 0.15, -0.02), (0.168, 0.179, 0.146, -0.016)], ink)
        box(0, -0.17, 0.136, 0.07, 0.014, 0.048, brass)
    else:
        for i in range(6):
            t = i * 1.047
            blossom(0.073 * cos(t), -0.12, 0.334 + 0.07 * sin(t), 0.013, pearl)
    for d in S:
        y = -0.38 if sit else d * 0.067
        B(d * 0.095, y, -z + 0.072, 0.058, 0.136, 0.041, sole)
        B(d * 0.095, y - 0.021, -z + 0.045, 0.061, 0.13, 0.022, ivory)


def prop(hand, what):
    x, y, z = hand
    if what == "团扇":
        tube(hand, (x, y - 0.041, z + 0.25), 0.009, wood)
        B(x, y - 0.041, z + 0.242, 0.144, 0.009, 0.149, ivory)
        path(
            [
                (x + 0.144 * sin(t), y - 0.041, z + 0.242 + 0.149 * cos(t))
                for t in np.linspace(0, tau, 45)
            ],
            0.004,
            brass,
        )
        path(
            [
                (x - 0.073, y - 0.052, z + 0.141),
                (x + 0.01, y - 0.052, z + 0.238),
                (x + 0.089, y - 0.052, z + 0.283),
            ],
            0.003,
            tan,
        )
        for j in range(4):
            blossom(x - 0.041 + j * 0.033, y - 0.056, z + 0.18 + j * 0.034, 0.019, pink)
    if what == "灯":
        tube(hand, (x, y, z - 0.147), 0.006, brass)
        lathe(
            x,
            y,
            z - 0.27,
            [(-0.15, 0.076), (-0.106, 0.115), (0, 0.141), (0.108, 0.113), (0.15, 0.076)],
            verm,
            24,
        )
        for j in S:
            tube((x, y, z - 0.27 + j * 0.15), (x, y, z - 0.25 + j * 0.15), 0.08, brass, 16)
        tube((x, y, z - 0.42), (x, y, z - 0.562), 0.012, verm)
    if what == "篮":
        path(
            [(x + 0.175 * cos(t), y, z - 0.218 + 0.218 * sin(t)) for t in np.linspace(0, pi, 21)],
            0.009,
            tan,
        )
        lathe(
            x,
            y,
            z,
            [(-0.393, 0), (-0.39, 0.138), (-0.218, 0.191), (-0.203, 0.18), (-0.21, 0.01)],
            tan,
            28,
        )
        for j in range(9):
            h = z - 0.38 + j * 0.02
            tube((x, y, h), (x, y, h + 0.009), 0.145 + 0.005 * j, coir, 28)
        for j in range(21):
            blossom(
                x + U(-0.122, 0.122),
                y + U(-0.085, 0.085),
                z + U(-0.214, -0.13),
                0.034,
                C([pink, pearl, verm]),
            )
    if what == "茶":
        cup(x, y - 0.06, z)
    if what == "伞":
        tube((x, y, z - 0.116), (x, y, z + 1.06), 0.013, tan)
        lathe(x, y, z, [(0.729, 0.626), (0.792, 0.56), (0.927, 0.21), (0.974, 0)], saffron, 36)
        for j in range(24):
            tube(
                (x, y, z + 0.969),
                (x + 0.624 * cos(j * pi / 12), y + 0.624 * sin(j * pi / 12), z + 0.73),
                0.003,
                brass,
            )


def cup(x, y, z):
    lathe(
        x,
        y,
        z,
        [
            (0, 0.04),
            (0.009, 0.069),
            (0.014, 0.036),
            (0.024, 0.028),
            (0.078, 0.056),
            (0.08, 0.051),
            (0.069, 0),
        ],
        pearl,
        24,
    )
    lathe(x, y, z, [(0.069, 0.05), (0.078, 0.05)], blue)


def person(name, position, a, ci, act="闲谈", f=True, parent=None, pose=0):
    P = nodeobj(name, position, a, parent)
    sit = act == "茶"
    P.scale = (U(0.96, 1.046),) * 3
    z = 0.48 if sit else 0.92
    m = C(skin[:2] if f else skin)
    silk = cloth[ci]
    trim = ink if ci != 2 else brass
    robe(f, sit, silk, trim)
    finish("衣身 · " + name, P, (0, 0, z))
    face(f, m, "straw" if act in ["篙", "耙", "扫"] else "guard" if act == "侍立" else "")
    head = finish("转首 · " + name, P, (0, 0, z + 0.522))
    move(head, 2, [pose + 0.113 * sin(i * 1.53 + ci) for i in range(14)])
    move(
        head,
        0,
        [
            0.078 * cos(i * 1.44 + ci) - (0.19 if act in ["篮", "扫", "茶"] else 0.036)
            for i in range(14)
        ],
    )
    for d in S:
        elbow = (d * 0.243, -0.049, 0.169)
        hand = (d * 0.061, -0.25, 0.175)
        if d > 0 and act in ("团扇", "茶", "伞"):
            hand = (0.22, -0.345, 0.301 if act == "茶" else 0.388)
        if d > 0 and act in ("篮", "灯"):
            hand = (0.333, -0.18, 0.052)
        if d > 0 and act == "茶":
            cup(0, -0.043, -0.006)
            china = finish("随腕茶盏", arm, end)
            move(china, 0, [0.42 * (1 - sin(i * 1.56 + ci)) * 0.5 for i in range(26)], 18, 12)
        if d < 0 and act == "闲谈":
            hand = (-0.218, -0.305, 0.36)
        if act in ("篙", "扫", "耙"):
            hand = (d * 0.21, -0.34, 0.32 + d * 0.22)
        shoulder = (0.155 * d, 0, 0.444)
        tube(shoulder, elbow, 0.084, silk, 22, 0.116)
        B(*shoulder, 0.085, 0.087, 0.08, silk)
        B(*elbow, 0.115, 0.117, 0.11, silk)
        finish("上袖", P, (0, 0, z))
        end = Vector(hand) - Vector(elbow)
        tube((0, 0, 0), end * 0.78, 0.113, silk, 22, 0.091)
        tube(end * 0.66, end * 0.803, 0.099, trim, 22, 0.09)
        tube(end * 0.71, end * 0.733, 0.102, brass, 22, 0.098)
        tube(end * 0.8, end, 0.042, m, 14, 0.033)
        B(*end, 0.039, 0.054, 0.037, m)
        if d > 0 and act != "茶":
            prop(end, act)
        arm = finish("执物 · " + act, P, Vector(elbow) + Vector((0, 0, z)))
        if d > 0 and act in ("团扇", "茶", "灯", "篮"):
            amount = {"团扇": 0.23, "茶": 0.42, "灯": 0.058, "篮": 0.066}[act]
            move(arm, 0, [amount * (sin(i * 1.56 + ci) - 1) * 0.5 for i in range(26)], 18, 12)
        if d > 0 and act == "茶":
            cup(0, -0.043, -0.006)
            china = finish("随腕茶盏", arm, end)
            move(china, 0, [0.42 * (1 - sin(i * 1.56 + ci)) * 0.5 for i in range(26)], 18, 12)
        if d < 0 and act == "闲谈":
            move(arm, 0, [0.153 * sin(i * 1.9) for i in range(14)])
    if act in ("篙", "扫", "耙"):
        tube(
            (0.76, -0.34, 1.96),
            (-1.93, -0.34, -0.782) if act == "篙" else (-1.06, -0.34, 0.13),
            0.022,
            tan,
        )
        if act != "篙":
            for j in range(26):
                tube(
                    (-1, -0.34, 0.23),
                    (-1.24 + U(-0.08, 0.08), -0.34 + U(-0.16, 0.16), 0.021),
                    0.012,
                    coir,
                )
        tool = finish("竹篙" if act == "篙" else "扫帚", P)
        pivot = nodeobj("持柄", (0, -0.34, z + 0.32), parent=P)
        tool.parent = pivot
        tool.location = -pivot.location
        vals = [(0.22 if act == "篙" else 0.24) * sin(j * pi / 2) for j in range(26)]
        if act == "篙":
            vals = [min(0.08, v) for v in vals]
        move(pivot, 2, vals, 18, 12)
        for obj in list(P.children):
            if obj.name.startswith("执物"):
                for j, v in enumerate(vals):
                    obj.location.y = -0.049 + sin(v) * (0.21 if obj.location.x > 0 else -0.21)
                    obj.keyframe_insert("location", index=1, frame=18 + 12 * j)
    return P


runfile("villa.py")
runfile("details.py")
runfile("visitors_cameras.py")
