from pathlib import Path

exec(compile((Path(__file__).parent / "core.py").read_text(encoding="utf-8-sig"), "core.py", "exec"))
run("timber.py")
for i, (x, y, z) in enumerate(
    [(275, 260, 0), (275, 260, 0), (414, 257, 0), (414, 215, 4), (72, 100, 0)]
):
    anchors[i].location = (x, -y, z)
for file in ("hai", "zodiac", "great", "hall", "maze", "refine"):
    run(file + ".py")


def zone(name, x=0, y=0, z=0, angle=0):
    global anchor
    group(name)
    anchor = b.data.objects.new(name, None)
    coll.objects.link(anchor)
    anchor.location = (x, -y, z)
    anchor.rotation_euler.z = angle


zone("08 水系 · 三湖与外墙")
box(400, -530, -1.61, 4000, 4000, 1.6, grassmat)
box(430, -615, -0.61, 806, 667, 0.14, water)


def bank(name, points, mat=grassmat, wild=True):
    p = list(zip(*[iter(points)] * 2))
    vs = []
    for (x, y), (X, Y) in zip(p, p[1:] + p[:1]):
        n = ceil(hypot(X - x, Y - y) / 4) if wild else 1
        for j in range(n):
            t = j / n
            v = U(-1.3, 1.3) if j else 0
            vs.append((x + (X - x) * t + v, -y - (Y - y) * t + v, 0))
    add(vs, [tuple(range(len(vs)))], mat)
    for a, c in zip(vs, vs[1:] + vs[:1]):
        beam((*a[:2], -0.44), (*c[:2], -0.44), 1, 1.17, edge)
        if wild:
            for k in range(3):
                v = Vector(a).lerp(Vector(c), k / 3)
                ball(
                    v.x,
                    v.y,
                    U(-0.36, 0.12),
                    U(0.65, 1.51),
                    U(0.67, 1.39),
                    U(0.4, 1.18),
                    C([rock, gray, rock]),
                    0.27,
                )
    o = flush(name)
    o.data.polygons[0].flip() if o.data.polygons[0].normal.z < 0 else None


bank(
    "北岸",
    [
        20,
        196,
        828,
        196,
        829,
        319,
        779,
        350,
        754,
        438,
        734,
        368,
        697,
        396,
        638,
        388,
        608,
        341,
        548,
        374,
        495,
        346,
        409,
        381,
        371,
        353,
        267,
        374,
        317,
        431,
        241,
        374,
        158,
        381,
        108,
        439,
        97,
        386,
        21,
        387,
    ],
)
bank("阵园", [21, 35, 119, 35, 119, 207, 21, 207], grassmat, False)
bank(
    "西堤",
    [
        20,
        368,
        53,
        371,
        74,
        463,
        62,
        521,
        88,
        630,
        66,
        714,
        123,
        753,
        167,
        738,
        242,
        737,
        276,
        764,
        245,
        851,
        164,
        841,
        113,
        899,
        23,
        908,
    ],
)
bank(
    "长堤",
    [
        268,
        406,
        287,
        451,
        282,
        530,
        302,
        568,
        359,
        585,
        318,
        657,
        291,
        716,
        306,
        637,
        272,
        579,
        263,
        511,
        273,
        451,
    ],
)
bank(
    "含经堂岛",
    [
        357,
        590,
        402,
        563,
        525,
        578,
        512,
        685,
        532,
        757,
        525,
        805,
        397,
        878,
        353,
        845,
        276,
        825,
        302,
        774,
        353,
        798,
        377,
        717,
        374,
        645,
        347,
        630,
    ],
)
bank(
    "玲珑馆岛",
    [541, 579, 601, 611, 684, 661, 687, 778, 651, 816, 569, 807, 543, 745, 524, 668, 559, 621],
)
bank(
    "东堤",
    [
        828,
        342,
        838,
        348,
        839,
        964,
        787,
        944,
        727,
        892,
        693,
        894,
        765,
        857,
        762,
        818,
        733,
        771,
        715,
        652,
        765,
        571,
        788,
        511,
        781,
        567,
        817,
        490,
        791,
        419,
    ],
)
bank(
    "狮子林长堤",
    [
        597,
        368,
        608,
        366,
        621,
        527,
        600,
        576,
        622,
        610,
        712,
        643,
        755,
        533,
        765,
        521,
        755,
        582,
        717,
        657,
        635,
        623,
        574,
        606,
        594,
        563,
        607,
        455,
    ],
)
bank("如园北岸", [631, 834, 681, 801, 717, 794, 737, 849, 704, 871, 650, 859])
bank(
    "南宫区",
    [
        24,
        915,
        216,
        911,
        356,
        929,
        489,
        919,
        498,
        903,
        607,
        900,
        663,
        928,
        730,
        927,
        822,
        951,
        837,
        1056,
        646,
        1056,
        644,
        1028,
        374,
        1028,
        359,
        979,
        22,
        978,
    ],
)
bank("大宫门前", [499, 1008, 587, 1008, 587, 1080, 499, 1080], cream, False)
for x, y, R in [(193, 576, 39), (418, 364, 13), (595, 597, 13), (704, 1008, 17)]:
    tube((x, -y, -1), (x, -y, 0.21), R, limestone, 96)
    tube((x, -y, 0.21), (x, -y, 0.32), R - 0.68, cream, 96)
for x, y, X, Y in [
    (19, 36, 19, 978),
    (19, 36, 120, 36),
    (120, 36, 120, 194),
    (120, 194, 333, 194),
    (333, 194, 333, 162),
    (333, 162, 491, 162),
    (491, 162, 491, 194),
    (491, 194, 841, 194),
    (841, 194, 841, 1058),
    (841, 1058, 646, 1058),
    (646, 1058, 646, 1031),
    (646, 1031, 558, 1031),
    (530, 1031, 370, 1031),
    (370, 1031, 370, 980),
    (370, 980, 19, 980),
]:
    for z, w, h, m in [(1.6, 1, 3.3, cream), (3.34, 1.47, 0.25, slate), (0.35, 1.15, 0.7, gray)]:
        beam((x, -y, z), (X, -Y, z), w, h, m)
flush("宫墙 · 灰瓦压顶")


def bridge(x, y, X, Y, h=2):
    n = 30

    def P(t, d=0):
        return (x + (X - x) * t, -y + (y - Y) * t, 0.19 + sin(pi * t) * h + d)

    for i in range(n):
        p, q = P(i / n), P((i + 1) / n)
        beam(p, q, 4.42, 0.39, limestone)
        v = (Vector(q) - Vector(p)).normalized().cross(Vector((0, 0, 1))).normalized()
        for k in S:
            a = Vector(p) + v * 2.06 * k
            c = Vector(q) + v * 2.06 * k
            tube(a, a + Vector((0, 0, 1.14)), 0.097, white)
            for dz in (0.36, 0.95):
                beam(a + Vector((0, 0, dz)), c + Vector((0, 0, dz)), 0.13, 0.13, white)
        if i % 6 == 0:
            box(*p, 1.12, 1.12, 1.1, edge)
            tube((p[0], p[1], -1), p, 0.62, gray)
    flush("白石桥")


for a in [
    (544, 906, 486, 798),
    (385, 775, 255, 785),
    (494, 675, 564, 676),
    (678, 745, 758, 745),
    (230, 829, 237, 929),
    (600, 575, 594, 613),
    (339, 817, 342, 938),
    (654, 805, 666, 847),
    (661, 849, 678, 956),
]:
    bridge(*a)
stamp("banks")
run("east.py")
run("chinese.py")
run("garden.py")
run("view.py")
