runfile("ornament.py")
runfile("features.py")
s.frame_set(193)
sockets = []
# The same parent transforms position every replacement on the original pedestals.
for i, stand in enumerate(statues):
    stand.animation_data_clear()
    stand.hide_render = True
    stand.hide_viewport = True
    for ch in stand.children_recursive:
        ch.hide_render = True
        ch.hide_viewport = True
    g = obj(zoo, "水法 · " + names[i], None)
    g.empty_display_size = 0.12
    g.matrix_world = stand.matrix_world.copy()
    verts, faces = casting.make(i)
    tree = BVHTree.FromPolygons(verts.tolist(), faces.tolist())
    o = newmesh(zoo, names[i] + " · 铜胎", verts, faces, [cast], parent=g)
    mod = o.modifiers.new("铜面磨光", "SMOOTH")
    mod.factor = 0.50
    mod.iterations = 4
    sockets.append(detail(i, g, tree))
    robe(i, g)
    print("雕铸", i, names[i], len(verts), list(sockets[-1]), flush=True)
    del tree
strand = next(o for o in s.objects if o.name.startswith("十二道水法"))
strand.animation_data_clear()
strand.hide_render = False
sk = strand.data.shape_keys
b0 = np.zeros(len(strand.data.vertices) * 3, dtype="f")
sk.key_blocks[0].data.foreach_get("co", b0)
start = b0.reshape(12, 124, 12, 3)[:, 0, :, :].mean(1)
sockets = np.asarray(sockets, "f")
idx = [int(np.argmin(np.linalg.norm(sockets - a, axis=1))) for a in start]
print(
    "SPIGOTS",
    idx,
    [
        round(float(v), 3)
        for v in np.min(np.linalg.norm(start[:, None, :] - sockets[None, :, :], axis=2), axis=1)
    ],
    flush=True,
)
assert sorted(idx) == list(range(12))
offset = sockets[idx] - start
u = np.linspace(0, 1, 124, dtype="f")[None, :, None, None]
sides = np.arange(12)[None, None, :, None]
for j, key_block in enumerate(sk.key_blocks):
    vs = np.empty_like(b0)
    key_block.data.foreach_get("co", vs)
    coords = vs.reshape(12, 124, 12, 3)
    center = coords.mean(2, keepdims=True)
    ang = tau * (j - 1) / 9
    delta = coords - center
    amp = (
        0.839
        + 0.124 * np.sin(166 * u + ang * 2 + sides * 1.0472)
        + 0.141 * np.sin(208 * u + ang * 3 - sides * 1.0472) * np.minimum(1, 0.3 + u * 7)
    )
    coords[:] = center + delta * amp + offset[:, None, None, :] * (1 - u) ** 2.35
    key_block.data.foreach_set("co", vs)
    if not j:
        strand.data.vertices.foreach_set("co", vs)
for x in s.objects:
    if x.name.startswith("雨霁 · 离束飞沫"):
        for k in x.data.shape_keys.key_blocks:
            buf = np.empty(len(k.data) * 3, "f")
            k.data.foreach_get("co", buf)
            vs = buf.reshape(1488, -1, 3)
            vs += (
                offset[np.arange(1488) % 12, None, :]
                * np.clip((vs[:, :, 2:3] - 0.36) / 2.58, 0, 1) ** 4.5
            )
            k.data.foreach_set("co", buf)
for x in [strand, next(o for o in s.objects if o.name.startswith("雨霁 · 离束飞沫"))]:
    x.hide_render = False
    data = x.data.shape_keys
    if data.animation_data:
        for ly in data.animation_data.action.layers:
            for st in ly.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves:
                        if fc.keyframe_points[-1].co.x < 552 and not any(
                            m.type == "CYCLES" for m in fc.modifiers
                        ):
                            fc.modifiers.new("CYCLES")
for d in (-1, 1):
    area(
        zoo,
        "水面回光",
        (258, -260 + 1.3 * d, 1.6),
        (262, -260 + d * 6, 2.95),
        (7, 0.75),
        (0.58, 0.78, 1),
        137,
    )
    area(
        zoo,
        "鬃毛镶边",
        (269, -260 + 7 * d, 7.2),
        (262, -260 + d * 6, 3),
        (6.4, 1.2),
        (1, 0.60, 0.287),
        537,
    )
area(zoo, "泉光 · 柔返", (254, -259, 4.8), (263, -260, 3), (3.5, 8), (1, 0.88, 0.706), 446)
s.frame_set(1)

runfile("spray.py")
runfile("canopy.py")
