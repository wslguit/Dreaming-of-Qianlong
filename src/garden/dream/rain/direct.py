from pathlib import Path

here = Path(__file__).resolve().parent
exec(compile((here / "layout.py").read_text("utf8"), "layout.py", "exec"), globals())

s.frame_set(1)
s.timeline_markers.clear()
s.frame_start = 1
s.frame_end = 1440
s.render.fps = 24
for o in list(s.objects):
    if o.type == "CAMERA":
        b.data.objects.remove(o, do_unlink=True)
for obj in [
    s,
    s.world.node_tree,
    s.compositing_node_group,
    *b.data.lights,
    *[m.node_tree for m in ma if m.node_tree and m.name.startswith(("宫灯", "绢窗", "灯芯", "窗玻璃"))],
]:
    remap(
        obj,
        [1, 430, 1300, 1650, 1740, 1752, 1753, 1872, 1873, 1988, 2010, 2160],
        [1, 78, 394, 820, 925, 936, 937, 1080, 1081, 1156, 1220, 1440],
    )
sun = next(o for o in s.objects if o.type == "LIGHT" and o.data.type == "SUN")
sun.animation_data_clear()
sun.data.animation_data_clear()
bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
for fc in list(curves(s.world.node_tree)):
    if "inputs[1]" in fc.data_path and "Background" in fc.data_path:
        fc.mute = True
for a, z, dirn, energy, c in [
    (1, 408, (0.52, -0.84, -0.37), 4.3, (1, 0.782, 0.54)),
    (409, 936, (0.81, 0.64, -0.43), 3.8, (1, 0.61, 0.29)),
    (937, 1080, (0.87, 0.33, -0.22), 3.8, (1, 0.47, 0.18)),
    (1081, 1248, (0.53, 0.8, -0.14), 0.85, (0.98, 0.56, 0.39)),
    (1249, 1440, (0.72, 0.33, -0.38), 0.36, (0.47, 0.64, 1)),
]:
    for f in (a, z):
        mark(sun, "rotation_euler", f, Vector(dirn).to_track_quat("-Z", "Y").to_euler())
        mark(sun.data, "energy", f, energy)
        mark(sun.data, "color", f, c)
sun.data.angle = 0.052
for m in list(ma):
    if m.name.startswith("沉香"):
        remap(m.node_tree, [721, 936], [505, 936])
for o in list(s.objects):
    if o.name.startswith("沉香"):
        remap(o.data.shape_keys, [700, 721, 936, 980], [477, 505, 936, 1024])
    if o.name.startswith("生肖 · 珠"):
        o.animation_data_clear()
        o.hide_render = False
        remap(o.data.shape_keys, [1390, 1535], [120, 265])
    if o.name.startswith("大水法 · 水沫") or o.name.startswith("鹭 · "):
        o.animation_data_clear()
        o.hide_render = True
    if (
        o.users_collection
        and o.users_collection[0].name.startswith("38 ·")
        and o.type == "MESH"
        and 245 < o.matrix_world.translation.x < 268
    ):
        o.hide_render = True
boat = b.data.objects["渡水 · 画舫总控"]
boat.animation_data_clear()
for j in range(23):
    f = 1041 + 12 * j
    mark(boat, "location", f, (161 + j * 1.11, -674 + j * 0.106, -0.54 + 0.014 * sin(1.04 * j)))
    mark(boat, "rotation_euler", f, (0.011 * sin(j * 1.11), 0.005 * cos(0.84 * j), 0.095))
group("60 · 摄影")
shots = []


def cut(name, end, lens, ap, p, q, t, u=None, focus=None):
    start = 1 if not shots else shots[-1]["last"] + 1
    last = end * 24
    cam = b.data.cameras.new(name)
    cam.lens = lens
    cam.clip_start = 0.012
    cam.clip_end = 4250
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = ap
    obj = place(cam)
    s.timeline_markers.new(name, frame=start).camera = obj
    if not shots:
        s.camera = obj
    for j in range(9):
        k = j / 8
        f = round(start + (last - start) * k)
        k = 0.5 * k + 0.5 * (3 - 2 * k) * k * k
        loc = Vector(p).lerp(Vector(q), k)
        aim = Vector(t).lerp(Vector(u or t), k)
        mark(obj, "location", f, loc)
        mark(obj, "rotation_euler", f, (aim - loc).to_track_quat("-Z", "Y").to_euler())
        target = Vector(focus[0]).lerp(Vector(focus[1]), k) if focus else aim
        mark(cam.dof, "focus_distance", f, (target - loc).length)
    shots.append(dict(name=name, first=start, last=last, lens=lens))


cut(
    "01 雨落石阶",
    5,
    38,
    5.6,
    (245.8, -256.98, 0.156),
    (247.08, -257.28, 0.265),
    (248.22, -257.4, 0.034),
    (252.1, -258.1, 0.516),
    [(248.22, -257.4, 0), (256, -259, 1)],
)
cut(
    "02 兽首流珠",
    10,
    64,
    3.2,
    (258.04, -261.86, 3.36),
    (259.86, -262.18, 3.14),
    (262.08, -265.9, 2.95),
    (263.34, -265.54, 3.01),
)
cut(
    "03 海晏堂",
    17,
    31,
    6.3,
    (227.6, -257, 1.08),
    (231.7, -260, 7.7),
    (264, -260, 3.66),
    (270, -260, 5.54),
)
cut(
    "04 临水穿廊",
    21,
    33,
    4,
    (1295.6, -3.146, 2.78),
    (1298.65, -3.127, 2.89),
    (1298.7, -2.33, 2.97),
    (1300.28, -1.16, 2.84),
)
cut(
    "05 窗影入室",
    27,
    36,
    3.2,
    (1298.85, -2.62, 2.34),
    (1299.88, -1.92, 2.54),
    (1299.82, 1.04, 2.65),
    (1300.12, 1.16, 2.54),
)
cut(
    "06 天青茶汤",
    33,
    78,
    3.5,
    (1299.24, 0.035, 2.627),
    (1299.959, 0.207, 2.556),
    (1299.64, 1.12, 2.333),
    (1299.803, 1.147, 2.325),
    [(1299.47, 1.28, 2.35), (1299.86, 1.092, 2.31)],
)
cut(
    "07 篆烟",
    39,
    72,
    2.8,
    (1300.86, -0.42, 2.54),
    (1300.51, -0.284, 2.65),
    (1300.12, 1.213, 2.449),
    (1300.064, 1.21, 2.489),
)
cut("08 长春晚照", 45, 36, 8, (444, -1023, 153), (488, -990, 178), (330, -563, 28), (354, -545, 31))
cut(
    "09 荷塘归舟",
    52,
    32,
    4,
    (170.2, -696, 0.18),
    (171.95, -692.65, 0.625),
    (174, -671, 2.48),
    (177.88, -667, 2.97),
)
cut(
    "10 海岳开襟",
    60,
    43,
    4,
    (257, -681, 8.9),
    (251.3, -675.2, 8.1),
    (193, -576, 8.44),
    (193, -576, 8.8),
)
Path("镜头表.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2), encoding="utf8")
for module in ("art", "interior", "waterfront", "light", "take"):
    if Path(module + ".py").exists():
        part(module)
s.cycles.device = "CPU"
s.cycles.samples = 128
s.cycles.adaptive_threshold = 0.022
s.cycles.use_adaptive_sampling = True
s.cycles.max_bounces = 5
s.cycles.diffuse_bounces = 2
s.cycles.glossy_bounces = 3
s.cycles.use_denoising = True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.render.use_persistent_data = True
s.render.resolution_percentage = 100
s.render.resolution_x = 3840
s.render.resolution_y = 2160
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
s.render.image_settings.color_mode = "RGB"
s.render.filepath = "//母版/"
s["片名"] = "梦回乾隆 · 雨霁长春园"
s["后期"] = "60秒，独立音轨和景名见本目录。"
s.frame_set(1)
if "save" in sys.argv:
    b.context.preferences.filepaths.save_version = 0
    for im in b.data.images:
        if im.source == "FILE" and im.filepath and "PBR" in im.filepath:
            im.pack()
    b.ops.wm.save_as_mainfile(filepath=str(here / "Rain.blend"), compress=True, relative_remap=False)
