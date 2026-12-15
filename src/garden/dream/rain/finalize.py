from pathlib import Path
import bpy as b, os

root = Path(__file__).resolve().parent
os.chdir(root)
s = b.context.scene
assert Path(b.data.filepath).resolve() == root / "Rain.blend"
o = b.data.objects["庭前芍药.414"]
o.hide_render = False
o.scale *= 1.45
for k in range(2):
    n = o.copy()
    o.users_collection[0].objects.link(n)
    n.rotation_euler.z += 2.12 + k * 2
    n.location.x += 0.21 * (-1) ** k
    n.location.y += 0.35 * (-1) ** k
    n.scale *= 0.87
s.frame_set(1)
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(root / "Rain.blend"), compress=True, relative_remap=False)
