import bpy as b, os, sys
from pathlib import Path
from mathutils import Vector

os.chdir(Path(__file__).resolve().parent)
s = b.context.scene
s.frame_set(155)
b.context.preferences.filepaths.save_version = 0
for o in list(s.objects):
    if o.name.startswith("水榭") or (
        abs(o.location.y + 8) < 0.01 and abs(o.location.x) < 0.01 and o.type == "MESH"
    ):
        print("replaced", o.name)
        b.data.objects.remove(o, do_unlink=True)
with b.data.libraries.load(os.path.abspath("Pavilion.blend"), link=False) as (src, dst):
    dst.collections = [n for n in src.collections if n.startswith("临水阁")]
g = dst.collections[0]
s.collection.children.link(g)
for ob in g.all_objects:
    ob.location.y -= 8.72
cam = b.data.cameras.new("观阁")
cam.lens = 43
cam.clip_end = 1000
cam.dof.use_dof = True
cam.dof.aperture_fstop = 3.2
o = b.data.objects.new(cam.name, cam)
s.collection.objects.link(o)
s.camera = o


def compose(xyz, at, lens):
    o.location = xyz
    v = Vector(at) - Vector(xyz)
    o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    cam.dof.focus_distance = v.length
    cam.lens = lens


compose((9.04, -32.87, 4.07), (0, -8.42, 4.616), 43)
s.render.resolution_x = 2520
s.render.resolution_y = 1600
s.render.filepath = "//临水阁与福海.png"
s.cycles.samples = 32
s.render.use_overwrite = True
s.render.image_settings.color_mode = "RGB"
s.name = "福海园景  ·  蓬岛瑶台"
s.render.resolution_percentage = 100
b.context.view_layer.update()
print("Imported", len(g.all_objects))
b.ops.wm.save_as_mainfile(filepath=os.path.abspath("Island.blend"), compress=True, relative_remap=False)
