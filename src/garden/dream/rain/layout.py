import bpy as b, sys, os, json, hashlib
from mathutils import Vector
from pathlib import Path

os.chdir(here)
s = b.context.scene


def part(name):
    exec(compile(Path(name + ".py").read_text(encoding="utf-8-sig"), name + ".py", "exec"), globals())


exec(compile((here.parents[1] / "drawing.py").read_text("utf8"), "drawing.py", "exec"), globals())
ma = b.data.materials
(
    red,
    chest,
    blue,
    jade,
    gold,
    bronze,
    amber,
    green,
    slate,
    limestone,
    gray,
    edge,
    leaf,
    porcelain,
    cream,
) = [
    ma[n]
    for n in (
        "大漆 · 朱砂",
        "楠木油饰",
        "石青地仗",
        "石绿旋子",
        "铜鎏金",
        "包浆铜",
        "黄琉璃 · 蜜蜡",
        "绿琉璃 · 翡翠",
        "青筒瓦",
        "青白石 · 风化",
        "水磨砖",
        "石阶",
        "小叶",
        "天青小开片",
        "白釉云纹",
    )
]


def mark(obj, path, f, val):
    setattr(obj, path, val)
    obj.keyframe_insert(path, frame=f)


def keys(socket, values):
    for f, value in values:
        mark(socket, "default_value", f, value)


def lamp(n, p, q, size, power, tint):
    l = b.data.lights.new(n, "AREA")
    l.size = size
    l.energy = power
    l.color = tint
    o = place(l, p)
    o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    return l


def curves(obj):
    if obj.animation_data and obj.animation_data.action:
        for layer in obj.animation_data.action.layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    yield from bag.fcurves


def remap(obj, src, dst):
    for fc in curves(obj):
        for k in fc.keyframe_points:
            k.co_ui.x = float(np.interp(k.co.x, src, dst))
        fc.update()
