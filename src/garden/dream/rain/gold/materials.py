def coll(name):
    c = b.data.collections.new(name)
    s.collection.children.link(c)
    return c


def obj(c, name, data):
    o = b.data.objects.new(name, data)
    c.objects.link(o)
    return o


def key(o, k, f, v):
    setattr(o, k, v)
    o.keyframe_insert(k, frame=f)


def anim(o, k, ls):
    for f, v in ls:
        key(o, k, f, v)


def shader(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(name, color, rough=0.36, metal=0.0):
    m = ma.new(name)
    m.use_nodes = True
    q = shader(m)
    q.inputs["Base Color"].default_value = (*color, 1)
    q.inputs["Roughness"].default_value = rough
    q.inputs["Metallic"].default_value = metal
    return m


def replace(m, k, value):
    q = shader(m)
    inp = q.inputs[k]
    for l in list(inp.links):
        m.node_tree.links.remove(l)
    inp.default_value = value


def area(c, name, p, t, size, color, strength):
    a = b.data.lights.new(name, "AREA")
    a.color = color
    if isinstance(size, tuple):
        a.shape = "RECTANGLE"
        a.size, a.size_y = size
    else:
        a.shape = "DISK"
        a.size = size
    if isinstance(strength, list):
        anim(a, "energy", strength)
    else:
        a.energy = strength
    o = obj(c, name, a)
    o.location = p
    o.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return o


def pt(c, name, p, size, color, strength):
    a = b.data.lights.new(name, "POINT")
    a.color = color
    a.shadow_soft_size = size
    if isinstance(strength, list):
        anim(a, "energy", strength)
    else:
        a.energy = strength
    o = obj(c, name, a)
    o.location = p
    return o
