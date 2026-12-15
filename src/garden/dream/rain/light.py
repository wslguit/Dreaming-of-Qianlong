group("64 · 云隙光")
world = s.world.node_tree
env = node(world, "TexEnvironment")
env.image = b.data.images.load(
    str(here / "PBR" / next(n for n in assets if n.endswith(".hdr"))), check_existing=True
)
mixsky = node(world, "MixRGB")
world.links.new(bg.inputs[0].links[0].from_socket, mixsky.inputs[1])
link(world, env, 0, mixsky, 2)
keys(
    mixsky.inputs[0],
    [
        (1, 0.61),
        (408, 0.61),
        (409, 0.36),
        (936, 0.36),
        (937, 0.17),
        (1080, 0.17),
        (1081, 0.012),
        (1248, 0),
        (1440, 0),
    ],
)
keys(mixsky.inputs[0], [(1, 0.245), (408, 0.245), (409, 0.21), (936, 0.21)])
link(world, mixsky, 0, bg, 0)
for n in s.compositing_node_group.nodes:
    if n.type == "MATH" and n.operation == "MULTIPLY":
        keys(
            n.inputs[1],
            [
                (1, 0.17),
                (408, 0.17),
                (409, 0),
                (936, 0),
                (937, 0.42),
                (1080, 0.42),
                (1081, 0.68),
                (1440, 0.68),
            ],
        )
volume.inputs["Density"].default_value = 0.0065
for f, direction in [(1, (0.79, -0.51, -0.34)), (408, (0.79, -0.51, -0.34))]:
    mark(sun, "rotation_euler", f, Vector(direction).to_track_quat("-Z", "Y").to_euler())
for o in s.objects:
    if o.name.startswith("内衬绢"):
        o.visible_shadow = False
    if o.name.startswith("海棠鼓凳"):
        o.hide_render = True
    if o.name == "天青小执壶":
        o.location.x += 0.025
    if o.name.startswith("小执壶"):
        o.location.x += 0.023
    if o.name.startswith("线装书"):
        o.location.x -= 0.059
    if o.name.startswith("卷轴 · 绫裱"):
        o.location.x += 0.084
    if o.type == "MESH" and o.name.startswith("石径 · 湿面"):
        for p in o.data.vertices:
            if p.co.x < 240:
                p.co.x = 218
for f, power in [
    (1, 0.56),
    (408, 0.56),
    (409, 0.41),
    (936, 0.41),
    (937, 0.43),
    (1080, 0.43),
    (1081, 0.26),
    (1248, 0.172),
    (1249, 0.113),
    (1440, 0.102),
]:
    mark(bg.inputs[1], "default_value", f, power)
s.animation_data_clear()
for f, ev in [
    (1, -0.24),
    (408, -0.24),
    (409, 0.15),
    (936, 0.15),
    (937, 0.57),
    (1080, 0.57),
    (1081, 0.03),
    (1248, 0.06),
    (1249, 0.18),
    (1440, 0.18),
]:
    mark(s.view_settings, "exposure", f, ev)
