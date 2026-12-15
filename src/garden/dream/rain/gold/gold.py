"""金晖 • Lighting, air, lens and edit. Run with the unaltered 流光版 master as input."""

from pathlib import Path
import os, sys, math, random, json, time
from math import sqrt, sin, cos, pi, tau, radians
import bpy as b
from mathutils import Vector, Quaternion
import numpy as np

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0, str(root))
src = root.parent / "light"
fu = root.parents[3] / "fuhai" / "Sky.blend"
assert Path(b.data.filepath).resolve() == src / "Lenses.blend"
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
s = b.context.scene
r = s.render
ma = b.data.materials
names = "鼠牛虎兔龙蛇马羊猴鸡狗猪"
first = True
exec(compile((root / "materials.py").read_text("utf8"), "materials.py", "exec"), globals())


def runfile(file):
    exec(compile((root / file).read_text("utf8"), file, "exec"), globals())


r.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.use_denoising = True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.samples = 32
s.cycles.max_bounces = 5
s.cycles.glossy_bounces = 3
s.cycles.diffuse_bounces = 2
s.cycles.transmission_bounces = 4
s.cycles.use_animated_seed = False
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = 0.042
s.cycles.adaptive_min_samples = 8
s.cycles.filter_width = 1.45
s.cycles.sample_clamp_indirect = 3.2
s.cycles.sample_clamp_direct = 30
s.cycles.volume_max_steps = 160
s.cycles.volume_step_rate = 1.5
r.use_motion_blur = True
r.motion_blur_shutter = 0.39
r.use_persistent_data = True
r.resolution_x = 1920
r.resolution_y = 816
r.resolution_percentage = 100
r.fps = 24
r.fps_base = 1
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "16"
r.image_settings.compression = 10
r.use_compositing = True
r.use_sequencer = False
r.filepath = "//宽银幕底片/"
r.use_overwrite = True
v = s.view_layers[0]
v.use_pass_mist = True
v.use_pass_z = False
v.use_pass_vector = False
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.animation_data_clear()
s.frame_set(1)
# Take the actual physical sky, hand-built ridges and luminous cloth from the earlier movie.
with b.data.libraries.load(str(fu), link=False) as (a, z):
    z.worlds = [k for k in a.worlds if k.startswith("薄暮")]
    z.meshes = [k for k in a.meshes if k.startswith("云山")]
    z.materials = ["宫灯红纱.001", "暖绢窗"]
print("FuHai", z.worlds, z.meshes, z.materials, flush=True)
s.world = z.worlds[0]
skygraph = s.world.node_tree
skygraph.animation_data_clear()
sky = next(n for n in skygraph.nodes if n.bl_idname == "ShaderNodeTexSky")
bg = next(n for n in skygraph.nodes if n.type == "BACKGROUND")
tint = bg.inputs[0].links[0].from_node
sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
sun.animation_data_clear()
sun.data.animation_data_clear()
sun.data.angle = radians(2.55)
tree = s.compositing_node_group
tree.animation_data_clear()
mist = s.world.mist_settings
mist.start = 5
mist.depth = 1720
mist.falloff = "LINEAR"
ramp = next(n for n in tree.nodes if n.type == "VALTORGB").color_ramp
for el, (x, y) in zip(
    ramp.elements, [(0, 0), (0.065, 0.067), (0.23, 0.255), (0.69, 0.76), (0.988, 0.925), (1, 0.59)]
):
    el.position = x
    el.color = (y, y, y, 1)
weight = next(n for n in tree.nodes if n.type == "MATH")
hue = next(n for n in tree.nodes if n.type == "MIX")
sun.name = "暮光 · 宫墙长影"
for frames, ray, elev, strength, shade, amb, tcol, mcol, haze, exp in [
    (
        (1, 552),
        (0.48, -0.84, -0.345),
        18,
        7.38,
        (1, 0.695, 0.405),
        0.182,
        (0.77, 0.926, 1),
        (0.64, 0.54, 0.465),
        0.88,
        0.08,
    ),
    (
        (553, 624),
        (-0.88, 0.39, -0.293),
        15,
        7.46,
        (1, 0.64, 0.323),
        0.167,
        (0.75, 0.87, 1),
        (0.59, 0.44, 0.33),
        0.84,
        0.04,
    ),
    (
        (625, 936),
        (0.84, 0.565, -0.348),
        14,
        5.8,
        (1, 0.606, 0.278),
        0.168,
        (0.75, 0.87, 1),
        (0.59, 0.44, 0.33),
        0.45,
        0.12,
    ),
    (
        (937,),
        (-0.85, 0.49, -0.286),
        15,
        7.1,
        (1, 0.595, 0.30),
        0.158,
        (0.74, 0.85, 1),
        (0.54, 0.365, 0.25),
        0.82,
        0.10,
    ),
    (
        (1010,),
        (-0.86, 0.49, -0.226),
        11,
        6.3,
        (1, 0.544, 0.237),
        0.143,
        (0.68, 0.805, 1),
        (0.55, 0.366, 0.258),
        0.84,
        0.19,
    ),
    (
        (1080,),
        (-0.82, 0.47, -0.14),
        8,
        3.7,
        (1, 0.48, 0.205),
        0.119,
        (0.59, 0.735, 1),
        (0.435, 0.32, 0.278),
        0.83,
        0.26,
    ),
    (
        (1081,),
        (-0.82, 0.44, -0.145),
        8,
        2.94,
        (1, 0.515, 0.315),
        0.116,
        (0.54, 0.69, 1),
        (0.323, 0.272, 0.287),
        0.87,
        0.14,
    ),
    (
        (1164,),
        (-0.79, 0.42, -0.18),
        8,
        1.38,
        (0.536, 0.606, 0.88),
        0.108,
        (0.31, 0.54, 1),
        (0.127, 0.16, 0.247),
        0.91,
        0.035,
    ),
    (
        (1248, 1249),
        (-0.88, 0.37, -0.214),
        8,
        1.14,
        (0.378, 0.596, 1),
        0.111,
        (0.24, 0.48, 1),
        (0.079, 0.133, 0.214),
        0.93,
        0.04,
    ),
    (
        (1439,),
        (-0.88, 0.37, -0.22),
        8,
        1.055,
        (0.33, 0.59, 1),
        0.108,
        (0.237, 0.481, 1),
        (0.079, 0.133, 0.214),
        0.93,
        0.01,
    ),
]:
    for f in frames:
        key(sun, "rotation_euler", f, Vector(ray).to_track_quat("-Z", "Y").to_euler())
        key(sun.data, "energy", f, strength)
        key(sun.data, "color", f, shade)
        key(sky, "sun_elevation", f, radians(elev))
        key(bg.inputs[1], "default_value", f, amb)
        key(tint.inputs[2], "default_value", f, (*tcol, 1))
        key(hue.inputs[7], "default_value", f, (*mcol, 1))
        key(weight.inputs[1], "default_value", f, haze)
        key(s.view_settings, "exposure", f, exp)
far = coll("80 · 金晖远山")
for j, mesh in enumerate(z.meshes):
    o = obj(far, "层峦 · " + str(j), mesh)
    o.location = (193, -576, -1)
    o.scale = (5.95, 5.95, 6.5)
    o.rotation_euler.z = -0.21
for o in s.objects:
    if o.name.startswith("长天 · 西山余脉"):
        o.hide_render = True
# Preserve original pavilion lights in local space, with compensation for the changed sunset direction.
inter = coll("81 · 蓬岛绢光")
for name, p, t, sz, h, watts in [
    ("北天 · 勾檐", (-9, 5.72, 12), (0, 0, 6), 6, (0.54, 0.74, 1), 1080),
    ("日晷 · 瓦面反射", (9, 0.72, 11), (0, 0.72, 7), 4, (1, 0.71, 0.40), 385),
    ("廊下 · 天光", (-5, -9.28, 4), (0, -2.28, 4.5), 7, (0.74, 0.835, 1), 122),
    ("湖上反射", (-5, -10.28, 7), (0, 5.72, 3), 13, (0.82, 0.87, 1), 525),
    ("檐下暖光", (-6.8, -3.45, 4), (-2.7, -2.28, 3.6), 2.5, (1, 0.54, 0.238), 74),
    ("绢窗漫反射", (-0.6, 0.19, 4.23), (0, 1.3, 2.2), 1.7, (1, 0.504, 0.18), 29),
]:
    area(inter, name, Vector(p) + Vector((1300, 0, 0)), Vector(t) + Vector((1300, 0, 0)), sz, h, watts)
for sign in (-1, 1):
    area(
        inter,
        "照壁 · 宫灯映射",
        (1300 + 2.75 * sign, -2.93, 3.3),
        (1300 + 2.75 * sign, -2.28, 2.15),
        0.74,
        (1, 0.322, 0.09),
        13.8,
    )
    pt(inter, "廊下暗返", (1300 + 2.75 * sign, -2.38, 3.47), 0.29, (1, 0.386, 0.12), 15)
for m, ls in zip(
    z.materials, [[(1, 2.48), (553, 2.77), (936, 4.02)], [(1, 0.46), (553, 0.56), (936, 0.94)]]
):
    m.node_tree.animation_data_clear()
    anim(shader(m).inputs["Emission Strength"], "default_value", ls)
for o in next(k for k in b.data.collections if k.name.startswith("临水阁")).all_objects:
    if o.type != "MESH":
        continue
    for sl in o.material_slots:
        if not sl.material:
            continue
        if sl.material.name.startswith("宫灯红纱"):
            sl.material = z.materials[0]
        if sl.material.name == "暖绢窗":
            sl.material = z.materials[1]
    if o.name.startswith("十六骨"):
        old = o.location.copy()
        phase = old.x + 2 * old.y
        for f in range(549, 946, 6):
            a = 0.026 * sin(0.096 * f + phase) + 0.012 * cos(0.15 * f + 0.38 * phase)
            key(o, "location", f, old + Vector((-0.687 * sin(a), 0, 0.687 * (1 - cos(a)))))
            key(o, "rotation_euler", f, (0, a, o.rotation_euler.z))
exterior = coll("82 · 金波与檐影")
area(exterior, "石阶反天", (247, -244, 11), (268, -260, 4), (22, 8), (0.73, 0.835, 1), 2230)
area(exterior, "石檐晕金", (269, -291, 20), (277, -258, 13), (9, 18), (1, 0.646, 0.286), 3070)
area(exterior, "池畔柔光", (257, -261, 6.3), (263, -264, 3), (4, 2.6), (0.90, 0.86, 0.74), 119)
lake = coll("83 · 水阁明灭")


def night(n):
    return [
        (1, 0),
        (943, 0),
        (1045, n * 0.15),
        (1095, n * 0.42),
        (1187, n * 0.85),
        (1264, n),
        (1440, n),
    ]


area(lake, "蓝绸 · 岛后边光", (155, -552, 51), (193, -576, 12), 25, (0.41, 0.64, 1), night(38440))
area(lake, "铜光 · 金顶", (217, -591, 34), (193, -576, 22), 12, (1, 0.735, 0.386), night(6950))
area(lake, "水面漫射", (188, -622, 15), (193, -576, 4), (42, 12), (0.53, 0.67, 1), night(8920))
area(lake, "霞光 · 画舫", (170, -684, 6.7), (175, -671, 2), (16, 3.6), (1, 0.65, 0.341), night(585))
area(lake, "淡月 · 画舫", (180, -667, 12), (172, -673, 3), 9, (0.59, 0.72, 1), night(2150))
for side in (-1, 1):
    area(
        lake,
        "石基 · 岸灯漫反射",
        (193 + side * 29, -604, 8),
        (193 + side * 20, -590, 1.5),
        6,
        (1, 0.471, 0.15),
        night(930),
    )
for m in ma:
    if m.name.startswith(("绿琉璃", "黄琉璃", "碧釉", "金黄釉")):
        q = shader(m)
        q.inputs["Coat Weight"].default_value = 0.245
        q.inputs["Coat Roughness"].default_value = 0.19
    if m.name.startswith(("大漆", "朱漆")):
        q = shader(m)
        q.inputs["Coat Weight"].default_value = 0.21
        q.inputs["Coat Roughness"].default_value = 0.27
s.frame_set(1)
runfile("finish_light.py")
for f, ev in [(1, -0.21), (120, -0.21), (121, -0.405), (552, -0.405)]:
    key(s.view_settings, "exposure", f, ev)
runfile("lens.py")
if first:
    runfile("sculpt.py")
s.frame_set(1)
s["运镜方案"] = "临水观澜 · 十二铜兽 · 灯影入帘 · 炉盖与金顶 · 蓝调夜泊"
s["制作说明"] = "金晖版 / 宽银幕 / 1920 × 816 / 24fps / 60秒。F12 可独立渲染镜头原画。"
s["通道校样"] = "原生 Cycles 画面，调色与声音单独合成。"
s["时间线"] = "1–120 海晏堂 / 121–552 生肖 / 553–936 临水阁 / 937–1440 海岳开襟"
if "save" in args:
    s.frame_start = 1
    s.frame_end = 480
    s.frame_set(1)
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.denoising_use_gpu = False
    s.cycles.samples = 36
    s["工作区"] = "海晏堂水法与十二生肖"
    b.context.preferences.filepaths.save_version = 0
    dest = "Fountains.blend"
    b.ops.wm.save_as_mainfile(filepath=str(root / dest), compress=True, relative_remap=False)
    (root / "分镜表.json").write_text(json.dumps(takes, ensure_ascii=False, indent=2), "utf8")
