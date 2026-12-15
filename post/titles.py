"""The bronze-zodiac titles, hand-drawn seal and closing inscription."""

from pathlib import Path
from functools import lru_cache
import math, json, os
import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
shots = json.loads((ROOT / "manifests/shots.json").read_text("utf8"))
syllables = [
    "海晏堂",
    "子鼠",
    "丑牛",
    "寅虎",
    "卯兔",
    "辰龙",
    "巳蛇",
    "午马",
    "未羊",
    "申猴",
    "酉鸡",
    "戌狗",
    "亥猪",
]
installed = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
fallback = os.getenv("QIANLONG_FONT") or (installed / "simkai.ttf")
stroke = Path(os.getenv("QIANLONG_BRUSH") or (installed / "STXINGKA.TTF"))
if not stroke.is_file():
    stroke = Path(fallback)
secondary = Path(os.getenv("QIANLONG_KAI") or (installed / "STKAITI.TTF"))
if not secondary.is_file():
    secondary = Path(fallback)


def check_fonts():
    if not stroke.is_file() or not secondary.is_file():
        raise SystemExit(
            "For --titles set QIANLONG_BRUSH and QIANLONG_KAI to local Chinese font files, or QIANLONG_FONT as a shared fallback."
        )


@lru_cache(None)
def seal(scale=4):
    # Square carved mark. Hand-drawn white-on-vermilion 長春.
    w = 44 * scale
    im = Image.new("RGBA", (w, w))
    d = ImageDraw.Draw(im)
    red = (166, 46, 28, 250)
    cream = (250, 237, 208, 232)
    d.rounded_rectangle((0, 0, w - 1, w - 1), radius=2 * scale, fill=red)
    d.rounded_rectangle(
        (2 * scale, 2 * scale, w - 1 - 2 * scale, w - 1 - 2 * scale),
        radius=scale,
        outline=cream,
        width=scale,
    )

    def trace(*a):
        d.line(
            [(round(x * scale), round(y * scale)) for x, y in zip(a[::2], a[1::2])],
            fill=cream,
            width=round(1.53 * scale),
            joint="curve",
        )

    trace(38, 7, 26, 7, 26, 22, 37, 22)
    trace(26, 12, 37, 12)
    trace(26, 17, 37, 17)
    trace(23, 23, 39, 23)
    trace(27, 23, 27, 37, 32, 35)
    trace(30, 23, 32, 30, 39, 37)
    trace(38, 26, 33, 31)
    trace(7, 9, 19, 9)
    trace(7, 14, 19, 14)
    trace(5, 19, 20, 19)
    trace(13, 6, 12, 16, 9, 22, 5, 26)
    trace(14, 19, 20, 26)
    trace(8, 25, 17, 25, 17, 37, 8, 37, 8, 25)
    trace(8, 31, 17, 31)
    p = np.array(im)
    rng = np.random.default_rng(133)
    p[rng.random((w, w)) < 0.041, 3] = 46
    return Image.fromarray(p)


@lru_cache(None)
def art(i):
    z = 4
    large = i == 0
    w, h = 202, 374 if large else 194
    text = syllables[i]
    panel = Image.new("RGBA", (w * z, h * z))
    size = 92 if large else 57
    font = ImageFont.truetype(str(stroke), size * z)
    d = ImageDraw.Draw(panel)
    for j, glyph in enumerate(text):
        x = (95 if large else 70) + ([0, -2, 1] if large else [0, 1])[j]
        y = 60 + 87 * j if large else 43 + 57 * j
        box = font.getbbox(glyph)
        origin = (x * z - (box[0] + box[2]) // 2, y * z - (box[1] + box[3]) // 2)
        d.text(origin, glyph, font=font, fill=(252, 239, 207, 250), stroke_width=0)
    if large:
        stamp = seal()
        panel.alpha_composite(stamp, (75 * z, 295 * z))
        small = ImageFont.truetype(str(secondary), 24 * z)
        for j, ch in enumerate("長春園"):
            d.text((166 * z, (37 + 34 * j) * z), ch, font=small, fill=(255, 241, 217, 232), anchor="mm")
    else:
        panel.alpha_composite(
            seal().resize((28 * z, 28 * z), Image.Resampling.LANCZOS), (56 * z, 142 * z)
        )
    mask = panel.getchannel("A")
    blur = mask.filter(ImageFilter.GaussianBlur(4.8 * z)).point(lambda x: min(215, int(x * 1.95)))
    drop = Image.new("RGBA", panel.size, (20, 13, 10, 0))
    drop.putalpha(blur)
    drop.alpha_composite(panel)
    return drop.resize((w, h), Image.Resampling.LANCZOS)


def add(frame, im):
    i = next(k for k, s in enumerate(shots) if s["first"] <= frame <= s["last"])
    lo, hi = shots[i]["first"], shots[i]["last"]
    if i == 0:
        lo += 12
        hi -= 7
    ease = min(
        1.0, max(0.0, min((frame - lo) / (14 if i == 0 else 4), (hi - frame) / (11 if i == 0 else 4)))
    )
    alpha = (1 - math.cos(math.pi * ease)) / 2
    if alpha > 0:
        overlay = art(i).copy()
        overlay.putalpha(overlay.getchannel("A").point(lambda v: round(v * alpha)))
        x, y = (53, 365) if i == 0 else ((1710, 539) if i % 2 else (65, 539))
        im.paste(overlay, (x, y + int(5 * (1.0 - alpha))), overlay)
    return im


@lru_cache(None)
def room():
    z = 4
    w, h = 179, 412
    a = Image.new("RGBA", (w * z, h * z))
    draw = ImageDraw.Draw(a)
    font = ImageFont.truetype(str(stroke), 79 * z)
    for j, glyph in enumerate("御案清供"):
        x, y = (82 + [1, -2, 0, 1][j]) * z, (55 + 76 * j) * z
        box = font.getbbox(glyph)
        draw.text(
            (x - (box[0] + box[2]) // 2, y - (box[1] + box[3]) // 2),
            glyph,
            font=font,
            fill=(254, 239, 204, 250),
        )
    mark = seal().resize((39 * z, 39 * z), Image.Resampling.LANCZOS)
    a.alpha_composite(mark, (63 * z, 329 * z))
    f = ImageFont.truetype(str(secondary), 23 * z)
    for j, glyph in enumerate("長春園"):
        draw.text((145 * z, (37 + 32 * j) * z), glyph, font=f, fill=(253, 241, 217, 235), anchor="mm")
    fade = (
        a.getchannel("A")
        .filter(ImageFilter.GaussianBlur(4.2 * z))
        .point(lambda x: min(234, int(x * 2.06)))
    )
    drop = Image.new("RGBA", a.size, (18, 14, 10, 0))
    drop.putalpha(fade)
    drop.alpha_composite(a)
    return drop.resize((w, h), Image.Resampling.LANCZOS)


def desk_title(f, im):
    if f <= 480:
        return add(f, im)
    if f <= 552:
        j = 11 if f <= 512 else 12
        lo, hi = shots[j]["first"], shots[j]["last"]
        alpha = min(1, (f - lo) / 4, (hi - f) / 4)
        overlay = art(j).copy()
        x, y = (1710, 539) if j == 11 else (65, 539)
    elif 631 <= f <= 679:
        alpha = min(1, (f - 631) / 10, (679 - f) / 9)
        overlay = room().copy()
        x, y = 77, 290
    else:
        return im
    opacity = (1 - np.cos(np.pi * alpha)) * 0.5
    overlay.putalpha(overlay.getchannel("A").point(lambda v: round(v * opacity)))
    im.paste(overlay, (x, y + int(4 * (1 - opacity))), overlay)
    return im


def soft(t):
    t = np.clip(t, 0.0, 1.0)
    return float(0.5 - 0.5 * np.cos(t * np.pi))


def halo(frame, radius, amount):
    opacity = (
        frame.getchannel("A")
        .filter(ImageFilter.GaussianBlur(radius))
        .point(lambda v: min(232, int(v * amount)))
    )
    sh = Image.new("RGBA", frame.size, (12, 9, 6, 0))
    sh.putalpha(opacity)
    sh.alpha_composite(frame)
    return sh


def trace(d, font, txt, x, y, col):
    a, b, c, e = font.getbbox(txt)
    if not font.getmask(txt).getbbox():
        raise ValueError("字库缺字 " + txt)
    d.text((round(x - (a + c) / 2), round(y - (b + e) / 2)), txt, font=font, fill=col)


@lru_cache(None)
def scene_name():
    z = 4
    w = 188
    h = 424
    frame = Image.new("RGBA", (z * w, z * h))
    d = ImageDraw.Draw(frame)
    main = ImageFont.truetype(str(stroke), 84 * z)
    for j, glyph in enumerate("海岳开襟"):
        trace(d, main, glyph, z * (79 + [2, -2, -1, 1][j]), (56 + 79 * j) * z, (254, 240, 210, 251))
    sub = ImageFont.truetype(str(secondary), 23 * z)
    for j, glyph in enumerate("長春園"):
        trace(d, sub, glyph, 144 * z, (36 + 32 * j) * z, (255, 242, 217, 238))
    frame.alpha_composite(seal(), (58 * z, 343 * z))
    return halo(frame, 4.2 * z, 2.2).resize((w, h), Image.Resampling.LANCZOS)


@lru_cache(None)
def lettering():
    # A slightly irregular baseline and fine gold leaf texture, with no extra slogan.
    z = 4
    w = 804
    h = 209
    frame = Image.new("RGBA", (w * z, h * z))
    d = ImageDraw.Draw(frame)
    for c, x, y, size in zip(
        "梦回乾隆", [139, 294, 453, 616], [99, 106, 101, 98], [167, 153, 161, 167]
    ):
        face = ImageFont.truetype(str(stroke), size * z)
        trace(d, face, c, x * z, y * z, (247, 229, 189, 255))
    raw = np.array(frame)
    v = np.linspace(0, 1, h * z, dtype="f")[:, None] * 11.0
    speck = np.random.default_rng(1223).normal(0, 5.4, size=raw.shape[:2]).astype("f")
    for i, basecolor in enumerate([255, 239, 204]):
        raw[:, :, i] = np.uint8(np.clip(basecolor - v * (i + 1) + speck, 0, 255))
    frame = Image.fromarray(raw)
    frame.alpha_composite(seal().resize((51 * z, 51 * z), Image.Resampling.LANCZOS), (703 * z, 103 * z))
    return halo(frame, 5.8 * z, 2.56).resize((w, h), Image.Resampling.LANCZOS)


def paste(im, panel, x, y, alpha):
    a = panel.copy()
    a.putalpha(a.getchannel("A").point(lambda v: round(v * alpha)))
    im.paste(a, (int(x), int(y)), a)


def title(f, im):
    if f <= 960:
        return desk_title(f, im)
    if 997 <= f <= 1076:
        a = soft(min((f - 997) / 14, (1076 - f) / 11))
        paste(im, scene_name(), 68, 295 + round((1 - a) * 5), a)
    if f >= 1344:
        t = soft((f - 1344) / 80)
        if t:
            im = im.point(lambda c: round(c * (1 - t * 0.926)))
        a = soft((f - 1350) / 24)
        if a:
            paste(im, lettering(), 558, 539 + round(8 * (1 - a)) - round(34 * soft((f - 1374) / 56)), a)
    return im
