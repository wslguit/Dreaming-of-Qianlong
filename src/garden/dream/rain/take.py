# Roll-off and reflected sky
for f, ev in [
    (1, 0.02),
    (408, 0.02),
    (937, 1.08),
    (1080, 1.08),
    (1081, 0.34),
    (1248, 0.25),
    (1249, 0.39),
    (1440, 0.39),
]:
    mark(s.view_settings, "exposure", f, ev)
for f, st in [(1, 0.79), (408, 0.79), (937, 0.63), (1080, 0.63)]:
    mark(bg.inputs[1], "default_value", f, st)
for o in s.objects:
    if (
        o.type == "MESH"
        and 239 < o.matrix_world.translation.x < 253
        and -279 < o.matrix_world.translation.y < -266
        and o.dimensions.z < 3.6
    ):
        print("Foreground", o.name, tuple(o.matrix_world.translation))
        if any(k in o.name for k in ["盆", "芍药", "缸", "花", "瓶"]):
            o.hide_render = True
    if o.name.startswith("沉香"):
        o.location.z += 0.042
    if o.name.startswith("船尾") or o.name.startswith("分波 · 船尾"):
        o.location.z = -0.012
    if o.name == "铜炉":
        o.location.z -= 0.003
    if o.name.startswith("错金") or o.name.startswith("铜炉 · 错金"):
        o.location.z -= 0.003
    if o.name.startswith("书房 · 尘光"):
        o.visible_shadow = False
    if o.name.startswith("07 篆烟"):
        o.data.dof.aperture_fstop = 1.86
    if o.name.startswith("08 长春晚照"):
        o.data.dof.aperture_fstop = 5.6
    if o.name.startswith("09 荷塘归舟"):
        o.data.dof.aperture_fstop = 2.5
for i in range(3):
    l = lamp("冷天光 · 屋脊", (197 + 22 * i, -605, 31), (193, -576, 18), 12, 0, (0.48, 0.65, 1))
    for f, en in [(1, 0), (1080, 0), (1100, 2264), (1249, 3670), (1440, 3670)]:
        mark(l, "energy", f, en)
# Repeated splashes need to continue beyond the close shot.
drops = b.data.objects["生肖 · 珠落玉盘"]
for fc in curves(drops.data.shape_keys):
    pts = list(fc.keyframe_points)
    basepts = [(p.co.x, p.co.y) for p in pts if 142 <= p.co.x < 162]
    for x, y in basepts:
        for start in [-160, -140, -120, -100, -80, -60, -40, 140, 160, 180, 200, 220, 240, 260, 280]:
            if x + start < 119 or x + start > 263:
                fc.keyframe_points.insert(x + start, y, options={"FAST"})
    fc.update()
