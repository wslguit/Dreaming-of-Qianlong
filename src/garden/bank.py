from mathutils.bvhtree import BVHTree

banks = []
for o in b.data.collections["08 水系 · 三湖与外墙"].objects:
    if o.type == "MESH" and o.name != "宫墙 · 灰瓦压顶":
        p = o.data.polygons[0]
        if len(p.vertices) > 12:
            banks.append(
                BVHTree.FromPolygons(
                    [v.co for v in o.data.vertices[: len(p.vertices)]], [list(p.vertices)]
                )
            )


def land(x, y):
    return any(t.ray_cast(Vector((x, y, 4)), Vector((0, 0, -1)))[0] != None for t in banks)


for o in list(s.objects):
    if o.type != "MESH":
        continue
    x, y, z = o.location
    if o.name.startswith("浅色甬道与花池"):
        m = bmesh.new()
        m.from_mesh(o.data)
        kill = [
            v
            for v in m.verts
            if any(
                o.data.materials[f.material_index].name.startswith(("秋叶", "黄琉璃", "汉白玉", "大漆"))
                for f in v.link_faces
            )
        ]
        bmesh.ops.delete(m, geom=kill, context="VERTS")
        m.to_mesh(o.data)
        m.free()
    if (
        25 < x < 830
        and -965 < y < -315
        and abs(z) < 0.1
        and o.data.name.startswith(
            ("远树", "乔木", "芍药", "阶草", "庭前", "垂柳", "海棠", "丹枫", "虬松")
        )
        and not land(x, y)
    ):
        b.data.objects.remove(o, do_unlink=True)
group("34 林下花径")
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
        for k in range(10):
            put(flower, x + d * 12 + U(-2.2, 2.2), y + U(-1.9, 1.9), 0.447, U(0.73, 1.17))
for x, y in [
    (192, 316),
    (541, 350),
    (763, 327),
    (315, 342),
    (596, 656),
    (742, 766),
    (790, 603),
    (786, 870),
    (454, 939),
    (327, 943),
    (77, 865),
    (303, 605),
    (586, 761),
    (116, 812),
    (246, 758),
    (709, 985),
    (150, 375),
    (369, 310),
    (745, 360),
    (790, 552),
    (460, 798),
    (615, 965),
    (160, 279),
    (662, 329),
]:
    for j in range(36):
        X = x + U(-24, 24)
        Y = y + U(-15, 15)
        if not land(X, -Y):
            continue
        if j % 4 == 0:
            put(C(species), X, Y, 0, U(0.78, 1.49))
        put(C([grass, grass, flower]), X, Y, 0, U(1, 1.9))
for x, y in [
    (118, 430),
    (238, 407),
    (145, 721),
    (314, 524),
    (574, 510),
    (473, 560),
    (632, 472),
    (770, 474),
    (550, 849),
    (225, 880),
    (716, 689),
    (320, 703),
    (135, 618),
    (155, 630),
    (222, 623),
]:
    for j in range(9):
        X = x + U(-12, 12)
        Y = y + U(-7, 7)
        if not land(X, -Y):
            put(lot, X, Y, -0.534, U(0.76, 1.09))
for h, loc, target, lens in [
    (15, (166, -636, 3.8), (196, -576, 7), 32),
    (16, (222, -729, 4.6), (192, -576, 9), 44),
    (17, (230, -683, 3), (237, -526, 1), 39),
]:
    name = ["15 荷塘与画舫", "16 柳岸", "17 水上游园"][h - 15]
    data = b.data.cameras.new(name)
    data.lens = lens
    data.clip_end = 2600
    obj = place(data, loc)
    obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.timeline_markers.new(name, frame=h).camera = obj
s.frame_end = 17
