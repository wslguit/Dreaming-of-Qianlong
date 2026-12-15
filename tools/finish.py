"""Make a redistributable copy from the open scene. Never save over the input."""

from pathlib import Path
import bpy as b
import sys

d = b.data
s = b.context.scene
folder = Path(sys.argv[-1]).resolve()
folder.mkdir(exist_ok=True, parents=True)
dest = folder / "Yuanmingyuan.blend"
assert dest != Path(d.filepath).resolve()
assert not len(d.libraries) and not len(d.texts)
assert not any([d.cache_files[:], d.volumes[:], d.sounds[:], d.movieclips[:]])
assert len(d.cameras) == 20
assert s.frame_end == 1440
assert len([m for m in s.timeline_markers if m.camera]) == 20
b.context.preferences.filepaths.save_version = 0
s.frame_set(1174)
b.context.view_layer.update()
dg = b.context.evaluated_depsgraph_get()
for ob in list(d.objects):
    if ob.type != "FONT":
        continue
    src = ob.evaluated_get(dg)
    mesh = d.meshes.new_from_object(src, depsgraph=dg)
    assert len(mesh.polygons) > 0, ob.name
    assert not ob.animation_data and not ob.constraints[:] and not ob.children[:]
    oldname = ob.name
    clone = d.objects.new("Inscription", mesh)
    for col in ob.users_collection:
        col.objects.link(clone)
    clone.parent = ob.parent
    clone.matrix_parent_inverse = ob.matrix_parent_inverse.copy()
    clone.matrix_basis = ob.matrix_basis.copy()
    clone.hide_render, clone.hide_viewport = ob.hide_render, ob.hide_viewport
    assert len(mesh.materials) == len(ob.data.materials)
    d.objects.remove(ob, do_unlink=True)
    clone.name = oldname
    mesh.name = oldname + " · relief"
    print("Inscription", oldname, len(mesh.polygons))
for cu in list(d.curves):
    if cu.users == 0 and hasattr(cu, "body"):
        d.curves.remove(cu)
for ft in list(d.fonts):
    if ft.filepath != "<builtin>":
        assert not ft.users
        d.fonts.remove(ft, do_unlink=True)
for img in d.images:
    if img.type in {"RENDER_RESULT", "COMPOSITING"} or img.source == "VIEWER":
        continue
    assert img.packed_file, img.name
    name = img.name if img.name.endswith(".jpg") else "plum-blossom.png"
    p = "//textures/" + name
    img.filepath_raw = p
    for packed in img.packed_files:
        if not packed.is_property_readonly("filepath"):
            packed.filepath = p
    print(
        "Packed",
        img.name,
        img.filepath,
        [(i.filepath, i.is_property_readonly("filepath")) for i in img.packed_files],
    )
for k in list(s.keys()):
    if k in {"游园说明", "片名", "复原说明", "后期", "通道校样", "制作说明", "工作区", "成片说明"}:
        del s[k]
s.name = "梦回乾隆 · 金晖"
s["Film"] = "Dreaming of Qianlong · Golden Light | 20 shots · 24 fps · F1–1440"
s["说明"] = "圆明园艺术复原。书房与水法为想象布景。成片另行调色、配乐与题字。"
s["Project"] = "https://github.com/wslguit/Dreaming-of-Qianlong"
s.render.filepath = "//renders/"
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.color_depth = "16"
s.render.use_persistent_data = False
s.cycles.device = "CPU"
s.cycles.denoising_use_gpu = False
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.cycles.use_denoising = True
for screen in d.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.overlay.show_overlays = False
            sp.shading.type = "SOLID"
            sp.shading.color_type = "MATERIAL"
            sp.clip_end = 5000
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 0
            sp.region_3d.view_camera_offset = (0, 0)

if d.filepath:
    b.ops.file.make_paths_relative()

s.frame_set(1174)
assert "FINISHED" in b.ops.wm.save_as_mainfile(filepath=str(dest), compress=True, relative_remap=False)
print("Saved", dest.stat().st_size)
