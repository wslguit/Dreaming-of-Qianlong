"""Closed surface nets for bronze animal portrait casting. Units in metres, +Z up, front is -Y."""

import numpy as np, math
from pathlib import Path
from math import sin, cos, pi
import hashlib

# cranial breadth, skull height, length of snout, maxilla width, eye spacing, eye height, angle at eye
morph = [
    (0.176, 0.196, 0.362, 0.082, 0.125, 1.421, 41),
    (0.246, 0.243, 0.425, 0.154, 0.192, 1.445, 51),
    (0.255, 0.251, 0.334, 0.151, 0.145, 1.447, 31),
    (0.181, 0.213, 0.298, 0.087, 0.132, 1.427, 53),
    (0.233, 0.241, 0.454, 0.156, 0.152, 1.439, 33),
    (0.207, 0.148, 0.364, 0.136, 0.157, 1.391, 44),
    (0.183, 0.267, 0.481, 0.12, 0.143, 1.473, 51),
    (0.186, 0.244, 0.369, 0.111, 0.145, 1.453, 50),
    (0.199, 0.234, 0.276, 0.115, 0.101, 1.428, 26),
    (0.163, 0.208, 0.332, 0.096, 0.131, 1.426, 58),
    (0.204, 0.239, 0.397, 0.12, 0.133, 1.447, 39),
    (0.238, 0.226, 0.385, 0.137, 0.164, 1.428, 48),
]


def eyeinfo(i):
    w, h, d, m, x, z, angle = morph[i]
    y = -[0.165, 0.161, 0.219, 0.149, 0.213, 0.213, 0.158, 0.168, 0.218, 0.134, 0.190, 0.163][i]
    return (x, y, z, angle)


def make(i, detail=0.0034):
    cache = Path(__file__).resolve().parent / "铸模"
    cache.mkdir(exist_ok=True)
    dest = cache / (
        "%02d-" % i
        + hashlib.sha1(Path(__file__).read_bytes() + str(detail).encode()).hexdigest()[:9]
        + ".npz"
    )
    if dest.exists():
        data = np.load(dest)
        return data["vertices"], data["faces"]
    L = np.array([-0.339, -0.594, 0.799], dtype=np.float32)
    M = np.array([0.339, 0.304, 1.765], dtype=np.float32)
    shape = np.ceil((M - L) / detail).astype("i")
    axes = [np.arange(n, dtype="f") * detail + l for l, n in zip(L, shape)]
    vol = np.full(shape, 0.4, dtype="f")

    def put(c, r, k=0.023, cut=False, rot=0, roll=0, p=2):
        # p is the power of the superellipsoid. Subtract eye, nose and mouth cavities after uniting the main masses.
        w, d, h = r
        ca, sa = cos(rot), sin(rot)
        cb, sb = cos(roll), sin(roll)
        margin = (
            np.array(
                [
                    w * abs(cb) + abs(sb) * h,
                    d * abs(ca) + abs(sa) * (h + w * abs(sb)),
                    h + abs(sa) * d + w * abs(sb),
                ]
            )
            + k * 2
            + 0.021
        )
        bounds = [
            slice(
                max(0, int(np.floor((o - g - l) / detail))),
                min(n, int(np.ceil((o + g - l) / detail)) + 1),
            )
            for o, g, l, n in zip(c, margin, L, shape)
        ]
        x = (axes[0][bounds[0]] - c[0])[:, None, None]
        y = (axes[1][bounds[1]] - c[1])[None, :, None]
        z = (axes[2][bounds[2]] - c[2])[None, None, :]
        Y = y * ca + z * sa if rot else y
        Z = z * ca - y * sa if rot else z
        X = x * cb + Z * sb if roll else x
        Z = Z * cb - x * sb if roll else Z
        if p == 2:
            f = (np.sqrt((X / w) ** 2 + (Y / d) ** 2 + (Z / h) ** 2) - 1) * min(r)
        else:
            f = ((abs(X / w) ** p + abs(Y / d) ** p + abs(Z / h) ** p) ** (1 / p) - 1) * min(r)
        block = vol[tuple(bounds)]
        a = -block if cut else block
        b = f
        out = np.minimum(a, b)
        if k:
            out -= np.maximum(k - abs(a - b), 0) ** 2 / (4 * k)
        block[:] = -out if cut else out

    w, h, d, m, _, _, _ = morph[i]
    ex, ey, ez, alpha = eyeinfo(i)
    # Neck, jaw, cranium, temple and the planes of the face.
    put((0, 0.039, 1.096), (0.140, 0.153, 0.222), 0.03, rot=0.17)
    put((0, 0.066, 1.21), (w * 0.92, 0.177, 0.236), 0.044, rot=-0.21)
    put((0, -0.012, 1.368 if i != 5 else 1.342), (w, 0.205 if i not in (5, 9) else 0.192, h), 0.041)
    put((0, -0.125, 1.29), (w * 0.80, 0.142, 0.161), 0.042, rot=0.13)
    if i == 9:
        put((0, -0.166, 1.354), (0.116, 0.14, 0.115), 0.015)
        put((0, -0.233, 1.307), (0.098, 0.161, 0.064), 0.013, rot=0.33)
        put((0, -0.208, 1.18), (0.085, 0.151, 0.05), 0.013, rot=-0.07)
    else:
        bridge = [0.064, 0.15, 0.12, 0.075, 0.111, 0.134, 0.11, 0.099, 0.074, 0.061, 0.099, 0.124][i]
        put(
            (0, -d * 0.47, 1.355 if i != 6 else 1.382),
            (bridge, d * 0.51, 0.125 if i not in (5, 0) else 0.084),
            0.024,
            rot=0.414 if i in [1, 6, 7, 8, 10] else 0.224,
        )
        put((0, -d * 0.66, 1.305), (m * 0.98, d * 0.355, 0.077), 0.02, rot=0.105, p=2.35)
        put(
            (0, -d * 0.685, 1.174), (m * 0.91, d * 0.345, 0.038 if i == 5 else 0.052), 0.021, rot=-0.056
        )
        if i in (1, 6, 11):
            put((0, -d + 0.012, 1.303), (m, 0.081, 0.091), 0.014, p=2.46)
        if i in (1, 6, 7):
            put((0, -0.16, 1.474), (w * 0.59, 0.114, 0.139), 0.025, rot=0.48)
        if i == 5:
            put((0, 0.052, 1.247), (0.281, 0.092, 0.208), 0.036, rot=0.27)
            put((0, -0.179, 1.35), (0.192, 0.186, 0.092), 0.026)
        if i == 8:
            put((0, -0.191, 1.407), (0.051, 0.081, 0.097), 0.027)
            put((0, -0.263, 1.334), (0.062, 0.053, 0.055), 0.016)
        if i == 11:
            put((0, -d - 0.044, 1.309), (0.119, 0.042, 0.08), 0.01, p=2.4)
    for side in (-1, 1):
        a = math.radians(alpha)
        put(
            (side * w * 0.67, -0.065, 1.276),
            (w * 0.352, 0.121, 0.126 if i != 5 else 0.078),
            0.027,
            rot=0.162,
        )
        put(
            (side * ex * 0.88, ey + 0.051, ez + 0.012),
            (0.085, 0.092, 0.085 if i != 5 else 0.052),
            0.023,
        )
        brow = 0.015 if i in (0, 3, 5, 9) else 0.029
        put(
            (side * ex * 0.871, ey + 0.007, ez + 0.047),
            (0.086, 0.053, brow),
            0.014,
            roll=side * (0.29 if i in (2, 4, 10) else 0.11),
        )
        if i in (2, 4, 10, 8, 3):
            put(
                (side * m * 0.49, -d + 0.044, 1.292), (m * 0.56, 0.077, 0.062), 0.014, roll=side * 0.063
            )
        if i in (1, 4, 6, 7, 11):
            put(
                (side * m * 0.562, -d + 0.024, 1.327),
                (0.068 if i != 7 else 0.049, 0.072, 0.060),
                0.015,
                rot=0.36,
                roll=side * 0.3,
            )
        if i in (1, 4, 7):
            put((side * w * 0.69, 0.004, 1.528), (0.102, 0.126, 0.078), 0.018, roll=side * 0.28)
        if i == 8:
            put((side * 0.121, -0.132, 1.355), (0.075, 0.106, 0.062), 0.019, roll=side * 0.35)
        if i == 2:
            put((side * 0.204, -0.041, 1.222), (0.077, 0.098, 0.115), 0.027, roll=-side * 0.52)
    if i in (0, 2, 3, 10):
        put((0, -d - 0.004, 1.328), (m * 0.504, 0.045, 0.035), 0.01)
    for side in (-1, 1):
        A = math.radians(alpha)
        put(
            (ex * side, ey - 0.007, ez),
            (0.057, 0.051, 0.039 if i not in (0, 3) else 0.046),
            0.007,
            True,
            roll=side * 0.19,
        )
        if i != 9:
            nx = m * (0.452 if i == 11 else 0.556 if i in (1, 4, 5, 6, 7) else 0.233)
            ny = -d - (
                0.081
                if i == 11
                else 0.061
                if i in (1, 6)
                else -0.002
                if i == 5
                else 0.043
                if i in (4, 7)
                else 0.041
            )
            put(
                (side * nx, ny, 1.334 if i != 11 else 1.314),
                (
                    0.016 if i not in (1, 4, 6, 11) else 0.024,
                    0.046,
                    0.028 if i in (1, 4, 6, 11) else 0.014,
                ),
                0.0047,
                True,
                rot=0.21,
                roll=-side * 0.49,
            )
    # A real recess for the nozzle, with a lifted lip.
    put((0, -d * 0.998, 1.232), (0.074, 0.178, 0.039), 0.005, True)
    put((0, -d * 0.916, 1.235), (m * 1.25, 0.142, 0.013), 0.006, True, rot=0.038)
    solid = vol < 0
    # Only allocate vertex positions for grid cells that have mixed signs.
    base = solid[:-1, :-1, :-1]
    sel = np.zeros_like(base)
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for u, v, t in corners[1:]:
        sel |= solid[u : u + base.shape[0], v : v + base.shape[1], t : t + base.shape[2]] != base
    ix = np.array(np.nonzero(sel), dtype="i").T
    index = np.full(shape, -1, dtype="i")
    index[tuple(ix.T)] = np.arange(len(ix), dtype="i")
    point = np.zeros((len(ix), 3), dtype="f")
    div = np.zeros(len(ix), dtype="f")
    q = [vol[tuple((ix + np.array(c, dtype="i")).T)] for c in corners]
    polygons = []
    for axis in range(3):
        bit = 4 >> axis
        for j, c in enumerate(corners):
            if j & bit:
                continue
            a = q[j]
            b = q[j + bit]
            cross = (a < 0) != (b < 0)
            point[cross] += c
            point[cross, axis] += a[cross] / (a[cross] - b[cross])
            div[cross] += 1
            if j:
                continue
            cells = ix[cross]
            dx = np.eye(3, dtype="i")[(axis + 1) % 3]
            dy = np.eye(3, dtype="i")[(axis + 2) % 3]
            face = np.stack(
                [index[tuple((cells - offset).T)] for offset in (0, dx, dx + dy, dy)], axis=1
            )
            back = a[cross] > 0
            face[back] = face[back, ::-1]
            polygons.append(face[(face >= 0).all(axis=1)])
    vertices = np.asarray(L + (ix + point / div[:, None]) * detail, dtype="f")
    faces = np.concatenate(polygons, 0)
    np.savez(dest, vertices=vertices, faces=faces)
    return vertices, faces


if __name__ == "__main__":
    import time

    for i in range(12):
        a = time.time()
        v, p = make(i)
        print(i, len(v), len(p), v.min(0), v.max(0), round(time.time() - a, 1), flush=True)
