group("72 · 水法 · 雕铜")
r.seed(741)
# Glazing: the broad reflection of the sky takes precedence over tint differences.
for j, mat in enumerate(panes):
    q = shader(mat)
    q.inputs["Roughness"].default_value = 0.156 + 0.032 * sin(j)
    q.inputs["Metallic"].default_value = 0.51 + 0.047 * sin(j)
    q.inputs["Coat Weight"].default_value = 0.43
    q.inputs["Base Color"].default_value = color(["354049", "36424d", "353f42"][j % 3])
    q.inputs["Emission Strength"].default_value = 0.046 + 0.014 * sin(j)
    q.inputs["Emission Color"].default_value = (0.45, 0.51, 0.59, 1)
# Local stone facing behind the carved scallop and console ledges.
skin(-3.25, 3.25, -6.685, 0.12, 4.98, 0.318, 0.724, blocks, 0.083)
frieze(0, -6.78, 4.86, 6.45, 0.24)
for d in S:
    for j in range(16):
        zz = 0.32 + 0.292 * j
        box(d * 3.059, -6.804, zz, 0.358, 0.227, 0.284, C(cuts))
    for h in [1.34, 3.08, 4.69]:
        box(d * 3.049, -6.857, h, 0.484, 0.278, 0.074, marble)
ob = course(flush("水法主龛 · 分石与压顶"))
bevel(ob, 0.006)
# Remove the original faceted, bright cyan particles. Use real moving beads in their place.
for ob in s.objects:
    if ob.name.startswith("生肖 · 珠落"):
        ob.hide_render = True
    if ob.name.startswith("銮") or ob.name.startswith("錾鳞"):
        ob.hide_render = True
    if ob.name.startswith("海墁 · 独立铺石"):
        for vertex in ob.data.vertices:
            if vertex.co.x > 253:
                vertex.co.x = 250 + (vertex.co.x - 250) * 3.85
    if ob.name.startswith("青釉花缸"):
        for vert in ob.data.vertices:
            if abs(vert.co.x - 251.5) < 1.6 and abs(vert.co.y + 270) < 1.6:
                vert.co.y -= 4.83
    if (
        ob.name.startswith("庭前芍药")
        and abs(ob.location.x - 251.5) < 0.9
        and abs(ob.location.y + 270) < 0.98
    ):
        ob.location.y -= 4.83
stream = ma["水花"]
q = shader(stream)
t = stream.node_tree
q.inputs["Transmission Weight"].default_value = 0.87
q.inputs["Base Color"].default_value = (0.81, 0.908, 0.952, 1)
q.inputs["Roughness"].default_value = 0.041
q.inputs["Coat Weight"].default_value = 0.62
q.inputs["Emission Strength"].default_value = 0
v = coords(t, (1.4, 1, 0.77), True)
n = noise(t, v, 42, 3, 0.55, 0.27)
n.noise_dimensions = "4D"
keys(n.inputs["W"], [(1, 0), (408, 62.875)])
bn = bump(t, q, n, 0.59, 0.0042)
link(t, bn, 0, q, "Coat Normal")
# Deform each strand with travelling capillary waves over the actual arc mesh.
strand = next(ob for ob in s.objects if ob.name.startswith("十二道水法"))
strand.shape_key_add(name="平水")


def loopkey(sk, phase, count, period):
    for frame in range(phase - period, 411 + period, period):
        for offset, value in [(-1, 0), (0, 1), (1, 0)]:
            fr = frame + offset * period / count
            if fr >= -period and fr < 411 + period:
                sk.value = value
                sk.keyframe_insert("value", frame=fr)


v = np.empty(len(strand.data.vertices) * 3, dtype="f")
strand.data.vertices.foreach_get("co", v)
vs = v.reshape(-1, 124, 12, 3)
centers = vs.mean(2, keepdims=True)
deltas = vs - centers
u = np.linspace(0, 1, 124).reshape(1, -1, 1, 1)
phase = np.arange(12).reshape(12, 1, 1, 1)
for i in range(9):
    a = tau * i / 9
    wave = (
        1
        + 0.18 * np.sin(117 * u - a + phase) * u
        + 0.24 * np.cos(59 * u - 2 * a + phase) * u
        + 0.08 * np.cos(26 * u - a)
    )
    offset = u * (0.009 * np.sin(53 * u - 2 * a + phase) + 0.008 * np.sin(25 * u - a + phase))
    sk = strand.shape_key_add(name="流速%02d" % i)
    sk.data.foreach_set(
        "co", np.asarray(centers + deltas * wave + offset * np.array([0.3, 1, 0.76]), dtype="f").ravel()
    )
    loopkey(sk, 2 * i, 9, 18)
# Fine spray and breaking drops along the last two thirds of each arc.
spray = material("泉沫 · 透水", "d3e0e1", 0.092, 0.061)
q = shader(spray)
q.inputs["Transmission Weight"].default_value = 0.59
q.inputs["IOR"].default_value = 1.333
origins = []
rng = np.random.default_rng(4322)
for i, line in enumerate(centers[:, :, 0, :]):
    for k in range(99):
        origins.append(
            (i, U(0, 1), U(0.0015, 0.0082), U(-0.132, 0.132), U(-0.137, 0.137), U(-0.16, 0.076))
        )
arr = np.array(origins)
flow, offset, radii, ox, oy, oz = arr.T


def flury(t):
    u = (offset + t) % 1
    idx = u * 123
    a = centers[flow.astype(int), idx.astype(int), 0, :]
    b0 = centers[flow.astype(int), idx.astype(int) + 1, 0, :]
    center = a + (b0 - a) * (idx % 1)[:, None] + arr[:, 3:] * (u**1.84)[:, None]
    scale = np.minimum(1, np.minimum(u, 1 - u) * 17) * radii
    return center[:, None, :] + np.array(ico2[0])[None, :, :] * scale[:, None, None] * np.array(
        [1, 1, 1.48]
    )


add(
    flury(0).reshape(-1, 3),
    [tuple(h * len(ico2[0]) + ix for ix in face) for h in range(len(origins)) for face in ico2[1]],
    spray,
    True,
)
ob = flush("细沫 · 涓滴")
ob.shape_key_add(name="静")
for i in range(27):
    sk = ob.shape_key_add(name="落水%02d" % i)
    sk.data.foreach_set("co", flury(i / 27).astype("f").ravel())
    loopkey(sk, i, 27, 27)
for o in (ob, strand):
    for f, val in [(1, False), (408, False), (409, True)]:
        mark(o, "hide_render", f, val)
# Bronze casting. Replace simple intersecting muzzle shapes with a single remeshed casting.
copper = ma["兽首铜"]
t = copper.node_tree
q = shader(copper)
pat = noise(t, coords(t, (1, 1, 1)), 16, 5.3, 0.71, 0.29)
mix = node(t, "MixRGB")
mix.inputs[2].default_value = color("34665c")
t.links.new(q.inputs["Base Color"].links[0].from_socket, mix.inputs[1])
link(t, grad(t, pat, [(0.26, 0.92), (0.36, 0.65), (0.452, 0.051), (0.61, 0.006)]), 0, mix, 0)
link(t, mix, 0, q, "Base Color")
bump(t, q, noise(t, coords(t, (1, 1, 1)), 312, 3), 0.47, 0.00072)
link(t, grad(t, pat, [(0.23, 0.64), (0.48, 0.372), (0.71, 0.212)]), 0, q, "Roughness")
q.inputs["Coat Weight"].default_value = 0.092
deep = scaled(copper, "铜胎 · 深刀口", 0.31)
highlight = scaled(copper, "铜胎 · 凸缘", 1.34)
eye = ma["乌铜"]


def pipe(points, widths, m, ns=10):
    pts = list(map(Vector, points))
    verts = []
    faces = []
    v = Vector((0, 1, 0))
    for i, p in enumerate(pts):
        tangent = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        e = tangent.cross(v)
        if e.length < 0.001:
            e = tangent.orthogonal()
        e.normalize()
        v = e.cross(tangent).normalized()
        for j in range(ns):
            a = tau * j / ns
            verts.append(p + (v * cos(a) + e * sin(a)) * widths[i])
            if i:
                g = ns * (i - 1)
                k = (j + 1) % ns
                faces.append((g + j, g + k, g + k + ns, g + j + ns))
    faces.extend([tuple(reversed(range(ns))), tuple(range(len(verts) - ns, len(verts)))])
    add(verts, faces, m, True)


def attach(name, parent):
    ob = flush(name)
    ob.parent = parent
    return ob


o = next(
    ob
    for ob in s.objects
    if "龙首坐像" in ob.name and ob.type == "MESH" and not ob.name.startswith("錾")
)
print("Dragon", o.name, tuple(o.location), [m.name for m in o.data.materials], flush=True)
o.data = o.data.copy()
bm = bmesh.new()
bm.from_mesh(o.data)
bmesh.ops.delete(
    bm,
    geom=[
        f
        for f in bm.faces
        if o.data.materials[f.material_index].name.startswith(("兽首铜", "乌铜"))
        and f.calc_center_median().z > 0.91
    ],
    context="FACES",
)
bm.to_mesh(o.data)
bm.free()
o.data.update()


def sculpt(x, y, z, u, v, h):
    ball(x, y, z, u, v, h, copper, hi=True)


sculpt(0, 0.002, 1.14, 0.167, 0.155, 0.213)
sculpt(0, -0.013, 1.34, 0.216, 0.225, 0.249)
sculpt(0, -0.167, 1.367, 0.149, 0.171, 0.154)
sculpt(0, -0.292, 1.314, 0.129, 0.164, 0.099)
sculpt(0, -0.384, 1.316, 0.151, 0.093, 0.078)
sculpt(0, -0.288, 1.186, 0.137, 0.173, 0.061)
for d in S:
    sculpt(0.139 * d, -0.091, 1.307, 0.114, 0.123, 0.135)
    sculpt(0.16 * d, -0.145, 1.401, 0.102, 0.107, 0.076)
    sculpt(0.082 * d, -0.386, 1.353, 0.065, 0.072, 0.062)
    sculpt(0.188 * d, 0.092, 1.387, 0.129, 0.069, 0.048)
    pipe(
        [
            (d * x, y, z)
            for x, y, z in [
                (0.081, -0.176, 1.431),
                (0.119, -0.221, 1.458),
                (0.19, -0.21, 1.485),
                (0.255, -0.131, 1.512),
                (0.278, -0.079, 1.546),
            ]
        ],
        [0.036, 0.046, 0.035, 0.021, 0.004],
        copper,
    )
    pipe(
        [
            (d * x, y, z)
            for x, y, z in [
                (0.086, 0, 1.49),
                (0.145, 0.031, 1.57),
                (0.211, 0.106, 1.671),
                (0.253, 0.205, 1.746),
                (0.283, 0.254, 1.841),
            ]
        ],
        [0.076, 0.063, 0.041, 0.028, 0.004],
        copper,
        18,
    )
    for j in range(2):
        pipe(
            [
                (d * (0.144 + j * 0.063), 0.031 + j * 0.068, 1.58 + 0.091 * j),
                (d * (0.197 + j * 0.073), 0.004 + j * 0.057, 1.66 + 0.092 * j),
                (d * (0.23 + j * 0.084), -0.026 + j * 0.06, 1.743 + 0.085 * j),
            ],
            [0.036, 0.022, 0.003],
            copper,
        )
    for k in range(6):
        g = k / 5
        pipe(
            [
                (d * 0.129, 0.015, 1.48 - 0.28 * g),
                (d * 0.251, 0.109, 1.517 - 0.25 * g),
                (d * 0.269, 0.242, 1.516 - 0.32 * g),
                (d * 0.218, 0.315, 1.587 - 0.42 * g),
            ],
            [0.071, 0.043, 0.028, 0.003],
            copper,
        )
casting = attach("龙首 · 整体铜铸", o)
b.context.view_layer.objects.active = casting
casting.select_set(True)
casting.data.remesh_voxel_size = 0.0042
b.ops.object.voxel_remesh()
for poly in casting.data.polygons:
    poly.use_smooth = True
smoothmod = casting.modifiers.new("磨光", "SMOOTH")
smoothmod.factor = 0.69
smoothmod.iterations = 5
for d in S:
    ball(d * 0.171, -0.232, 1.402, 0.046, 0.028, 0.034, highlight, hi=True)
    ball(d * 0.167, -0.252, 1.404, 0.022, 0.012, 0.023, eye, hi=True)
    for k in S:
        pipe(
            [
                (
                    d * (0.17 + 0.061 * cos(a)),
                    -0.25 + 0.015 * cos(a),
                    1.406 + k * 0.032 * sin(a) + 0.018 * cos(a),
                )
                for a in np.linspace(0, pi, 25)
            ],
            [0.008 + 0.005 * sin(a) for a in np.linspace(0, pi, 25)],
            copper,
        )
    ball(d * 0.085, -0.448, 1.364, 0.031, 0.015, 0.023, deep, hi=True)
    for k in range(6):
        a = k * 0.018
        pipe(
            [
                (
                    d * (0.034 + 0.25 * u),
                    -0.245 + 0.15 * u - a,
                    1.465 + 0.101 * u + 0.018 * sin(8 * u) - a * 0.42,
                )
                for u in np.linspace(0, 1, 31)
            ],
            [0.0065 - 0.005 * u for u in np.linspace(0, 1, 31)],
            highlight,
        )
    for k in range(6):
        pts = [
            (
                d * (0.093 + 0.205 * u + 0.029 * sin(pi * u)),
                -0.281 + 0.464 * u,
                1.258 + 0.03 * k + 0.043 * sin(u * 7 + k * 0.46),
            )
            for u in np.linspace(0, 1, 42)
        ]
        pipe(pts, [0.014 * (1 - u * 0.912) for u in np.linspace(0, 1, 42)], copper)
    for k in range(7):
        us = np.linspace(0, 1, 41)
        pipe(
            [
                (
                    d * (0.016 * k + 0.053 * u + 0.026 * sin(6 * u + k * 0.65)),
                    -0.323 + 0.21 * u + 0.036 * sin(8 * u),
                    1.159 - 0.243 * u + 0.05 * cos(k * 0.38),
                )
                for u in us
            ],
            [0.018 * (1 - u * 0.87) for u in us],
            copper,
        )
    us = np.linspace(0, 1, 60)
    pipe(
        [
            (
                d * (0.097 + 0.316 * u + 0.041 * sin(4 * pi * u)),
                -0.369 + 0.28 * u,
                1.293 + 0.127 * u + 0.052 * cos(9 * u),
            )
            for u in us
        ],
        [0.013 * (1 - u * 0.91) for u in us],
        highlight,
    )
    for k in range(5):
        tube(
            (d * (0.041 + 0.02 * k), -0.395 + 0.012 * k, 1.278),
            (d * (0.038 + 0.022 * k), -0.399 + 0.012 * k, 1.226 + 0.006 * sin(k)),
            0.012,
            highlight,
            13,
            0.002,
        )
    for k in range(3):
        us = np.linspace(0, 1, 32)
        pipe(
            [
                (
                    d * (0.02 + 0.13 * u),
                    -0.394 + 0.224 * u,
                    1.38 + 0.102 * u + 0.014 * k + 0.008 * sin(7 * u),
                )
                for u in us
            ],
            [0.004] * 32,
            highlight,
        )
for j in range(12):
    z = 1.26 + j * 0.022
    for k in S:
        ball(k * 0.144, -0.107, z, 0.019, 0.018, 0.022, copper)
tube((0, -0.312, 1.232), (0, -0.446, 1.232), 0.035, eye, 28)
attach("龙首 · 眼睑、龙须与卷鬃", o)
reshoot(
    "02",
    73,
    2.18,
    121,
    240,
    (256.91, -264.63, 3.57),
    (258.57, -264.06, 3.376),
    (262.75, -265.4, 3.063),
    (262.94, -265.32, 3.119),
)
