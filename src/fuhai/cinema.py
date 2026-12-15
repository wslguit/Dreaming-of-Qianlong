import bpy as b, os, sys, math, time
from math import radians, pi, sin, cos
from mathutils import Vector
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
s = b.context.scene
dest = Path.cwd() / "scratch"
b.context.preferences.filepaths.save_version = 0
s.name = "圆明园 · 夕照入画"
s.render.engine = "CYCLES"
s.render.resolution_x = 1920
s.render.resolution_y = 816
s.render.resolution_percentage = 100
s.render.fps = 24
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 7
s.render.use_persistent_data = True
s.render.use_motion_blur = True
s.render.motion_blur_shutter = 0.39
s.render.filepath = "//电影底片/"
s.cycles.samples = 12
s.cycles.max_bounces = 3
s.cycles.diffuse_bounces = 1
s.cycles.glossy_bounces = 2
s.cycles.use_animated_seed = False
s.cycles.filter_width = 1.55
s.cycles.sample_clamp_indirect = 3.5
s.render.use_overwrite = False
s.frame_start = 1
s.frame_end = 480
s.timeline_markers.clear()


def key(ob, k, val, f):
    setattr(ob, k, val)
    ob.keyframe_insert(data_path=k, frame=f)


def light(name, p, t, diam, color, powers):
    data = b.data.lights.new(name, "AREA")
    data.shape = "DISK"
    data.size = diam
    data.color = color
    ob = b.data.objects.new(name, data)
    s.collection.objects.link(ob)
    ob.location = p
    ob.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    for f, val in zip((1, 168, 255, 384, 468), powers):
        key(data, "energy", val, f)


# Sculpt the gable in late sun and cool edge light, then bring up warm bounce light around the lanterns
light("北天  ·  勾檐", (-9, -3, 12), (0, -8.7, 6), 6, (0.54, 0.74, 1), (980, 880, 1280, 860, 640))
light("日晷  ·  瓦面反射", (9, -8, 11), (0, -8, 7), 4, (1, 0.71, 0.4), (500, 400, 350, 175, 22))
light("廊下  ·  天光", (-5, -18, 4), (0, -11, 4.5), 7, (0.74, 0.835, 1), (94, 99, 87, 53, 41))
for sign in [-1, 1]:
    light(
        "照壁  ·  宫灯映射",
        (2.75 * sign, -11.65, 3.3),
        (2.75 * sign, -11, 2.15),
        0.74,
        (1, 0.322, 0.09),
        (2, 5, 11, 27, 55),
    )
light(
    "案头  ·  绢窗漫反射",
    (-0.6, -8.53, 4.23),
    (0, -7.42, 2.2),
    1.7,
    (1, 0.504, 0.18),
    (21, 22, 36, 58, 88),
)
# Local weathering, glazes and fabric
hero = b.data.collections["临水阁  ·  蓬岛瑶台"]
mats = {m for ob in hero.all_objects if ob.type == "MESH" for m in ob.data.materials}


def connect(t, a, i, c, j):
    t.links.new(a.outputs[i], c.inputs[j])


def extra(t, k, x, y):
    node = t.nodes.new("ShaderNode" + k)
    node.location = (x, y)
    return node


for mat in mats:
    t = mat.node_tree
    q = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    if mat.name.startswith(("宫灯红纱", "暖绢窗")):
        bulb = mat.name.startswith("宫灯")
        tex = extra(t, "TexCoord", -1420, -770)
        st = extra(t, "VectorMath", -1190, -770)
        st.operation = "MULTIPLY"
        st.inputs[1].default_value = (0.6, 0.6, 7) if bulb else (1, 1, 1)
        connect(t, tex, "Object", st, 0)
        nn = extra(t, "TexNoise", -930, -770)
        nn.inputs["Scale"].default_value = 17 if bulb else 1.8
        nn.inputs["Detail"].default_value = 4
        connect(t, st, 0, nn, 0)
        cr = extra(t, "ValToRGB", -613, -707)
        cr.color_ramp.elements[0].color = (0.28, 0.019, 0.003, 1) if bulb else (0.28, 0.094, 0.018, 1)
        cr.color_ramp.elements[1].color = (1, 0.583, 0.116, 1) if bulb else (1, 0.617, 0.235, 1)
        connect(t, nn, 0, cr, 0)
        if bulb:
            fr = extra(t, "LayerWeight", -667, -990)
            fr.inputs[0].default_value = 0.31
            g = extra(t, "MixRGB", -350, -720)
            g.inputs[2].default_value = (0.133, 0.008, 0.003, 1)
            connect(t, fr, "Facing", g, 0)
            connect(t, cr, 0, g, 1)
            connect(t, g, 0, q, "Emission Color")
        else:
            connect(t, cr, 0, q, "Emission Color")
        for f, amp in zip(
            (1, 152, 239, 381, 463),
            (1.47, 1.88, 3.13, 5.2, 7.6) if bulb else (0.26, 0.38, 0.62, 1.43, 3.28),
        ):
            key(q.inputs["Emission Strength"], "default_value", amp, f)
    if mat.name.startswith(
        ("碧釉", "绿琉璃", "金黄釉", "白石", "青白石", "大漆", "泥金", "铜鎏金", "紫檀")
    ):
        # World-space colour variation across connected parts
        source = (
            q.inputs["Base Color"].links[0].from_socket if q.inputs["Base Color"].is_linked else None
        )
        geo = extra(t, "NewGeometry", -1340, -1350)
        texture = extra(t, "TexNoise", -1020, -1350)
        texture.inputs["Scale"].default_value = 3.2
        texture.inputs["Roughness"].default_value = 0.725
        texture.inputs["Detail"].default_value = 6
        connect(t, geo, "Position", texture, 0)
        cr = extra(t, "ValToRGB", -750, -1350)
        cr.color_ramp.elements[0].position = 0.26
        cr.color_ramp.elements[0].color = (0.24, 0.18, 0.122, 1)
        cr.color_ramp.elements[1].position = 0.648
        connect(t, texture, 0, cr, 0)
        g = extra(t, "MixRGB", -365, -1200)
        g.blend_type = "MULTIPLY"
        g.inputs[0].default_value = 0.59
        if source is not None:
            t.links.new(source, g.inputs[1])
        else:
            g.inputs[1].default_value = q.inputs["Base Color"].default_value
        connect(t, cr, 0, g, 2)
        connect(t, g, 0, q, "Base Color")
        if mat.name.startswith(("碧釉", "绿琉璃", "金黄釉")):
            q.inputs["Coat Weight"].default_value = 0.238
            q.inputs["Coat Roughness"].default_value = 0.205
# A mild pendular sway from the suspension point
for index, obj in enumerate(
    sorted((o for o in hero.all_objects if o.name.startswith("十六骨")), key=lambda x: x.name)
):
    anchor = obj.location.copy()
    anchor.z += 0.687
    for f in range(1, 486, 4):
        angle = 0.025 * sin(f * 0.114 + index * 0.68) + 0.009 * sin(f * 0.183 + index)
        key(obj, "location", anchor + Vector((-0.687 * sin(angle), 0, -0.687 * cos(angle))), f)
        key(obj, "rotation_euler", (0, angle, obj.rotation_euler.z), f)
cam = s.camera
cam.name = "电影机位"
cam.data.clip_end = 1000
cam.data.dof.use_dof = True
cam.data.dof.aperture_blades = 9
shots = [
    ("舟近蓬岛", 90, (16, -47, 1.37), (5, -41.4, 2.28), (0, -5, 5.16), (0, -5.5, 5.43), 30, 3.2),
    (
        "一桥秋水",
        78,
        (24.6, -17.4, 1.2),
        (18.39, -15.7, 1.51),
        (16.04, 3, 2.36),
        (16.22, 3, 2.39),
        39,
        2.8,
    ),
    (
        "隔扇灯影",
        72,
        (-6.74, -16.3, 3.31),
        (-4.53, -16.77, 3.58),
        (-2.89, -11.53, 3.67),
        (-2.18, -11.45, 3.76),
        53,
        1.52,
    ),
    (
        "琉璃风铎",
        72,
        (10.85, -18.01, 5.55),
        (7.89, -19.56, 6.38),
        (5.47, -12.81, 6.165),
        (5.05, -12.64, 6.23),
        45,
        2.1,
    ),
    (
        "万瓦斜阳",
        72,
        (-7.1, 24.22, 11.7),
        (3.7, 24.15, 16.82),
        (13.73, 54, 11.18),
        (17.5, 55, 11.78),
        28,
        3.4,
    ),
    ("华灯映海", 96, (-10, -56, 10), (-21, -69, 17.6), (0, 7, 5.27), (1, 12, 4.76), 31, 3.5),
]
f0 = 1
for j, (name, duration, begin, end, aa, zz, mm, ap) in enumerate(shots):
    s.timeline_markers.new(name, frame=f0)

    def pose(u, at):
        P = Vector(begin).lerp(Vector(end), u)
        to = Vector(aa).lerp(Vector(zz), u) - P
        key(cam, "location", P, at)
        key(cam, "rotation_euler", to.to_track_quat("-Z", "Y").to_euler(), at)
        key(cam.data, "lens", mm, at)
        key(cam.data.dof, "aperture_fstop", ap, at)
        key(cam.data.dof, "focus_distance", to.length, at)

    for i in range(duration):
        t = i / (duration - 1)
        u = t - 0.041 * sin(2 * pi * t)
        pose(u, f0 + i)
    pose(-0.002, f0 - 0.31)
    pose(1.002, f0 + duration - 1 + 0.31)
    f0 += duration
s.frame_set(42)
s.render.use_overwrite = True
if "go" in sys.argv:
    b.ops.wm.save_as_mainfile(
        filepath=os.path.abspath("Sky.blend"), compress=True, relative_remap=False
    )
