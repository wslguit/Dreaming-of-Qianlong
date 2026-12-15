"""From the working second reel, produce ONE editable 1440-frame film scene, never saving over the source."""

import os, sys, json, math, bpy as b, random
from pathlib import Path
from math import sin, cos, pi, tau, radians, exp, sqrt, hypot, atan2
from mathutils import Quaternion, Vector, Matrix
import numpy as np

root = Path(__file__).resolve().parent
os.chdir(root)
base = root.parent
second = base / "desk"
sys.path.insert(0, str(base))
assert Path(b.data.filepath).resolve() == second / "Desk.blend"
args = sys.argv[sys.argv.index("--") + 1 :]
s = b.context.scene
r = s.render
ma = b.data.materials
s.frame_start = 1
s.frame_end = 1440
s.frame_set(1160)
r.resolution_x = 1920
r.resolution_y = 816
r.resolution_percentage = 100
r.fps = 24
r.fps_base = 1
r.use_motion_blur = True
r.motion_blur_shutter = 0.39
r.filepath = "//全片重渲/"
s.cycles.samples = 72
s.cycles.adaptive_threshold = 0.032
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.denoising_use_gpu = False
exec(compile((base / "materials.py").read_text("utf8"), "materials.py", "exec"), globals())
exec(compile((base / "profile.py").read_text("utf8"), "profile.py", "exec"), globals())
exec(compile((second / "props.py").read_text("utf8"), "props.py", "exec"), globals())


def part(file):
    exec(compile((root / file).read_text("utf8"), file, "exec"), globals())


boat = b.data.objects["渡水 · 画舫总控"]


def window(o, cut=1081, end=1248):
    for f, hide in [(1, True), (cut - 1, True), (cut, False), (end, False), (end + 1, True)]:
        key(o, "hide_render", f, hide)
        key(o, "hide_viewport", f, hide)
    return o


def ease(t, a, b):
    u = max(0, min(1, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def newmat(name, c, rough, metal=0.0, coat=0.0):
    m = mat(name, c, rough, metal)
    q = shader(m)
    q.inputs["Coat Weight"].default_value = coat
    q.inputs["Coat Roughness"].default_value = 0.24
    return m


def fresh():
    return random.Random(4091)


def closeup():
    global zoo
    zoo = coll("87 · 兰舟 · 帘影与金线")
    for n in ["silk.py", "hull.py", "lake.py", "lotus.py"]:
        if (root / n).is_file():
            part(n)
    for o in zoo.objects:
        if o.type != "EMPTY":
            window(o)


def distant():
    global zoo
    zoo = coll("88 · 海岳 · 飞檐与灯影")
    if (root / "eaves.py").is_file():
        part("eaves.py")
    for o in zoo.objects:
        if o.type != "EMPTY":
            window(o, 1081, 1440)


if "inspectonly" not in args:
    closeup()
    distant()
    if (root / "sky.py").is_file():
        part("sky.py")
    s["工作区"] = "梦回乾隆 · 金晖版 | 1–1440 帧 | 24 帧每秒 | 20 个镜头"
    s["时间线"] = (
        "海晏堂 1–552 ｜ 檐下 553–624 ｜ 入室 625–682 ｜ 茶 683–792 ｜ 香 793–936 ｜ 金顶 937–1080 ｜ 兰舟 1081–1248 ｜ 海岳开襟 1249–1440"
    )
    s["成片说明"] = "题字和片名由后期合成。连续渲染按镜头拆分，景深、快门和焦点已写入工程。"
    s.frame_set(1196)
    data = []
    markers = sorted([m for m in s.timeline_markers if m.camera], key=lambda m: m.frame)
    assert len(markers) == 20 and markers[0].frame == 1 and markers[-1].frame == 1249
    for i, m in enumerate(markers):
        lo = m.frame
        hi = markers[i + 1].frame - 1 if i < 19 else 1440
        lens = []
        focus = []
        for f in [lo, (lo + hi) // 2, hi]:
            s.frame_set(f)
            assert s.camera == m.camera, (m.name, s.camera.name)
            lens.append(round(s.camera.data.lens, 2))
            focus.append(round(s.camera.data.dof.focus_distance, 3))
        data.append(dict(first=lo, last=hi, name=m.camera.name, lens=lens, focus=focus))
    (root / "全片分镜.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf8")
    print("TIMELINE", data[-3:], flush=True)
    if "save" in args:
        s.frame_set(1183)
        b.context.preferences.filepaths.save_version = 0
        assert "FINISHED" in b.ops.wm.save_as_mainfile(
            filepath=str(root / "Reel.blend"), compress=True, relative_remap=False
        )
