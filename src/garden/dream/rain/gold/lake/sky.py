"""Low, rain-cleared horizon with elongated cloud fringes; reflected by the lake as part of the sky."""


def horizon():
    tree = s.world.node_tree
    bg = next(n for n in tree.nodes if n.type == "BACKGROUND")
    src = bg.inputs[0].links[0].from_socket
    frame = tree.nodes.new("NodeFrame")
    frame.label = "远岫 · 天光留白"
    counter = 0

    def add(t):
        nonlocal counter
        n = tree.nodes.new(t)
        n.parent = frame
        n.location = (-1400 + 203 * (counter // 3), 895 - 315 * (counter % 3))
        counter += 1
        return n

    link = tree.links.new
    v = add("ShaderNodeTexCoord")
    stretch = add("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (1.25, 1.29, 8.2)
    link(v.outputs["Generated"], stretch.inputs[0])
    n = add("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.741
    n.inputs["Detail"].default_value = 5.27
    n.inputs["Roughness"].default_value = 0.539
    n.inputs["Distortion"].default_value = 0.327
    link(stretch.outputs[0], n.inputs["Vector"])
    z = add("ShaderNodeSeparateXYZ")
    link(v.outputs["Generated"], z.inputs[0])
    h = add("ShaderNodeMath")
    h.operation = "ABSOLUTE"
    link(z.outputs["Z"], h.inputs[0])
    opt = add("ShaderNodeMath")
    opt.operation = "MULTIPLY_ADD"
    opt.use_clamp = True
    opt.inputs[1].default_value = -3.788
    opt.inputs[2].default_value = 1.185
    link(h.outputs[0], opt.inputs[0])
    edge = add("ShaderNodeValToRGB")
    a = edge.color_ramp
    a.elements[0].position = 0.185
    a.elements[0].color = (0.022, 0.022, 0.022, 1)
    a.elements[1].position = 0.787
    a.elements[1].color = (0.931, 0.931, 0.931, 1)
    link(n.outputs["Fac"], edge.inputs[0])
    strength = add("ShaderNodeMath")
    strength.operation = "MULTIPLY"
    link(edge.outputs["Color"], strength.inputs[0])
    link(opt.outputs[0], strength.inputs[1])
    cloud = add("ShaderNodeMixRGB")
    cloud.blend_type = "ADD"
    link(strength.outputs[0], cloud.inputs[0])
    link(src, cloud.inputs[1])
    for f, c in [
        (1, (0, 0, 0)),
        (1080, (0, 0, 0)),
        (1081, (1.76, 0.813, 0.531)),
        (1124, (0.959, 0.531, 0.397)),
        (1191, (0.357, 0.278, 0.318)),
        (1248, (0.211, 0.268, 0.358)),
        (1440, (0.211, 0.268, 0.358)),
    ]:
        key(cloud.inputs[2], "default_value", f, (*c, 1))
    link(cloud.outputs[0], bg.inputs[0])


def silk_shadows():
    # Uneven incidence behind the paper: the light varies by bay and floor without flicker.
    for m in ma:
        if not m.name.startswith("绢窗透光"):
            continue
        tree = m.node_tree
        q = shader(m)
        port = q.inputs["Emission Color"]
        if port.is_linked:
            continue
        base_color = tuple(port.default_value)
        if max(base_color[:3]) < 0.001:
            continue
        tex = tree.nodes.new("ShaderNodeNewGeometry")
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 0.504
        n.inputs["Roughness"].default_value = 0.477
        n.inputs["Detail"].default_value = 2.22
        tree.links.new(tex.outputs["Position"], n.inputs["Vector"])
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.218
        ramp.color_ramp.elements[0].color = (0.47, 0.361, 0.315, 1)
        ramp.color_ramp.elements[1].position = 0.75
        ramp.color_ramp.elements[1].color = (1.0, 0.983, 0.959, 1)
        tree.links.new(n.outputs["Fac"], ramp.inputs[0])
        mix = tree.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[1].default_value = base_color
        for f, a in [(1, 0), (1080, 0), (1081, 0.586), (1210, 0.795), (1440, 0.773)]:
            key(mix.inputs[0], "default_value", f, a)
        tree.links.new(ramp.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], port)


horizon()
silk_shadows()
