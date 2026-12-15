# Ornament in the porcelain shader, wrapped around the glaze in cylindrical coordinates.
# Paint in the local surface plane. UVs are continuous over the front of the small pot.
def plum_porcelain():
    rng = np.random.default_rng(3246)
    sz = 2048
    width = sz
    height = 768
    tex = np.zeros((height, width, 4), "f")
    # u from 0 to 1 around the circumference; v from 0 to 1 over 0.14 m.
    # Coordinates below are millimetres in the tangent plane.
    bark = (0.028, 0.032, 0.022)
    bark2 = (0.092, 0.061, 0.021)
    sprig = (0.033, 0.103, 0.077)
    blossom = (0.80, 0.707, 0.558)
    pink = (0.338, 0.058, 0.041)
    cinnabar = (0.431, 0.096, 0.056)
    gold = (0.765, 0.433, 0.121)

    def stamp(cx, cy, w, h, theta, c, alpha, fade=0.15):
        px = width / 480
        py = height / 140
        cx = width * 0.5 + cx * px
        cy *= py
        r = max(w, h) * max(px, py) + 2
        x0 = max(0, int(cx - r))
        y0 = max(0, int(cy - r))
        x1 = min(width, int(cx + r) + 2)
        y1 = min(height, int(cy + r) + 2)
        if x1 <= x0 or y1 <= y0:
            return
        ys, xs = np.mgrid[y0:y1, x0:x1]
        dx = (xs - cx) / px
        dy = (ys - cy) / py
        a = (dx * cos(theta) + dy * sin(theta)) / w
        b1 = (-dx * sin(theta) + dy * cos(theta)) / h
        radial = np.sqrt(a * a + b1 * b1)
        opacity = np.clip((1 - radial) / fade, 0, 1) * alpha
        block = tex[y0:y1, x0:x1]
        block[:, :, :3] = (
            block[:, :, :3] * (1 - opacity[:, :, None])
            + np.asarray(c)[None, None, :] * opacity[:, :, None]
        )
        block[:, :, 3] = 1.0 - (1.0 - block[:, :, 3]) * (1.0 - opacity)

    def line(ps, ws, color):
        for (x, y), (u, v), r, q in zip(ps, ps[1:], ws, ws[1:]):
            n = max(2, int(math.hypot(u - x, v - y) * 3.4))
            for t in np.linspace(0, 1, n):
                rad = max(0.22, r * (1 - t) + q * t)
                stamp(x + (u - x) * t, y + (v - y) * t, rad, 0.84 * rad, 0.2, color, 0.88, 0.33)

    def petals(x, y, sz0, colors, open):
        rot = rng.uniform(0, 6)
        for j in range(5 if open else 3):
            a = j * tau / 5 + rot + rng.normal() * 0.105
            rr = sz0 * rng.uniform(0.90, 1.10)
            x0 = x + cos(a) * rr * 0.49
            y0 = y + sin(a) * rr * 0.49
            stamp(x0, y0, 0.58 * rr, 0.415 * rr, a, bark2, 0.85)
            stamp(x0, y0, 0.533 * rr, 0.373 * rr, a, colors, 0.934)
            stamp(
                x0 + 0.084 * rr * cos(a),
                y0 + 0.084 * rr * sin(a),
                rr * 0.382,
                rr * 0.253,
                a,
                tuple(min(1, c * 1.34) for c in colors),
                0.503,
                0.471,
            )
        stamp(x, y, 0.194 * sz0, 0.171 * sz0, 0.21, cinnabar, 0.82)
        if open:
            for j in range(8):
                a = j * tau / 8 + rot
                rad = sz0 * rng.uniform(0.18, 0.382)
                line([(x, y), (x + rad * cos(a), y + rad * sin(a))], [0.16, 0.165], bark2)
                stamp(x + rad * cos(a), y + rad * sin(a), 0.342, 0.31, 0, gold, 0.98)

    def leaves(x, y, angle, mag):
        for i in range(3):
            ang = angle + 0.47 * i - 0.47
            L = rng.uniform(3.2, 6.3) * mag
            x0 = x + L * cos(ang)
            y0 = y + L * sin(ang)
            stamp(x0, y0, L, L * 0.23, ang, sprig, 0.83, 0.19)
            line([(x, y), (x0 + 0.5 * L * cos(ang), y0 + 0.5 * L * sin(ang))], [0.166, 0.043], gold)

    # A broken S-shaped branch, small spurs, spare underpainting, uneven buds.
    for sign in [1, -1]:
        shift = 0 if sign > 0 else 235

        def branch(points, widths):
            P = [(shift + x * sign, y) for x, y in points]
            line(P, widths, bark)
            line([(x + 0.25, y + 0.4) for x, y in P], [w * 0.42 for w in widths], bark2)

        branch(
            [
                (-131, 30),
                (-113, 38),
                (-87, 40),
                (-76, 49),
                (-65, 49),
                (-38, 71),
                (-26, 73),
                (-17, 78),
                (-2, 76),
                (14, 87),
                (19, 96),
            ],
            [3.1, 2.2, 2.7, 2, 1.87, 1.564, 1.4, 1.32, 1.03, 0.625, 0.15],
        )
        branch(
            [(-67, 48), (-42, 44), (-30, 48), (-19, 48), (-9, 39), (0, 37), (9, 42), (20, 40)],
            [1.6, 1.1, 1.05, 0.83, 0.65, 0.54, 0.38, 0.19],
        )
        branch([(-53, 58), (-43, 72), (-46, 83), (-38, 95), (-26, 100)], [0.96, 0.79, 0.61, 0.43, 0.28])
        branch([(-4, 77), (9, 68), (25, 65), (39, 55), (60, 58)], [0.88, 0.73, 0.58, 0.4, 0.15])
        branch([(102, 36), (82, 46), (63, 46), (53, 37), (43, 36)], [1.32, 0.94, 0.674, 0.41, 0.23])
        for x, y, a in [
            (-63, 49, 1.94),
            (-36, 72, 1.23),
            (-19, 47, 1.67),
            (-8, 77, 2.07),
            (16, 68, 1.44),
            (38, 55, -0.77),
            (65, 45, -0.24),
            (-83, 43, 0.91),
        ]:
            leaves(x * sign + shift, y, a, rng.uniform(0.74, 0.94))
        for x, y, rad, c in [
            (-95, 43, 5, pink),
            (-67, 57, 6, blossom),
            (-49, 85, 5.7, pink),
            (-37, 93, 5.1, blossom),
            (-39, 61, 5.3, blossom),
            (-30, 76, 6.7, cinnabar),
            (-21, 85, 4.36, blossom),
            (-17, 72, 6.65, pink),
            (-8, 78, 3.26, blossom),
            (7, 86, 6.2, blossom),
            (21, 96, 3.19, cinnabar),
            (20, 66, 6.4, pink),
            (32, 64, 4.6, blossom),
            (46, 58, 3.8, cinnabar),
            (-18, 47, 5.8, blossom),
            (1, 39, 4.8, pink),
            (54, 42, 5.7, blossom),
            (65, 49, 4.2, pink),
        ]:
            petals(shift + x * sign, y, rad, c, rad > 3.6)
            if rng.random() < 0.7:
                dx = rad * rng.uniform(0.94, 1.8)
                dy = rad * rng.uniform(-0.9, 1.4)
                line([(shift + x * sign, y), (shift + x * sign + dx, y + dy)], [0.24, 0.14], bark)
                petals(shift + x * sign + dx, y + dy, rad * 0.42, c, False)
    arr = np.clip(tex, 0, 1)
    # Subtle mineral speckling in the filled areas, baked into an internal packed data block.
    arr[:, :, :3] *= (1 + rng.normal(0, 0.03, (height, width, 1))).astype("f")
    arr[:, :, :3] = np.clip(arr[:, :, :3] / np.maximum(arr[:, :, 3:4], 0.011), 0, 1)
    im = b.data.images.new(
        "天青 · 折枝梅釉彩", width=width, height=height, alpha=True, float_buffer=False
    )
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.ascontiguousarray(arr.astype("f")).ravel())
    im.update()
    im.pack()
    pot = b.data.objects["小执壶 · 天青"]
    pot.location.x -= 0.036
    m = ma["天青小开片"].copy()
    m.name = "天青 · 白梅描金"
    for slot in pot.material_slots:
        if slot.material.name == "天青小开片":
            slot.material = m
    me = pot.data
    uv = me.uv_layers.new(name="折枝釉彩")
    coords = np.empty(len(me.loops) * 2, "f")
    for face in me.polygons:
        vals = []
        for k in face.loop_indices:
            p = me.vertices[me.loops[k].vertex_index].co
            x = p.x - 1299.698
            y = p.y - 1.323
            z = p.z - 2.245
            vals.append((k, 0.5 + atan2(x, -y) / tau, z / 0.14 if hypot(x, y) < 0.092 else -0.21))
        seam = max(a[1] for a in vals) - min(a[1] for a in vals) > 0.5
        for k, u, v in vals:
            coords[2 * k : 2 * k + 2] = (u + int(seam and u < 0.5), v)
    uv.data.foreach_set("uv", coords)
    t = m.node_tree
    q = shader(m)
    tex = t.nodes.new("ShaderNodeTexImage")
    tex.image = im
    tex.extension = "CLIP"
    ump = t.nodes.new("ShaderNodeUVMap")
    ump.uv_map = "折枝釉彩"
    t.links.new(ump.outputs[0], tex.inputs[0])
    mix = t.nodes.new("ShaderNodeMixRGB")
    t.links.new(tex.outputs[1], mix.inputs[0])
    t.links.new(q.inputs["Base Color"].links[0].from_socket, mix.inputs[1])
    t.links.new(tex.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], q.inputs["Base Color"])
    q.inputs["Coat Weight"].default_value = 0.365
    q.inputs["Coat Roughness"].default_value = 0.087


plum_porcelain()


def bindings():
    book = b.data.objects["线装书"]
    book.location.z -= 0.0069
    # Bring the signature to the silk rather than casting a rectangular shadow from a floating object.
    for ob in book.children:
        if ob.name.startswith("书签 · "):
            ob.location.z -= 0.00362
        if ob.name.startswith("绢签"):
            for vert in ob.data.vertices:
                if vert.co.z > 0.146:
                    vert.co.z -= 0.00364
    w = Work()
    silk = mat("线装 · 米色丝线", (0.585, 0.408, 0.211), 0.59)
    umber = mat("线装 · 茶墨", (0.084, 0.044, 0.019), 0.58)
    blue = mat("线装 · 织锦暗花", (0.016, 0.041, 0.071), 0.51)
    thread = mat("线装 · 金绦", (0.349, 0.214, 0.091), 0.47, 0.49)
    oxid = mat("线装 · 朱文", (0.294, 0.029, 0.013), 0.57)
    # Impressed ruling and corner key fret on blue damask.
    for layer in range(3):
        z = 0.0495 + 0.048 * layer
        oy = layer * 0.016
        for j in range(2):
            r = 0.197 - 0.0033 * j
            d = 0.14 - 0.0033 * j
            pts = [
                (x + 0.006, y + oy, z + 0.00005)
                for x, y in [(-r, -d), (r, -d), (r, d), (-r, d), (-r, -d)]
            ]
            for p, q in zip(pts, pts[1:]):
                w.tube([p, q], 0.00048 if not j else 0.000283, thread, 7)
        for side in [-1, 1]:
            for sign in [-1, 1]:
                points = [
                    (0, 0.029),
                    (0.006, 0.029),
                    (0.006, 0.006),
                    (0.022, 0.006),
                    (0.022, 0.017),
                    (0.012, 0.017),
                    (0.012, 0.011),
                    (0.016, 0.011),
                ]
                w.tube(
                    [
                        (0.006 + sign * (0.193 - x), oy + side * (0.136 - y), z + 0.00007)
                        for x, y in points
                    ],
                    0.00061,
                    thread,
                    8,
                )
                w.tube(
                    [
                        (0.006 + sign * (0.193 - x), oy + side * (0.136 - y), z + 0.00008)
                        for x, y in [(0.028, 0), (0.028, 0.025), (0.01, 0.025)]
                    ],
                    0.00059,
                    thread,
                    8,
                )
        for j in range(5):
            y = -0.13 + oy + 0.063 * j
            w.ball((-0.182, y, z), (0.0027, 0.0027, 0.00052), umber, 12)
            if j < 4:
                w.tube([(-0.182, y, z + 0.00043), (-0.182, y + 0.063, z + 0.00043)], 0.00112, silk, 7)
        # Fine uncoated paper fibres extend the page block along its leading edge.
        rng = random.Random(800 + layer)
        for j in range(15):
            x = 0.190 + rng.uniform(-0.003, 0.008)
            h = 0.0036 + 0.048 * layer + j * 0.0024
            w.tube(
                [(-0.196, oy - 0.14586, h), (0.068, oy - 0.1468, h + 0.00026), (x, oy - 0.14586, h)],
                0.000215,
                silk,
                6,
            )
    for off in [0.018, 0.0169]:
        w.tube(
            [
                (0.138 + x, 0.036 + y, 0.14615)
                for x, y in [(-off, -0.104), (off, -0.104), (off, 0.104), (-off, 0.104), (-off, -0.104)]
            ],
            0.000296,
            umber,
            6,
        )
    # Small cinnabar rosette below the last character.
    for j in range(2):
        w.tube(
            [
                (0.138 + (0.005 + j * 0.0012) * cos(t), -0.056 + (0.005 + j * 0.0012) * sin(t), 0.14628)
                for t in np.linspace(0, tau, 32)
            ],
            0.000362,
            oxid,
            7,
        )
    for j in range(6):
        a = j * tau / 6
        w.tube(
            [(0.138 + 0.0042 * cos(a), -0.056 + 0.0042 * sin(a), 0.14628), (0.138, -0.056, 0.14628)],
            0.000623,
            oxid,
            8,
        )
    w.finish("绫面 · 回纹与钤印", book)
    # A fine silk bookmark, bound under the upper board, drapes over the actual page edge.
    cloth = mat("书绦 · 绛红", (0.214, 0.012, 0.005), 0.52)
    shader(cloth).inputs["Sheen Weight"].default_value = 0.36
    w = Work()
    coords = [
        (-0.107, 0.101),
        (-0.125, 0.102),
        (-0.137, 0.1018),
        (-0.141, 0.098),
        (-0.143, 0.096),
        (-0.147, 0.078),
        (-0.152, 0.059),
        (-0.157, 0.050),
        (-0.162, 0.026),
        (-0.168, 0.008),
        (-0.184, 0.0019),
        (-0.210, 0.0014),
    ]
    pts = []
    faces = []
    for i, (y, z) in enumerate(coords):
        x = 0.039 + 0.007 * cos(i * 0.54)
        for k in range(9):
            u = k / 8 - 0.5
            pts.append((x + 0.017 * u, y - 0.0017 * sin(u * 5.37), z + 0.0011 * cos(u * 6.46)))
            g = len(pts) - 1
            if i and k:
                faces.append((g - 10, g - 9, g, g - 1))
    w.add(pts, faces, cloth)
    for k in [1, 7]:
        w.tube(pts[k::9], 0.000348, thread, 7)
    w.finish("线装 · 锦带", book)


bindings()
