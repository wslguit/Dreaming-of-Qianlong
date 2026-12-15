from pathlib import Path

exec(compile((Path(__file__).parent / "botany.py").read_text("utf8"), "botany.py", "exec"), globals())


def canopy(mode):
    p = Vector((0, 0, -0.36))
    for i in range(9):
        q = p + vec(i * 0.73, 0.19, 0.61)
        twig(p, q, 0.33 - i * 0.031, 0.302 - i * 0.031)
        p = q
        if i < 2:
            continue
        for d in range(3):
            a = i * 2.4 + d * 2.09
            length = (3.8 - 0.32 * i) * U(0.86, 1.23)
            m = p + vec(a, length * 0.55, U(0.09, 0.74))
            twig(p, m, 0.109, 0.068)
            for j in range(4):
                th = a + U(-0.77, 0.77)
                o = m + vec(th, length * 0.53, U(0.1, 1.15))
                twig(m, o, 0.054, 0.023)
                for l in range(4):
                    angle = th + U(-1.64, 1.64)
                    u = o + vec(angle, U(0.32, 0.91), U(-0.19, 0.55))
                    twig(o, u, 0.023, 0.007)
                    if mode == 0:
                        cluster(u, 0.59, pine, 115, 0.115)
                        for k in range(3):
                            cluster(u + vec(angle + k * 2, 0.29, 0.13), 0.31, pine, 30, 0.083)
                    if mode == 1:
                        cluster(u, 0.43, will, 39, 0.104)
                        L = U(1.2, min(4.9, u.z + 0.1))
                        v = u
                        for k in range(1, 16):
                            f = k / 15
                            w = (
                                u
                                + vec(angle, sin(f * 2.4) * 0.44, -L * f)
                                + Vector((0.31 * f * f, 0, 0))
                            )
                            twig(v, w, 0.009, 0.005)
                            for side in S:
                                P = v.lerp(w, U(0.02, 0.97))
                                A = angle + side * 1.47 + U(-0.45, 0.45)
                                B = P + vec(A, 0.098, -0.163)
                                D = vec(A + pi / 2, 0.024, 0)
                                add(
                                    [P, P.lerp(B, 0.45) + D, B, P.lerp(B, 0.47) - D],
                                    [(0, 1, 2), (0, 2, 3)],
                                    C(will[1:]),
                                )
                            v = w
                    if mode >= 2:
                        cluster(u, 0.51, leaf if mode == 2 else redleaf, 92, 0.092)
                        if mode == 2:
                            cluster(u + vec(angle, 0.19, 0.16), 0.35, bloom, 39, 0.066)
    return flush(["虬松", "垂柳", "海棠", "丹枫"][mode], True)


group("30 林泉 · 松柳与海棠")
species = [canopy(i) for i in [0, 1, 2, 3, 0, 1]]
for o in list(s.objects):
    if o.type == "MESH" and o.data.name.startswith("远树"):
        o.data = C([species[j] for j in [0, 0, 4, 4, 1, 5, 3, 2]])
        o.scale *= 1.42
stamp("trees")


def flowers():
    for j in range(36):
        t = U(0, tau)
        p = vec(t, U(0.1, 1.6), 0)
        q = p + vec(t, 0.18, U(0.26, 0.8))
        tube(p, q, 0.009, leaf[1], 4)
        cluster(q, 0.281, leaf, 52, 0.093)
        for k in range(2):
            pt = q + vec(k * pi, 0.112, 0.206)
            for l in range(12):
                a = l * 2.4
                P = pt + vec(a, 0.063, 0.016)
                D = vec(a + pi / 2, 0.032, 0)
                add([pt, P + D, pt + vec(a, 0.098, 0.059), P - D], [(0, 1, 2, 3)], C(bloom))
            ball(*pt, 0.031, 0.031, 0.045, yellow)
    return flush("庭前芍药", True)


flower = flowers()


def bed():
    for j in range(125):
        a = U(0, tau)
        q = vec(a, U(0.14, 2), 0)
        for l in range(6):
            t = a + l * 1.17
            v = vec(t, 0.029, 0)
            add(
                [q - v, q + v, q + vec(t + pi * 0.5, U(0.16, 0.37), U(0.18, 0.54))],
                [(0, 1, 2)],
                C(will),
            )
    for i in range(9):
        p = vec(i * 0.74, U(0.36, 1.77), 0)
        ball(*p, 0.39, 0.29, 0.25, rock, 0.28)
        cluster(p + Vector((0, 0, 0.29)), 0.44, leaf, 110, 0.123)
    return flush("阶草山石", True)


grass = bed()


def pond():
    for j in range(61):
        a = U(0, tau)
        p = vec(a, sqrt(U(0, 1)) * 4.3, 0.009)
        R = U(0.21, 0.52)
        c = C(lotus)
        for k in range(20):

            def edge(t):
                return p + vec(t, R, 0.08 + 0.034 * sin(5 * t))

            add([p, edge(k * pi / 10), edge((k + 1) * pi / 10)], [(0, 1, 2)], c)
        if j % 7:
            continue
        q = p + Vector((0, 0, U(0.46, 1.04)))
        tube(p, q, 0.012, lotus[1], 6)
        for n in range(18):
            t = n * 2.4
            v = q + vec(t, 0.107, 0.093)
            D = vec(t + pi / 2, 0.067, 0)
            add(
                [q, v + D, q + vec(t, 0.18 - n * 0.006, 0.14 + n * 0.008), v - D, v],
                [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                C(bloom[2:]),
            )
        ball(*q, 0.06, 0.06, 0.094, yellow)
    return flush("荷叶 · 粉荷", True)


lot = pond()
group("31 林泉 · 曲岸荷塘")
for x, y, X, Y, dx, dy in [
    (91, 614, 108, 691, 12, -1),
    (140, 720, 222, 706, 0, -10),
    (269, 621, 251, 691, -10, 0),
    (115, 465, 213, 406, 8, 11),
    (327, 453, 361, 530, 13, -6),
    (464, 523, 530, 530, 0, -12),
    (472, 408, 521, 394, 0, 8),
    (209, 870, 274, 870, 0, 7),
    (376, 891, 440, 883, 1, 9),
    (572, 845, 632, 891, 0, 6),
    (640, 445, 700, 412, 0, 10),
    (741, 492, 733, 538, -13, 0),
]:
    for i in range(11):
        put(
            lot,
            x + (X - x) * i / 10 + U(-4, 4) + dx,
            y + (Y - y) * i / 10 + U(-4, 4) + dy,
            -0.534,
            U(0.86, 1.41),
        )
for x, y, X, Y in [
    (143, 745, 245, 747),
    (83, 602, 89, 689),
    (277, 543, 283, 595),
    (372, 590, 479, 573),
    (446, 364, 487, 340),
    (303, 551, 336, 573),
    (352, 829, 426, 852),
    (247, 840, 159, 830),
    (657, 630, 679, 649),
    (706, 854, 650, 852),
    (626, 938, 684, 950),
    (121, 915, 240, 926),
    (549, 763, 565, 799),
    (622, 419, 620, 521),
    (335, 405, 351, 472),
]:
    if x in (303, 335):
        continue
    for j in range(12):
        t = j / 12
        px = x + t * (X - x)
        B = y + t * (Y - y)
        if j % 3 == 0:
            put(C([species[1], species[5], species[0]]), px, B, 0, U(1.34, 2.04))
        for k in range(4):
            put(C([grass, grass, flower]), px + U(-5, 5), B + U(-5, 5), 0, U(0.8, 1.86))
group("32 院落 · 花木与陈设")
for x, y, w, h in [
    (436, 682, 88, 155),
    (544, 966, 65, 121),
    (208, 787, 63, 66),
    (631, 737, 63, 66),
    (745, 1004, 63, 66),
]:
    for d in S:
        for k in S:
            X = x + d * (w / 2 + 6)
            Y = y + k * h * 0.31
            put(C(species), X, Y, 0, 1.62)
            for j in range(5):
                put(flower, X + U(-3, 3), Y + U(-4, 4))
        for j in range(12):
            put(grass, x + d * (w * 0.5 + 2.5), y + h * (j / 12 - 0.48), 0, 1.35)
        for j in range(3):
            X = x + d * (w * 0.5 + 7)
            Y = y + (j - 1) * h * 0.4
            put(species[2 if j == 1 else 4], X, Y, 0, 1.41)
for x, y in [
    (544, 980),
    (436, 683),
    (436, 735),
    (631, 747),
    (208, 796),
    (745, 1013),
    (414, 288),
    (70, 302),
    (414, 237),
]:
    for d in S:
        for i in range(5):
            put(flower, x + d * 12 + U(-2, 2), y + U(-1.67, 1.67), 0.67, 0.83)
for x, y in [
    (436, 639),
    (436, 712),
    (544, 951),
    (544, 1012),
    (208, 806),
    (631, 757),
    (745, 1025),
    (70, 309),
    (414, 274),
    (260, 270),
]:
    for d in S:
        X = x + d * 8.5
        lathe(
            X,
            -y,
            0,
            [
                (0, 0.74),
                (0.28, 0.74),
                (0.36, 0.55),
                (0.54, 0.46),
                (0.71, 0.69),
                (1.32, 0.86),
                (1.51, 0.76),
                (1.59, 0.96),
                (1.69, 0.95),
                (1.7, 0),
            ],
            glaze,
            32,
        )
        for z in (0.38, 1.63):
            lathe(
                X, -y, z, [(0, 0.56 if z < 1 else 0.974), (0.064, 0.56 if z < 1 else 0.974)], gold, 32
            )
        put(flower, X, y, 1.64, 0.61)
flush("青釉花缸")
for x, y, X, Y in [
    (67, 217, 126, 218),
    (156, 282, 208, 282),
    (259, 222, 325, 222),
    (371, 277, 368, 222),
    (455, 279, 458, 223),
    (496, 282, 594, 282),
    (627, 228, 792, 228),
    (612, 315, 786, 318),
    (116, 329, 222, 312),
    (579, 929, 583, 1019),
    (485, 620, 484, 771),
    (398, 765, 393, 798),
    (49, 307, 49, 330),
    (92, 302, 92, 329),
]:
    for j in range(15):
        t = j / 15
        px = x + (X - x) * t
        B = y + (Y - y) * t
        if j % 4 == 0:
            put(C([species[0], species[2], species[4]]), px, B, 0, U(0.88, 1.52))
        put(C([grass, flower]), px, B, 0, U(1.15, 1.67))
stamp("planting")


exec((root / "barge.py").read_text(encoding="utf-8-sig"))
