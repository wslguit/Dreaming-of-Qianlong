def coords(t, size, world=False):
    v = node(t, "VectorMath")
    v.operation = "MULTIPLY"
    v.inputs[1].default_value = size
    link(
        t,
        node(t, "NewGeometry") if world else node(t, "TexCoord"),
        "Position" if world else "Object",
        v,
        0,
    )
    return v


def mathn(t, op, left, right):
    v = node(t, "Math")
    v.operation = op
    for i, u in enumerate([left, right]):
        if isinstance(u, (float, int)):
            v.inputs[i].default_value = u
        else:
            link(t, u, 0, v, i)
    return v


def bump(t, q, n, strength, dist):
    bn = node(t, "Bump", Strength=strength, Distance=dist)
    link(t, n, 0, bn, "Height")
    if q.inputs["Normal"].is_linked:
        t.links.new(q.inputs["Normal"].links[0].from_socket, bn.inputs["Normal"])
    link(t, bn, 0, q, "Normal")
    return bn


def multiply(t, q, col, fac):
    m = node(t, "MixRGB")
    m.blend_type = "MULTIPLY"
    m.inputs[0].default_value = fac
    inp = q.inputs["Base Color"]
    if inp.is_linked:
        t.links.new(inp.links[0].from_socket, m.inputs[1])
    else:
        m.inputs[1].default_value = inp.default_value
    link(t, col, 0, m, 2)
    link(t, m, 0, q, "Base Color")


def bevel(o, d, steps=2):
    mod = o.modifiers.new("圆棱", "BEVEL")
    mod.width = d
    mod.segments = steps
    mod.limit_method = "ANGLE"
    mod.angle_limit = 0.66
    mod.harden_normals = True
