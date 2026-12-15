group("40 · 日常分镜")


def shot(name, n, p, q, look, l):
    data = b.data.cameras.new(name)
    data.lens = l
    data.clip_end = 2600
    data.clip_start = 0.035
    o = place(data, p)
    s.timeline_markers.new(name, frame=n).camera = o
    for t, P in [(n, p), (n + 71, q)]:
        o.location = P
        o.rotation_euler = (Vector(look) - Vector(P)).to_track_quat("-Z", "Y").to_euler()
        o.keyframe_insert("location", frame=t)
        o.keyframe_insert("rotation_euler", frame=t)


shot("18 临水观荷", 18, (180.98, -713.48, 2.41), (182.44, -713.6, 2.38), (181.1, -707.7, 2.19), 36)
shot("19 水榭品茶", 90, (180.03, -722.9, 2.28), (181.14, -722.49, 2.14), (181, -718, 1.766), 43)
shot("20 泛舟", 162, (170, -695, 2.77), (175, -693, 2.36), (173.7, -673, 2.35), 31)
shot("21 花间园事", 234, (64.15, -311.6, 1.76), (65.52, -311.38, 1.62), (64.22, -305.54, 1.16), 47)
s.frame_start = 1
s.frame_end = 305
s.render.fps = 24
s.frame_set(18)
s.render.filepath = "//日常片段/"
s["游园说明"] = (
    "1–17 原机位，18–305 生活场景四镜。每镜 72 帧。35–40 集合为新增区域，37 画舫随总控移动。"
)
b.context.preferences.filepaths.save_version = 0
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.render.resolution_percentage = 100
b.ops.wm.save_as_mainfile(filepath=str(out / "Visitors.blend"), compress=True, relative_remap=False)
