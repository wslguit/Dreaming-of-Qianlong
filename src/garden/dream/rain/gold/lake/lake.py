"""Moving wake on the actual lake material. The normal of the existing water stays underneath."""


def make_wake():
    # Only XY motion, so the crests stay level when the hull heels.
    origin = at("水线 · 画舫正投影", (161, -674, -0.54))
    origin.rotation_euler.z = 0.095
    for j in range(23):
        key(origin, "location", 1041 + 12 * j, (161 + j * 1.11, -674 + j * 0.106, -0.54))
    m = ma["池水"]
    q = shader(m)
    tree = m.node_tree
    fr = tree.nodes.new("NodeFrame")
    fr.label = "兰舟  |  随船干涉波 · 动态反射"
    counter = 0

    def node(kind):
        nonlocal counter
        n = tree.nodes.new(kind)
        n.parent = fr
        n.location = (-3410 + 188 * (counter // 6), 1320 - 211 * (counter % 6))
        counter += 1
        return n

    def plug(val, i):
        if isinstance(val, (float, int)):
            i.default_value = val
        else:
            tree.links.new(val, i)

    def calc(op, a, b2=None, clamp=False):
        n = node("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        plug(a, n.inputs[0])
        if b2 is not None:
            plug(b2, n.inputs[1])
        return n.outputs[0]

    def mul(a, b2):
        return calc("MULTIPLY", a, b2)

    def plus(a, b2):
        return calc("ADD", a, b2)

    def minus(a, b2):
        return calc("SUBTRACT", a, b2)

    def band(x):
        return calc("MULTIPLY", x, 1.0, True)

    def absolute(x):
        return calc("ABSOLUTE", x)

    def sin1(x):
        return calc("SINE", x)

    coords = node("ShaderNodeTexCoord")
    coords.object = origin
    v = node("ShaderNodeSeparateXYZ")
    tree.links.new(coords.outputs["Object"], v.inputs[0])
    x = v.outputs[0]
    y = absolute(v.outputs[1])
    phase = node("ShaderNodeValue")
    phase.label = "行波速度"
    for f in (1080, 1250):
        key(phase.outputs[0], "default_value", f, 0.327 * (f - 1081))
    t = phase.outputs[0]

    def group(x0, r0, k, L, period, A):
        # The strongest return is the first crest behind the stem. The fan widens with distance.
        u = minus(x0, x)
        d = minus(minus(y, r0), mul(k, u))
        gate = mul(band(mul(u, 1.27)), band(minus(1, mul(u, 1 / L))))
        a = plus(plus(0.451, mul(u, 0.149)), mul(0.09, sin1(mul(3.0, u))))
        a = calc("MAXIMUM", a, 0.2)
        radial = band(minus(1, calc("DIVIDE", absolute(d), a)))
        angle = plus(mul(period, d), plus(mul(0.48, sin1(plus(t, mul(3.02, u)))), mul(t, 0.270)))
        carrier = plus(sin1(angle), mul(0.24, sin1(plus(mul(1.65, angle), t))))
        return mul(mul(A, gate), mul(radial, carrier))

    bow = group(6.49, 0.855, 0.312, 20, 14.4, 0.89)
    aft = group(-4.55, 1.21, 0.273, 15.5, 19.2, 0.653)
    # Unsteady shoulder and a shorter set of transverse waves travelling behind the stern.
    trail = minus(-4.93, x)
    trailcut = mul(
        band(mul(0.58, trail)), mul(band(minus(1, mul(trail, 0.068))), band(minus(1, mul(y, 0.28))))
    )
    cross = mul(
        mul(0.344, trailcut), sin1(plus(plus(mul(5.87, trail), mul(0.415, mul(y, y))), mul(0.31, t)))
    )
    height = plus(bow, plus(aft, cross))
    bn = node("ShaderNodeBump")
    bn.label = "灯影破水"
    bn.inputs["Distance"].default_value = 0.013
    for f, strength in [(1, 0), (1080, 0), (1081, 0.614), (1248, 0.614), (1249, 0), (1440, 0)]:
        key(bn.inputs["Strength"], "default_value", f, strength)
    prior = q.inputs["Normal"]
    if prior.is_linked:
        tree.links.new(prior.links[0].from_socket, bn.inputs["Normal"])
    tree.links.new(height, bn.inputs["Height"])
    tree.links.new(bn.outputs["Normal"], prior)
    tree.links.new(bn.outputs["Normal"], q.inputs["Coat Normal"])
    # A few broken lines of reflected sky and travelling beads, each with its own growth cycle.
    foam = newmat("船舷 · 小浪", (0.142, 0.252, 0.234), 0.149, 0.17, 0.47)
    qf = shader(foam)
    qf.inputs["IOR"].default_value = 1.338
    qf.inputs["Transmission Weight"].default_value = 0.41
    qf.inputs["Coat IOR"].default_value = 1.338
    bead = newmat("碎沫 · 迎风", (0.479, 0.548, 0.535), 0.171, 0.0, 0.246)
    qb = shader(bead)
    qb.inputs["Transmission Weight"].default_value = 0.46
    qb.inputs["IOR"].default_value = 1.334
    rnd = random.Random(3421)
    for phaseid in range(9):
        w = Work()
        for side in [-1, 1]:
            for j in range(5):
                u = rnd.uniform(0.48, 4.65)
                x0 = 6.412 - u if j < 4 else -5.23 - u * 0.65
                margin = 0.902 + 0.317 * u if j < 4 else 1.13 + 0.287 * u
                length = rnd.uniform(0.147, 0.518)
                P = []
                for k in range(11):
                    f = k * 0.1
                    hh = 0.009 + 0.013 * sin(pi * f) ** 2
                    P.append(
                        (
                            x0 - length * f,
                            side
                            * (
                                margin
                                + 0.315 * length * f
                                + 0.012 * sin(6 * f + phaseid)
                                + 0.009 * sin(u * 8 + f * 11)
                            ),
                            hh,
                        )
                    )
                w.tube(
                    P,
                    [0.00021 + 0.0058 * sin(pi * k / 10) ** 1.3 for k in range(11)],
                    foam,
                    5,
                    flat=0.44,
                )
                for k in range(9):
                    x, y, z = rnd.choice(P)
                    r0 = rnd.uniform(0.0014, 0.0085)
                    w.ball(
                        (
                            x + rnd.uniform(-0.07, 0.07),
                            y + rnd.uniform(-0.071, 0.072),
                            z + rnd.uniform(-0.003, 0.025),
                        ),
                        (r0 * 1.36, r0, r0 * 0.8),
                        bead,
                        6,
                    )
        ob = w.finish("兰舟 · 舷波 %02d" % phaseid, origin)
        for f in range(1076, 1258, 3):
            a = (f - 1081) * 0.159 + phaseid * tau / 9
            key(ob, "location", f, (0.097 * sin(a), 0.028 * cos(0.81 * a), -0.022 + 0.028 * cos(a)))
    # No floating silver wires in the near shot.
    prev = b.data.objects.get("分波 · 船尾")
    if prev:
        for f, h in [(1, False), (1080, False), (1081, True), (1248, True), (1249, False)]:
            key(prev, "hide_render", f, h)


make_wake()
