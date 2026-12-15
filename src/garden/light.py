site(7)
world = b.data.worlds.new("晴日")
s.world = world
world.use_nodes = True
t = world.node_tree
bg = t.nodes.get("Background")
bg.inputs[1].default_value = 0.87
tex = node(t, "TexCoord")
sep = node(t, "SeparateXYZ")
link(t, tex, "Normal", sep, 0)
mp = node(t, "Math")
mp.operation = "ADD"
mp.inputs[1].default_value = 0.6
link(t, sep, 2, mp, 0)
sky = ramp(t, mp, [(0, "337ac3"), (0.6, "b4d7ff")], 0)
link(t, sky, 0, bg, 0)
sun = b.data.lights.new("西南日光", "SUN")
sun.energy = 4
sun.angle = 0.11
sun.color = (1, 0.86, 0.68)
place(sun).rotation_euler = Vector((0.73, 0.64, -0.82)).to_track_quat("-Z", "Y").to_euler()
cams = []


def cam(name, p, q, l):
    data = b.data.cameras.new(name)
    data.lens = l
    data.clip_end = 4000
    p = (p[0] + 275, p[1] - 260, p[2])
    q = (q[0] + 275, q[1] - 260, q[2])
    o = place(data, p)
    o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cams.append(o)
    m = s.timeline_markers.new(name, frame=len(cams))
    m.camera = o


cam("01 海晏堂", (-45, 0, 6.65), (-2, 0, 5.15), 33)
cam("02 生肖水法", (-18.4, 5, 4.15), (-12.64, -5.6, 2.45), 42)
cam("03 大水法", (139, -38, 7.4), (139, 7, 5.47), 20)
cam("04 远瀛观", (139, 22, 8.1), (139, 42, 10), 14)
cam("05 万花阵", (-203, 85, 108), (-203, 149, 0), 27)
