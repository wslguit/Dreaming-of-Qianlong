"""AgX display-referred RGB16 to the golden print. Frame index seeds the grain."""

import numpy as np
from PIL import Image, ImageFilter

W, H = 1920, 816
# Transform after AgX. Mild tungsten response in the highlights and slate blue in the toe.
lut = np.empty((65536, 3), "f")
for ch, curve in enumerate(
    [
        [0.014, 0.040, 0.145, 0.323, 0.584, 0.812, 0.964, 0.997],
        [0.023, 0.053, 0.165, 0.336, 0.570, 0.802, 0.946, 0.991],
        [0.035, 0.065, 0.181, 0.349, 0.550, 0.767, 0.919, 0.972],
    ]
):
    lut[:, ch] = np.interp(
        np.linspace(0, 1, 65536), [0, 0.054, 0.166, 0.34, 0.55, 0.78, 0.94, 1], curve
    )
yy, xx = np.ogrid[-1 : 1 : H * 1j, -1 : 1 : W * 1j]
shade = (1 - 0.175 * ((xx * xx + yy * yy) * 0.5) ** 1.55).astype("f")


def grade(raw, f):
    a = raw.astype("f") / np.float32(65535)
    # Reject isolated white noise, never moving edges or adjacent drops.
    g = a[:, :, 1]
    high = np.maximum(np.maximum(g[:-2, 1:-1], g[2:, 1:-1]), np.maximum(g[1:-1, :-2], g[1:-1, 2:]))
    y, x = np.where(g[1:-1, 1:-1] > high + 0.275)
    y += 1
    x += 1
    a[y, x] = a[y, x] * 0.33 + 0.1675 * (a[y - 1, x] + a[y + 1, x] + a[y, x - 1] + a[y, x + 1])
    luma = a[:, :, 0] * 0.255 + a[:, :, 1] * 0.681 + a[:, :, 2] * 0.064
    a *= 0.893 if f < 121 else 0.86
    a += luma[:, :, None] * (0.107 if f < 121 else 0.14)
    bloom = Image.fromarray(np.uint8(np.clip((a - 0.51) * 505.0, 0, 255))).resize(
        (W // 4, H // 4), Image.Resampling.BOX
    )
    for radius, gain in [(1.64, 0.122), (9, 0.093)]:
        glow = bloom.filter(ImageFilter.GaussianBlur(radius)).resize((W, H), Image.Resampling.BILINEAR)
        a += np.asarray(glow, dtype="f") * (gain / 255.0) * (1 - a)
    for c in range(3):
        a[:, :, c] = lut[np.uint16(np.clip(a[:, :, c], 0.0, 1.0) * 65535 + 0.49), c]
    a *= shade[:, :, None]
    a += np.random.default_rng(f + 9047).standard_normal((H, W, 1), dtype="f") * 0.00305
    return Image.fromarray(np.uint8(np.clip(a * 255 + 0.5, 0, 255)))


def develop(raw, f):
    # The lacquer and candlelight already carry the warmth. Keep the whites on the paper neutral.
    if 553 <= f <= 936:
        a = raw.astype(np.float32)
        a *= np.asarray([0.982, 1.0, 1.041], np.float32)
        raw = np.uint16(np.clip(a, 0, 65535))
    return grade(raw, f)
