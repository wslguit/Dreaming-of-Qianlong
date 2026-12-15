"""Cross the threshold at the lantern and settle at the tea table."""

import wave
import numpy as np
import fountain


def cue(src, root):
    part = fountain.cue(src, root)
    R = 48000
    N = 40 * R
    M = 20 * R
    rng = np.random.default_rng(83612)
    t = np.arange(N) / R
    pi = np.pi

    def load(track):
        with wave.open(str(src / (track + ".wav")), "rb") as w:
            assert w.getframerate() == R and w.getnchannels() == 2 and w.getsampwidth() == 2
            return np.frombuffer(w.readframes(N), "<i2").reshape(-1, 2).astype("f") / 32768.0

    def env(keys):
        return np.interp(t, *zip(*keys)).astype("f")[:, None]

    def samples(sec):
        return np.arange(int(sec * R)) / R

    def add(dst, clock, signal, pan=0.5):
        for c in (0, 1):
            start = round(clock * R) + int(47 * abs(pan - 0.5)) * (int(pan > 0.5) != c)
            L = min(N - start, len(signal))
            if L > 0:
                dst[start : start + L, c] += np.sin(0.5 * pi * (pan if c else 1.0 - pan)) * signal[:L]

    def filt(x, n):
        c = np.cumsum(np.r_[0.0, np.pad(x, (n // 2, (n - 1) // 2), mode="reflect")])
        return (c[n:] - c[:-n]) / n

    def noise(u, lo=5, hi=61):
        z = rng.normal(size=len(u))
        return filt(z, lo) - filt(z, hi)

    def decay(u, length):
        return np.minimum(1.0, (u[-1] - u) / length) ** 2

    def soundroom(dst, level):
        # Short reflections off the wood are closer and less bright than the courtyard.
        mix = dst.copy()
        for ch in range(2):
            u = samples(1.72)
            ir = (
                (noise(u, 5, 55) + 1.3 * noise(u, 16, 149))
                * np.exp(-4.5 * u)
                * np.minimum(1, np.maximum(0, u - 0.013) * 44)
            )
            ir *= level / np.linalg.norm(ir)
            for sec, f in [(0.034, 0.135), (0.041, 0.076), (0.092, 0.082), (0.132, -0.051)]:
                ir[int((sec + 0.002 * ch) * R)] += f
            n = 1 << (len(dst) + len(ir) - 1).bit_length()
            mix[:, ch] += np.fft.irfft(
                np.fft.rfft(ir, n) * np.fft.rfft(0.74 * dst[:, ch] + 0.26 * dst[:, 1 - ch], n), n
            )[:N]
        return mix

    silk = load("丝弦") * 0.85 + load("弦乐") * 0.91 + load("箫声") * 1.04
    pulses = load("钟鼓") * 0.67
    air = load("风物") * env(
        [
            (0, 1),
            (20, 1.06),
            (22.76, 1.23),
            (26, 0.79),
            (27.3, 0.64),
            (30, 0.82),
            (34, 0.27),
            (36.35, 0.29),
            (38.3, 0.58),
            (39, 1.18),
            (40, 1.36),
        ]
    )
    spring = np.zeros_like(air)
    foley = spring.copy()
    att = spring.copy()
    for k, sig in [("silk", silk), ("perc", pulses), ("spring", spring), ("air", air)]:
        sig[:M] = part[k]

    # Preserve the decay of the first reel's two final attacks through the first cut of this one.
    def gong(sec, hz, gain, pan):
        u = samples(3.56)
        angle = 2 * pi * hz * u
        voice = sum(
            a * np.sin(f * angle) * np.exp(-k * u)
            for a, f, k in [
                (0.87, 1, 1.41),
                (0.41, 1.004, 1.68),
                (0.17, 2.033, 2.36),
                (0.092, 2.648, 3.95),
                (0.086, 3.837, 4.24),
            ]
        )
        add(att, sec, gain * voice * np.minimum(1.0, u * 170) * decay(u, 0.44), pan)

    def low(sec, hz, gain, pan=0.5):
        u = samples(1.62)
        th = 2 * pi * hz * u - 8.3 * np.exp(-32 * u)
        p = (
            np.sin(th) * np.exp(-3.64 * u)
            + 0.36 * np.sin(1.485 * th) * np.exp(-6.18 * u)
            + 0.18 * np.sin(2.05 * th) * np.exp(-9.16 * u)
        )
        p += 0.52 * noise(u, 7, 54) * np.exp(-32 * u)
        add(att, sec, p * gain * np.minimum(1.0, u * 414) * decay(u, 0.21), pan)

    for sec, f, g in [
        (20.0, 73.416, 0.096),
        (21 + 1 / 3, 55, 0.132),
        (23.0, 73.416, 0.059),
        (28.4167, 73.416, 0.038),
        (33.0, 55, 0.052),
        (39.0, 36.708, 0.063),
    ]:
        low(sec, f, g)
    for sec, f, g, pan in [
        (20.026, 369.99, 0.024, 0.34),
        (21.35, 293.665, 0.046, 0.63),
        (23.003, 440, 0.042, 0.31),
        (23.127, 659.255, 0.018, 0.24),
        (23.198, 880, 0.014, 0.21),
        (25.883, 739.99, 0.012, 0.55),
        (28.452, 220, 0.021, 0.63),
        (32.55, 587.33, 0.019, 0.62),
        (33.012, 146.83, 0.041, 0.42),
        (38.968, 293.665, 0.033, 0.46),
        (39.04, 440, 0.021, 0.61),
    ]:
        gong(sec, f, g, pan)
    # Match the water layer across the join, then acoustically close the garden behind the door.
    for c in range(2):
        u = samples(9.5)
        water = 0.29 * noise(u, 3, 26) + 0.54 * noise(u, 16, 135) + 0.36 * noise(u, 95, 258)
        water *= np.interp(
            u,
            [0, 0.62, 2, 3.79, 4.03, 4.56, 6, 7.1, 7.6, 9.49],
            [0.012, 0.057, 0.061, 0.065, 0.05, 0.026, 0.017, 0.013, 0.005, 0],
        )
        spring[int(19 * R) : int(28.5 * R), c] += water * np.clip(u / 0.8, 0, 1)
        # Soft continuous indoor air with different timing at each ear.
        air[:, c] += (noise(t, 34, 365) * 0.025 + noise(t, 9, 166) * 0.004) * np.interp(
            t, [0, 22.54, 25, 34, 38.52, 39.23, 40], [0, 0, 0.35, 0.57, 0.63, 1.31, 1.63]
        )
    for j in range(66):
        sec = rng.uniform(20.01, 24.68)
        u = samples(0.102)
        f = rng.uniform(752, 2342)
        add(
            spring,
            sec,
            np.sin(2 * pi * f * (u + 0.00344 * (np.exp(-48 * u) - 1)))
            * np.minimum(1.0, u * 462)
            * np.exp(-u * 72)
            * rng.uniform(0.00186, 0.00776),
            rng.uniform(0.13, 0.86),
        )
    # Two inlaid cuts under the spouts, the wood of a post crossing the lens, and the robe in the rear of the room.
    for when, wide, gain, pan, lo, hi in [
        (19.996, 0.204, 0.018, 0.34, 4, 53),
        (21.336, 0.196, 0.022, 0.67, 5, 51),
        (23.002, 0.34, 0.026, 0.54, 27, 153),
        (26.075, 0.214, 0.044, 0.26, 36, 273),
        (28.36, 0.34, 0.010, 0.65, 14, 93),
        (31.49, 0.396, 0.009, 0.38, 55, 376),
        (33.02, 0.29, 0.015, 0.66, 16, 101),
        (34.831, 0.353, 0.009, 0.22, 11, 63),
        (35.146, 0.239, 0.009, 0.31, 8, 67),
        (35.778, 0.382, 0.013, 0.57, 14, 82),
        (36.281, 0.46, 0.013, 0.78, 13, 94),
        (38.965, 0.716, 0.055, 0.45, 63, 495),
    ]:
        u = samples(wide * 4)
        amp = np.maximum(0.0, np.sin(pi * u / u[-1])) ** 3.4
        add(foley, when - wide * 2, gain * amp * noise(u, lo, hi), pan)
    for i in range(6):
        sec = 34.116 + 0.479 * i + rng.uniform(-0.031, 0.025)
        u = samples(0.31)
        heel = (np.sin(2 * pi * (91 - 23 * u) * u) * 0.19 + noise(u, 19, 234) * 0.7) * np.exp(-23 * u)
        rub = noise(u, 7, 120) * np.exp(-56 * u)
        add(
            foley,
            sec,
            (heel + rub * 0.63) * np.minimum(1.0, u * 182) * 0.068 * (0.77 + 0.22 * (i % 2)),
            0.26 + 0.096 * i,
        )
    # Porcelain and a delicate metallic answer as the camera moves away from the cup.
    for t0, hz, gain, pan in [
        (31.525, 1318.5, 0.0085, 0.58),
        (31.59, 1975.53, 0.0043, 0.49),
        (32.804, 1108.73, 0.0051, 0.42),
    ]:
        u = samples(1.17)
        add(
            foley,
            t0,
            gain
            * (np.sin(2 * pi * hz * u) + 0.25 * np.sin(2 * pi * hz * 2.485 * u))
            * np.minimum(1.0, u * 371)
            * np.exp(-7.45 * u),
            pan,
        )
    pulses += soundroom(att, 0.335)
    air += soundroom(foley, 0.26)
    # Smooth low-frequency join of matching reverb and water. Untouched film source through the cut.
    for x in [pulses, air, spring]:
        mismatch = x[M] - x[M - 1]
        x[M : M + 256] -= np.linspace(1.0, 0.0, 256, dtype="f")[:, None] * mismatch
    silk *= env(
        [
            (0, 1),
            (23, 1),
            (26, 0.968),
            (29, 1.04),
            (33, 0.981),
            (37.33, 1.02),
            (38.96, 0.86),
            (40, 0.91),
        ]
    )
    pulses *= env([(0, 1), (32, 1), (38, 1), (39, 0.827), (40, 0.91)])

    def save(dst, x):
        assert np.max(abs(x)) < 0.999 and np.isfinite(x).all()
        with wave.open(str(dst), "wb") as w:
            w.setnchannels(2)
            w.setframerate(R)
            w.setsampwidth(2)
            w.writeframes(np.round(x * 32767).astype("<i2").tobytes())

    return [silk, pulses, air, spring]
