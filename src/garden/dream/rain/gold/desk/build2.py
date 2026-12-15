"""Second reel of 金晖. Load the first approved .blend and save as a separate project."""

from pathlib import Path
import bpy as b, os, sys, numpy as np, json, math, random
from math import pi, tau, cos, sin, radians, sqrt, atan2, hypot, exp
from mathutils import Vector, Quaternion, Matrix

reel = Path(__file__).resolve().parent
base = reel.parent
os.chdir(reel)
assert Path(b.data.filepath).resolve() == base / "Fountains.blend"
flags = sys.argv[sys.argv.index("--") + 1 :]
s = b.context.scene
r = s.render
ma = b.data.materials
sys.path.insert(0, str(base))
exec(compile((base / "materials.py").read_text("utf8"), "materials.py", "exec"), globals())


def runfile(fn):
    exec(compile((reel / fn).read_text("utf8"), fn, "exec"), globals())


exec(compile((base / "profile.py").read_text("utf8"), "profile.py", "exec"), globals())
exec(
    compile((base.parent / "light" / "camera_math.py").read_text("utf8"), "camera_math.py", "exec"),
    globals(),
)
s.frame_start = 1
s.frame_end = 960
s.frame_set(701)
r.use_motion_blur = True
r.motion_blur_shutter = 0.39
r.resolution_x = 1920
r.resolution_y = 816
r.fps = 24
r.filepath = "//书房底片/"
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "16"
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.denoising_use_gpu = False
s.cycles.samples = 80
# Kept under the same room collection to use exactly the same atlas for guide passes.
zoo = coll("81 · 御案 · 灯影与陈设")
exec(compile((reel / "props.py").read_text("utf8"), "props.py", "exec"), globals())
for part in ["dolly.py", "lattice.py", "firebird.py", "tea.py", "textile.py", "scent.py", "mount.py"]:
    if (reel / part).is_file():
        runfile(part)
s.frame_set(481)
s["工作区"] = "前两段 1–960 帧 · 40 秒。第一段原工程独立保留。本段 481–960 帧。"
s["时间线"] = "海晏堂 1–552 ｜ 檐下 553–624 ｜ 入室 625–682 ｜ 茶 683–792 ｜ 香 793–936 ｜ 金顶 937 起"
if "save" in flags:
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(reel / "Desk.blend"), compress=True, relative_remap=False)
