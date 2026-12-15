"""Decorative casting and stonework primitives in statue coordinates."""

from mathutils.bvhtree import BVHTree
import casting
from math import atan2, exp


def newmesh(c, label, verts, faces, mats, ids=None, parent=None):
    mesh = b.data.meshes.new(label)
    if isinstance(verts, np.ndarray) and isinstance(faces, np.ndarray):
        mesh.vertices.add(len(verts))
        mesh.loops.add(faces.size)
        mesh.polygons.add(len(faces))
        mesh.vertices.foreach_set("co", np.ascontiguousarray(verts, "f").ravel())
        mesh.loops.foreach_set("vertex_index", np.ascontiguousarray(faces, "i").ravel())
        mesh.polygons.foreach_set("loop_start", np.arange(len(faces), dtype="i") * faces.shape[1])
    else:
        mesh.from_pydata(verts, [], faces)
    for m in mats:
        mesh.materials.append(m)
    if ids is not None:
        mesh.polygons.foreach_set("material_index", np.asarray(ids, "i"))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.update()
    o = obj(c, label, mesh)
    if parent:
        o.parent = parent
    return o


class Work:
    def __init__(self):
        self.v = []
        self.f = []
        self.ids = []
        self.mats = []

    def add(self, verts, faces, m):
        if m not in self.mats:
            self.mats.append(m)
        start = len(self.v)
        self.v.extend(verts)
        self.f.extend([tuple(start + i for i in f) for f in faces])
        self.ids.extend([self.mats.index(m)] * len(faces))

    def finish(self, name, parent=None, c=None):
        return newmesh(c or zoo, name, self.v, self.f, self.mats, self.ids, parent)

    def rings(self, pts, n, m, cap=True, flip=False):
        f = [
            (j + k, j + (k + 1) % n, j + (k + 1) % n + n, j + k + n)
            for j in range(0, len(pts) - n, n)
            for k in range(n)
        ]
        if cap:
            f.extend([tuple(range(n - 1, -1, -1)), tuple(range(len(pts) - n, len(pts)))])
        if flip:
            f = [x[::-1] for x in f]
        self.add(pts, f, m)

    def ball(self, p, r, m, n=18, frame=None):
        p = Vector(p)
        pts = []
        a, b1, c = r
        for k in range(n // 2 + 1):
            u = (k / (n // 2) - 0.5) * (pi - 0.017)
            for j in range(n):
                t = j * tau / n
                off = Vector((a * cos(t) * cos(u), b1 * sin(t) * cos(u), c * sin(u)))
                if frame:
                    off = off.x * frame[0] + off.y * frame[1] + off.z * frame[2]
                pts.append(p + off)
        self.rings(pts, n, m)

    def tube(self, ps, rs, m, n=10, flat=1, edge=0, flute=0):
        pts = list(map(Vector, ps))
        vv = []
        ref = Vector((0, 0, 1))
        if not hasattr(rs, "__len__"):
            rs = [rs] * len(pts)
        for k, p in enumerate(pts):
            a = (pts[min(k + 1, len(pts) - 1)] - pts[max(0, k - 1)]).normalized()
            if a.length < 0.001:
                a = Vector((0, 0, 1))
            if abs(a.dot(ref)) > 0.99:
                ref = a.orthogonal()
            side = ref.cross(a).normalized()
            ref = a.cross(side).normalized()
            for j in range(n):
                u = tau * j / n
                vv.append(
                    p
                    + (side * cos(u) + ref * flat * sin(u))
                    * max(0.00018, rs[k])
                    * (1 + edge * cos(flute * u))
                )
        self.rings(vv, n, m)

    def plume(self, ps, r, m, n=12, flat=1, end=0.0008, flute=0):
        a, b1, c, d = map(Vector, ps)
        ts = np.linspace(0, 1, 19)
        pts = [
            a * (1 - t) ** 3 + b1 * (3 * t * (1 - t) ** 2) + c * (3 * t * t * (1 - t)) + d * t**3
            for t in ts
        ]
        self.tube(
            pts,
            [(r * (1 - t) ** 0.72 * (1 + 0.18 * sin(t * pi)) + end) for t in ts],
            m,
            n,
            flat,
            0.07 if flute else 0,
            flute,
        )

    def hoop(self, p, r, w, m, zz=0):
        self.tube(
            [
                (p[0] + r * cos(t), p[1] + r * sin(t), p[2] + zz * cos(2 * t))
                for t in np.linspace(0, tau, 65)
            ],
            w,
            m,
            12,
        )


def bronze(nm, dark, bright, rough, mt=0.84):
    m = mat(nm, bright, rough, mt)
    t = m.node_tree
    q = shader(m)
    pos = t.nodes.new("ShaderNodeTexCoord")
    pos.location = (-1030, 40)

    def noise(sc, y):
        no = t.nodes.new("ShaderNodeTexNoise")
        no.inputs["Scale"].default_value = sc
        no.inputs["Detail"].default_value = 5.3
        no.inputs["Roughness"].default_value = 0.685
        t.links.new(pos.outputs["Object"], no.inputs[0])
        no.location = (-825, y)
        return no

    a = noise(9.2, 350)
    b1 = noise(272, -260)
    grain = noise(56.8, 720)
    cr = t.nodes.new("ShaderNodeValToRGB")
    cr.location = (-488, 356)
    ramp = cr.color_ramp
    ramp.elements[0].position = 0.286
    ramp.elements[0].color = (0.019, 0.067, 0.053, 1)
    ramp.elements[1].position = 0.714
    ramp.elements[1].color = (*bright, 1)
    ramp.elements.new(0.40).color = (*dark, 1)
    t.links.new(a.outputs[0], cr.inputs[0])
    patina = t.nodes.new("ShaderNodeValToRGB")
    patina.location = (-488, 689)
    patina.color_ramp.elements[0].position = 0.35
    patina.color_ramp.elements[0].color = (0.065, 0.254, 0.276, 1)
    patina.color_ramp.elements[1].position = 0.597
    patina.color_ramp.elements.new(0.464).color = (0.46, 0.438, 0.393, 1)
    t.links.new(grain.outputs[0], patina.inputs[0])
    mix = t.nodes.new("ShaderNodeMixRGB")
    mix.location = (-183, 577)
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.93
    t.links.new(cr.outputs[0], mix.inputs[1])
    t.links.new(patina.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], q.inputs["Base Color"])
    rg = t.nodes.new("ShaderNodeMapRange")
    rg.location = (-460, 40)
    rg.inputs["To Min"].default_value = rough + 0.402
    rg.inputs["To Max"].default_value = rough - 0.209
    t.links.new(grain.outputs[0], rg.inputs[0])
    t.links.new(rg.outputs[0], q.inputs["Roughness"])
    bump = t.nodes.new("ShaderNodeBump")
    bump.location = (-370, -310)
    bump.inputs["Strength"].default_value = 0.56
    bump.inputs["Distance"].default_value = 0.00118
    t.links.new(b1.outputs[0], bump.inputs["Height"])
    t.links.new(bump.outputs[0], q.inputs["Normal"])
    q.inputs["Coat Weight"].default_value = 0.05
    q.inputs["Coat Roughness"].default_value = 0.195
    return m
