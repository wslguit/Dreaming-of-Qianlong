site(5)
walls = """M7 631V0H312Q346 -32 385 0H697V631 M697 671V1050H361V1028Q385 1018 391 995H624 M7 667V1050H330V1028Q305 1018 300 995H66
M40 126V32H292 M40 99H205 M71 66H216Q238 66 238 78V114Q238 130 216 130H40V252H290Q355 172 424 252H664
M72 160H219Q237 160 237 180V207Q237 222 219 222H72 M40 191H192 M40 283H272V252
M433 32H646Q667 32 667 52V98H526 M632 69H541 M697 131H520 M477 205V210Q477 222 493 222H664
M40 314H290Q355 250 424 314H494 M539 314H697 M384 283H664
M144 345H278Q351 440 426 345H554 M160 376H260 M443 376H536
M7 416L73 498V587 M40 515V631 M7 631H79Q81 607 102 587V474
M67 409H99L161 447 M67 409L40 380V370L67 343H102L129 370V407H323
M376 407H568V370L596 343H639L663 370V640 M663 410L637 439H600L574 469V607Q620 647 574 698V789L494 868H190L174 844L119 884V932L92 959H56L35 937
M7 667H106Q105 632 130 606V514L204 438H483L505 457L484 470L543 519V606C543 654 481 654 481 593Q426 575 417 532
M106 667Q106 684 130 699V796 M322 470H216L161 528V601C161 647 227 647 227 589Q277 589 289 532
M322 501H233L190 544V606 M375 470H484 M375 501H465L513 538V612
M316 532Q316 585 258 610V679 M258 694Q307 713 316 781H282Q269 734 228 720C228 656 163 656 163 700V765L210 839H317
M388 532Q388 585 450 610V685Q393 717 391 781H422Q432 722 474 712C474 653 540 653 540 696V780L480 839H385
M194 700V762L229 811H316 M510 697V764L466 811H385 M512 640V665
M608 474V591Q667 646 600 712V833 M635 474V583 M630 720V833 M7 858L45 832H129L177 791 M36 800V718L54 697H83L101 718V832 M68 732V832
M649 674V1000Q649 1023 629 1023H409 M649 895L626 872H593L567 842 M649 936L626 961H591L562 936V898L533 870
M95 865H58L34 890V1002Q34 1023 52 1023H275 M34 959H197 M488 961H649
M154 901H529 M154 931H281 M405 931H529 M239 961H298Q342 910 386 961H446"""
pave(0, 0, 0, 60.5, 90.5, 1.52)
flush("阵内铺地")
paths = []
for row in walls.splitlines():
    for sub in row.split("M")[1:]:
        tokens = re.findall(r"[A-Z]|-?\d+", sub)
        p = []

        def pair():
            return Vector((float(tokens.pop(0)), float(tokens.pop(0))))

        q = pair()
        p.append(q)
        while tokens:
            cmd = tokens.pop(0)
            a = q.copy()
            if cmd == "L":
                q = pair()
            if cmd == "V":
                q = Vector((a.x, float(tokens.pop(0))))
            if cmd == "H":
                q = Vector((float(tokens.pop(0)), a.y))
            if cmd in "QC":
                c = pair()
                e = pair()
                q = pair() if cmd == "C" else e
                for j in range(1, 9):
                    t = j / 9
                    u = 1 - t
                    p.append(
                        a * u * u + 2 * c * t * u + e * t * t
                        if cmd == "Q"
                        else a * u**3 + 3 * t * u * u * c + 3 * t * t * u * e + t**3 * q
                    )
            p.append(q)
        paths.append([Vector(((x - 352) * 59 / 690, (525 - y) * 89 / 1050, 0)) for x, y in p])
for n, p in enumerate(paths):
    for a, c in zip(p, p[1:]):
        v = (c - a).normalized()
        for w, h, z, m in [
            (0.47, 0.19, 0.095, limestone),
            (0.37, 0.91, 0.645, cream),
            (0.448, 0.086, 1.097, shade),
            (0.502, 0.122, 1.176, white),
        ]:
            beam(a - v * 0.069 + Vector((0, 0, z)), c + v * 0.069 + Vector((0, 0, z)), w, h, m)
        for i in range(int((c - a).length / 0.61)):
            u = a + v * (i + 0.5) * 0.61
            for k in S:
                q = u + Vector((-v.y, v.x, 0)) * 0.192 * k
                pts = [
                    q + v * dx + Vector((0, 0, z))
                    for dx, z in [(-0.29, 0.638), (0, 0.96), (0.29, 0.638), (0, 0.312), (-0.29, 0.638)]
                ]
                path(pts, 0.026, white, 5)
                ball(q.x, q.y, 0.638, 0.079, 0.079, 0.079, shade)
    for q in [p[0], p[-1]]:
        box(q.x, q.y, 0.678, 0.536, 0.536, 1.356, white)
        lathe(q.x, q.y, 1.34, [(0, 0.19), (0.13, 0.147), (0.31, 0.239), (0.37, 0.252), (0.4, 0)], green)
        for j in range(10):
            a = j * 2.4
            ball(
                q.x + 0.15 * cos(a),
                q.y + 0.15 * sin(a),
                1.77 + 0.083 * sin(j),
                0.097,
                0.095,
                0.093,
                amber,
            )
    if n % 6 == 0 or n == len(paths) - 1:
        flush("雕砖阵墙 %02d" % n)
for d in S:
    for x, y in [
        (d * 1.36, -44.5),
        (d * 1.69, 44.4),
        (-29.5, -10.56 + d * 1.46),
        (29.5, -10.67 + d * 1.63),
    ]:
        box(x, y, 1.41, 0.82, 0.82, 2.82, cream)
        corn(x, y, 2.88, 0.86, 0.86)
        fin(x, y, 2.99, 1.11)
flush("门柱")
Y = -125 * 89 / 1050
for j in range(7):
    tube((0, Y, 0.175 * j), (0, Y, 0.175 * (j + 1)), 5.31 - j * 0.277, white, 96)


def point(i, R, z):
    a = (i + 0.5) * pi / 4
    return R * cos(a), Y + R * sin(a), z


for j in range(8):
    x, y, _ = point(j, 2.82, 0)
    pillar(x, y, 1.225, 4.36, 0.264)
    if j not in (1, 3, 5, 7):
        fence(*point(j, 3.41, 1.225), *point(j + 1, 3.41, 1.225))
    for z, h, w in [(5.58, 0.36, 0.61), (5.87, 0.26, 0.71), (6.06, 0.14, 0.83)]:
        beam(point(j, 2.82, z), point(j + 1, 2.82, z), w, h, white)
    p = Vector(point(j, 2.82, 4.44))
    q = Vector(point(j + 1, 2.82, 4.44))
    for h in (0, 0.14):
        path(
            [
                p.lerp(q, 0.5 - 0.5 * cos(t)) + Vector((0, 0, 0.92 * sin(t) + h))
                for t in np.linspace(0, pi, 24)
            ],
            0.11,
            white,
            10,
        )
    fin(x, y, 6.11, 0.794)
lathe(0, Y, 6.09, [(2.22 * sin(t), 2.74 * cos(t)) for t in np.linspace(0, pi / 2, 33)], green, 64)
for j in range(16):
    a = j * pi / 8
    path(
        [
            (2.74 * cos(t) * cos(a), Y + 2.74 * cos(t) * sin(a), 6.095 + 2.22 * sin(t))
            for t in np.linspace(0, pi / 2, 28)
        ],
        0.059,
        gold,
        8,
    )
fin(0, Y, 8.28, 1.39)
flush("圆台八方亭 · 肋穹顶")
