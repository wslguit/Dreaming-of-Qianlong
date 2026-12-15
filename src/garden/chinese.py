# Traditional timber compounds
def stairway(x, y, h, w):
    n = ceil(h / 0.16)
    for i in range(n):
        box(x, y - 0.316 * i, h * (1 - i / n) / 2, w, 0.33, h * (1 - i / n), limestone)
    for d in S:
        beam((x + d * w / 2, y, h + 0.1), (x + d * w / 2, y - 0.316 * n, 0.15), 0.28, 0.32, white)


def palace(name, x, y, typ=0, clay=slate, up=1, ang=0):
    zone(name, x, y, 0, ang)
    l, d = [(14, 7), (24, 11), (9, 5), (5, 5), (18, 8)][typ]
    z = [1, 1.65, 0.78, 0.64, 1.3][typ]
    hall(0, 0, z, l, d, up, clay, typ == 3, typ in [1, 4])
    stairway(0, -d / 2 - 1.14, z, l * 0.36)
    if typ in [1, 4]:
        for k in S:
            fence(k * l * 0.19, -d * 0.5 - 1.05, z, k * (l / 2 + 1), -d * 0.5 - 1.05, z)
            fence(k * (l / 2 + 1), -d * 0.5 - 1.05, z, k * (l / 2 + 1), d * 0.5 + 1.05, z)
        box(0, -d / 2 - 0.74, z + 3.18, 3.1, 0.18, 0.96, gold)
        box(0, -d / 2 - 0.85, z + 3.18, 2.99, 0.09, 0.88, blue)
    flush("踏跺 · " + name)


def yard(name, x, y, w, h):
    zone(name, x, y)
    pave(0, 0, 0.014, w, h, 1.68)
    for k in S:
        box(k * w / 2, 0, 1.33, 0.47, h, 2.66, cream)
        box(k * w / 2, 0, 2.72, 0.88, h, 0.27, slate)
        for d in S:
            box(k * (w / 4 + 2.5), d * h / 2, 1.31, w / 2 - 5, 0.48, 2.62, cream)
            box(k * (w / 4 + 2.5), d * h / 2, 2.68, w / 2 - 5, 0.79, 0.27, slate)
        for j in range(int(h / 5)):
            y1 = -h / 2 + j * 5
            for m in [0, 3]:
                tube((k * (w / 2 - m), y1, 0), (k * (w / 2 - m), y1, 3.18), 0.134, red)
            for m in S:
                beam(
                    (k * (w / 2 - 1.52), y1, 3.86),
                    (k * (w / 2 - 1.52) + m * 2.12, y1, 3.15),
                    5.01,
                    0.15,
                    slate,
                )
    flush("粉墙游廊")


zone("18 海岳开襟 · 圆台", 193, 576, 0.32)
for j in range(2):
    R = 29 - 6 * j
    z = j * 2.08
    tube((0, 0, z), (0, 0, z + 2.08), R, limestone, 128)
    for i in range(64):
        if i % 16 in [0, 15]:
            continue

        def rp(i):
            return ((R - 0.25) * cos(i * pi / 32), (R - 0.25) * sin(i * pi / 32), z + 2.08)

        fence(*rp(i), *rp(i + 1))
    for k in range(4):
        for n in range(13):
            q = R + n * 0.32
            box(
                q * cos(k * pi / 2),
                q * sin(k * pi / 2),
                z + (13 - n) * 0.08,
                6 if k % 2 else 0.34,
                0.34 if k % 2 else 6,
                (13 - n) * 0.16,
                white,
            )
flush("双层石台")
for k in range(4):
    a = k * pi / 2
    zone("19 海岳牌楼 " + str(k), 193 + 35 * sin(a), 576 + 35 * cos(a), 0.32, a)
    for x in [-6, -3, 3, 6]:
        h = 6.92 if abs(x) == 3 else 5.47
        tube((x, 0, 0), (x, 0, h), 0.27, red)
        box(x, 0, 0.78, 0.94, 0.96, 1.56, white)
    for x in [-5, 0, 5]:
        h = 6.6 if x == 0 else 5.1
        w = 7 if x == 0 else 3.9
        box(x, 0, h - 0.66, w, 0.52, 1.22, blue)
        for j in [-1, 1]:
            box(x, 0, h - 0.66 + j * 0.52, w, 0.62, 0.104, gold)
    flush("四面坊额")
    for x in [-5, 0, 5]:
        tiles(x, 0, 6.86 if x == 0 else 5.34, 7.59 if x == 0 else 4.42, 2.73, 0.87)
zone("20 海岳开襟 · 三层楼", 193, 576, 4.48)
for j in range(3):
    R = 12.7 - j * 2.47
    z = 5.39 * j
    tube((0, 0, z), (0, 0, z + 0.32), R + 0.62, white, 64)
    for i in range(24):
        a = i * pi / 12

        def pp(t, r, h):
            return r * cos(t), r * sin(t), z + h

        tube(pp(a, R, 0.25), pp(a, R, 4.38), 0.205, red, 14)
        for h, w, c in [(4.13, 0.48, blue), (3.83, 0.12, gold), (0.53, 0.18, jade)]:
            beam(pp(a, R, h), pp(a + pi / 12, R, h), 0.42, w, c)
        if j or i % 6 not in (0, 5):
            fence(*pp(a, R + 0.31, 0.31), *pp(a + pi / 12, R + 0.31, 0.31))
        beam(pp(a, R - 2.25, 2.19), pp(a + pi / 12, R - 2.25, 2.19), 0.24, 3.89, wood)
        for n in range(7):
            t = a + n * pi / 84
            tube(pp(t, R - 2.06, 1.1), pp(t, R - 2.06, 3.92), 0.04, gold)
    H = 6.9 if j == 2 else 1.75

    def eave(t):
        return (R + 2.45) * (1 - t) if j == 2 else R + 2.45 - 5.78 * t

    lathe(
        0,
        0,
        z + 4.35,
        [(H * (0.26 * t + 0.74 * t * t), eave(t)) for t in np.linspace(0, 1, 17)],
        amber if j == 2 else green,
        128,
    )
    for a in np.linspace(0, tau, 240)[:-1]:
        path(
            [pp(a, eave(t), 4.35 + H * (0.26 * t + 0.74 * t * t)) for t in np.linspace(0, 1, 11)],
            0.067,
            amber if j == 2 else green,
            5,
        )
        ball(*pp(a, eave(0), 4.32), 0.089, 0.091, 0.093, gold)
    flush("环廊与攒尖檐 " + str(j + 1))
lathe(
    0, 0, 21.94, [(0, 0.47), (0.4, 0.72), (0.8, 0.37), (1.22, 0.57), (1.74, 0.24), (2.08, 0)], gold, 32
)
flush("鎏金宝顶")
yard("21 含经堂院", 436, 682, 88, 155)
for n, y, t, m in [
    ("含经堂", 711, 1, amber),
    ("淳化轩", 654, 1, green),
    ("蕴真斋", 622, 4, slate),
    ("含经堂宫门", 757, 0, green),
    ("得胜巢", 589, 2, slate),
]:
    palace("21 " + n, 436, y, t, m)
for k in S:
    for i in range(4):
        palace("22 东西配殿 " + str(k) + " " + str(i), 436 + 29 * k, 628 + i * 31, 0, slate, 1, pi / 2)
yard("23 南宫院", 544, 966, 65, 121)
palace("23 长春园大宫门", 544, 1028, 4, amber)
palace("23 澹怀堂", 544, 945, 1, amber)
for k in S:
    palace("23 朝房" + str(k), 544 + k * 23, 984, 0, slate, 1, pi / 2)
for name, x, y in [("24 思永斋", 208, 787), ("25 玉玲珑馆", 631, 737), ("26 如园", 745, 1004)]:
    yard(name + "院", x, y, 63, 66)
    palace(name, x, y - 13, 4, green, 2 if x == 208 else 1)
    palace(name + "南榭", x, y + 25, 0)
    for k in S:
        palace(name + "配楼" + str(k), x + k * 22, y + 6, 2, slate, 1, pi / 2)
for i, (n, x, y, t, u) in enumerate(
    [
        ("茜园", 239, 944, 0, 1),
        ("茜园水榭", 278, 935, 2, 1),
        ("延清堂", 686, 983, 0, 1),
        ("含碧楼", 780, 1040, 0, 2),
        ("鉴园", 806, 850, 0, 2),
        ("大东门", 836, 681, 0, 1),
        ("七孔闸", 826, 376, 2, 1),
        ("狮子林纳景堂", 675, 379, 0, 1),
        ("延景楼", 705, 328, 0, 2),
        ("清閟阁", 716, 361, 2, 2),
        ("泽兰堂", 418, 350, 0, 1),
        ("翠交轩", 417, 369, 2, 1),
        ("宝相寺", 331, 331, 0, 2),
        ("法慧寺", 232, 338, 4, 1),
        ("法慧寺南殿", 232, 358, 0, 1),
        ("水亭", 595, 597, 3, 1),
        ("竹亭", 246, 261, 3, 1),
        ("映清斋", 658, 755, 2, 1),
        ("芳辉楼", 658, 849, 2, 2),
        ("东岸小亭", 803, 620, 3, 1),
    ]
):
    palace("27 " + n, x, y, t, green if i % 3 else slate, u, pi / 2 if i in (5, 6) else 0)
stamp("timber")
