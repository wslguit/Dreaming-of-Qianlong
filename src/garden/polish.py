import bpy as b
from pathlib import Path

root = Path(b.data.filepath).parent
s = b.context.scene
b.data.objects["27 竹亭"].location.y = -227
s.frame_set(9)
s.camera.location = (71, -320, 12)
s.camera.data.lens = 18
from mathutils import Vector

s.camera.rotation_euler = (
    (Vector((71, -270, 5)) - s.camera.location).to_track_quat("-Z", "Y").to_euler()
)
for o in list(s.objects):
    if o.type == "MESH" and o.data.name.startswith("远树"):
        if 44 < o.location.x < 103 and -355 < o.location.y < -310:
            b.data.objects.remove(o, do_unlink=True)
        else:
            o.scale *= 0.84
s.frame_set(7)
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(root / "Garden.blend"), compress=True, relative_remap=False)
