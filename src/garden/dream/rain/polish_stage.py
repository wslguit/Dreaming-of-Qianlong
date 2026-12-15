import bpy as b, bmesh
from pathlib import Path
from mathutils import Vector
from math import *

s = b.context.scene
# Redistribute the vessel relief along the actual curved porcelain shell.
pot = b.data.objects["小执壶 · 天青"]
bm = bmesh.new()
bm.from_mesh(pot.data)
bmesh.ops.delete(
    bm,
    geom=[f for f in bm.faces if pot.data.materials[f.material_index].name == "白釉云纹"],
    context="FACES",
)
bm.to_mesh(pot.data)
bm.free()
body = pot.data
for v in body.vertices:
    x = v.co.x - 1299.698
    y = v.co.y - 1.323
    z = v.co.z - 2.245
    r = hypot(x, y)
    if 0.05 < r < 0.086 and 0.016 < z < 0.132:
        n = (0.00156 + 0.00061 * cos(24 * atan2(y, x))) * sin(pi * (z - 0.016) / 0.116)
        v.co.x += x / r * n
        v.co.y += y / r * n
# Matte bronze, gold overglaze and a smooth cast finial.
for obj in s.objects:
    if obj.name.startswith("炉身 · 联珠"):
        obj.hide_render = True
    if obj.name.startswith("铜炉 · 错金"):
        for v in obj.data.vertices:
            if abs(v.co.x - 1300.054) < 0.164 and 0.09 < v.co.z - 2.246 < 0.174:
                v.co.x = 1300.054 + (v.co.x - 1300.054) * 0.994
                v.co.y = 1.213 + (v.co.y - 1.213) * 0.994
    if obj.name.startswith("铜炉") and not obj.name.startswith("铜炉 ·"):
        mod = obj.modifiers.new("盖钮圆光", "SUBSURF")
        mod.subdivision_type = "CATMULL_CLARK"
        mod.levels = 1
        mod.render_levels = 1
    if obj.name.startswith("捧扇过廊"):
        for child in obj.children_recursive:
            if child.type == "MESH":
                child.data = child.data.copy()
                for i, m in enumerate(child.data.materials):
                    if m.name.startswith("缎a44"):
                        child.data.materials[i] = b.data.materials["缎1d565b"]
    if obj.type == "CAMERA" and obj.name.startswith("07 "):
        obj.data.lens = 70
    if obj.type == "CAMERA" and obj.name.startswith("08 "):
        obj.data.lens = 58
    if obj.name.startswith("舟灯映水"):
        obj.data.energy = 37
    if obj.name.startswith("书房 · 尘光"):
        obj.visible_shadow = True
# Break up the synchronized night windows with an azimuthal variation in transmitted light.
for mat in list(b.data.materials):
    if not mat.name.startswith(("绢窗透光",)):
        continue
    t = mat.node_tree
    sh = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    coord = t.nodes.new("ShaderNodeNewGeometry")
    n = t.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 0.173
    n.inputs["Detail"].default_value = 2.1
    t.links.new(coord.outputs[0], n.inputs[0])
    cr = t.nodes.new("ShaderNodeValToRGB")
    r = cr.color_ramp
    r.elements[0].position = 0.26
    r.elements[0].color = (0.097, 0.027, 0.008, 1)
    r.elements[1].position = 0.655
    r.elements[1].color = (1, 0.505, 0.16, 1)
    t.links.new(n.outputs[0], cr.inputs[0])
    t.links.new(cr.outputs[0], sh.inputs["Emission Color"])
s.frame_set(1)
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=b.data.filepath, compress=True, relative_remap=False)
