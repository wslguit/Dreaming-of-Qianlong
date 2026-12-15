"""Validate or preview a film scene in a background Blender process. Never save over the scene."""

import argparse
import hashlib
import json
from math import isclose
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
data = bpy.data
shots = json.loads((ROOT / "manifests" / "shots.json").read_text("utf8"))
textures = json.loads((ROOT / "manifests" / "textures.json").read_text("utf8"))


def require(test, message):
    if not test:
        raise RuntimeError(message)


def check():
    require((scene.frame_start, scene.frame_end) == (1, 1440), "Expected frames 1 to 1440")
    require(scene.render.fps == 24 and scene.render.fps_base == 1, "Wrong frame rate")
    require((scene.render.resolution_x, scene.render.resolution_y) == (1920, 816), "Wrong camera gate")
    require(not data.libraries and not data.texts, "Unexpected linked data or scripts")
    require(not any(f.filepath != "<builtin>" for f in data.fonts), "External font found")
    actual = {}
    for im in data.images:
        if im.type in {"RENDER_RESULT", "COMPOSITING"} or im.source == "VIEWER":
            continue
        require(im.packed_file is not None, f"Missing image {im.name}")
        actual[im.name] = hashlib.sha256(im.packed_file.data).hexdigest()
    for name, spec in textures.items():
        if name.endswith(".hdr") or name == "rock_face_03_rough_4k.jpg":
            continue  # Only used during development, absent from the final material graph.
        require(actual.get(name) == spec["sha256"], f"Incorrect texture {name}")
    require(any("折枝梅" in name for name in actual), "Missing teapot artwork")
    markers = sorted((m.frame, m.camera.name) for m in scene.timeline_markers if m.camera)
    require(
        markers == [(k["first"], k["name"]) for k in shots] and len(markers) == 20,
        "Camera bindings changed",
    )
    end = 0
    for k in shots:
        a, z = k["first"], k["last"]
        require(a == end + 1 and a <= z, "Non-contiguous edit")
        for n, frame in enumerate([a, (a + z) // 2, z]):
            scene.frame_set(frame)
            cam = scene.camera
            require(cam.name == k["name"], f"Wrong camera at frame {frame}")
            require(isclose(cam.data.lens, k["lens"][n], abs_tol=0.006), f"Lens mismatch at {frame}")
            require(
                isclose(cam.data.dof.focus_distance, k["focus"][n], abs_tol=0.002),
                f"Focus mismatch at {frame}",
            )
        end = z
    require(end == 1440, "Wrong final frame")
    print(
        f"PASS | 20 cameras · 60 lens/focus samples · {len(actual)} packed images · "
        f"{len(data.objects):,} objects · {len(data.materials)} materials · "
        f"{sum(len(m.polygons) for m in data.meshes):,} stored faces",
        flush=True,
    )


# Collection name prefixes used for the original Cycles passes. Keep the sun on every set.
COMMON = ("47 ·", "51 ·")
COURT = (
    "81 ·",
    "83 ·",
    "临水阁",
    "62 ·",
    "63 ·",
    "73 ·",
    "74 ·",
    "48 ·",
    "49 ·",
    "46 ·",
    "44 ·",
    "37 ·",
    "36 ·",
    "33 湖",
    "31 林泉",
    "04 远瀛",
    "03 大水",
    "05 万花",
)
ROOM = (
    "82 ·",
    "83 ·",
    "85 ·",
    "86 ·",
    "01 海晏",
    "02 生肖",
    "03 大水",
    "04 远瀛",
    "05 万花",
    "08 水系",
    "09 谐奇",
    "10 谐奇",
    "11 方外",
    "12 养雀",
    "13 储水",
    "14 观水",
    "15 线法",
    "16 线法",
    "17 方河",
    "18 海岳",
    "19 海岳",
    "20 海岳",
    "61 ·",
    "63 ·",
    "70 ·",
    "71 ·",
    "72 ·",
    "74 ·",
) + tuple(f"{i} " for i in [*range(21, 30), *range(31, 40), 41, 44, 46, 49, 50])
LAKE = (
    "81 ·",
    "82 ·",
    "85 ·",
    "86 ·",
    "临水阁",
    "62 ·",
    "73 ·",
    "48 ·",
    "49 ·",
    "44 ·",
    "36 ·",
    "50 ·",
    "61 ·",
    "70 ·",
    "71 ·",
    "72 ·",
    "01 海晏",
    "02 生肖",
    "03 大水",
    "04 远瀛",
    "05 万花",
)


def render(args):
    require(args.frames and all(1 <= f <= 1440 for f in args.frames), "Use film frames 1–1440")
    require(64 <= args.width <= 8192 and 1 <= args.samples <= 65536, "Invalid width or samples")
    require(args.output is not None, "Select an output directory")
    args.output.mkdir(parents=True, exist_ok=True)
    r = scene.render
    r.resolution_x = args.width
    r.resolution_y = round(args.width * (9 / 16 if args.open_gate else 816 / 1920))
    r.resolution_percentage = 100
    r.use_motion_blur = False
    r.use_compositing = True
    r.use_persistent_data = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_depth = "16"
    r.image_settings.color_mode = "RGB"
    cy = scene.cycles
    cy.device = "CPU"
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_use_gpu = False
    cy.samples = args.samples
    cy.adaptive_min_samples = min(args.samples, 10)
    if args.device != "CPU":
        pref = bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type = args.device
        pref.refresh_devices()
        for dev in pref.devices:
            dev.use = dev.type == args.device
        require(any(d.use for d in pref.devices), f"No {args.device} device detected. Try CPU.")
        cy.device = "GPU"
    original = {c.name: c.hide_render for c in data.collections}
    for frame in args.frames:
        stem = f"{frame:04d}"
        dest = args.output / (stem + ".png")
        if dest.exists():
            raise FileExistsError(f"{dest} exists. Pick another output directory.")
        ignored = COMMON + (COURT if frame <= 552 else ROOM if frame <= 936 else LAKE)
        for col in data.collections:
            hide = col.name.startswith(ignored) and not any(
                o.type == "LIGHT" and o.data.type == "SUN" for o in col.objects
            )
            col.hide_render = original[col.name] or hide
        scene.frame_set(frame)
        r.filepath = str(dest)
        print("Preview", frame, scene.camera.name, flush=True)
        result = bpy.ops.render.render(write_still=True)
        require("FINISHED" in result and dest.stat().st_size > 0, "Missing render")


if __name__ == "__main__":
    require(bpy.app.background, "Use Blender in background mode")
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    p.add_argument("--frames", nargs="+", type=int)
    p.add_argument("--output", type=Path)
    p.add_argument("--width", type=int, default=960)
    p.add_argument("--samples", type=int, default=4)
    p.add_argument("--device", default="CPU")
    p.add_argument("--open-gate", action="store_true")
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if args.check:
        check()
    else:
        render(args)
