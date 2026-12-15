"""Synthesize strings, flute, percussion, room sound and the music bed."""

import numpy as np, wave


def record(root, folder):
    R = 48000
    N = 60 * R
    rng = np.random.default_rng(37117)
    U = rng.uniform
    pi = np.pi
    piano = np.zeros((N, 2), np.float32)
    flute = piano.copy()
    bed = piano.copy()
    hits = piano.copy()

    def smooth(x, k):
        y = np.cumsum(np.r_[np.zeros(k), x])
        return (y[k:] - y[:-k]) / k

    def add(dst, start, x, pan):
        i = int(start * R)
        y = dst[i : i + len(x)]
        y += x[: len(y), None] * np.sqrt([1 - pan, pan])

    def drift(t, hz):
        return np.interp(t, np.arange(int(t[-1] * hz) + 2) / hz, rng.normal(size=int(t[-1] * hz) + 2))

    def frequency(key):
        return 440 * 2 ** ((key - 69) / 12)

    def tsec(sec):
        return np.arange(round(R * sec)) / R

    def tail(t, d):
        return np.sin(np.clip((t[-1] - t) / d, 0, 1) * pi / 2) ** 2

    def string(s, k, g=0.12, p=0.38, bend=0, dur=4.15, harm=False):
        # Lightly inharmonic moving partials with independent damping and bow position.
        t = tsec(dur)
        freq = frequency(k)
        pluck = U(0.15, 0.285)
        slide = np.interp(
            t,
            [0, 0.056, 0.23, 0.41, 0.55, 0.73, 1.25],
            [0.08, 0, 0, bend * 0.35, bend, bend * 0.75, 0.02],
        )
        slide += 0.057 * np.sin(t * U(21, 29)) * np.minimum(t * 2, 1) * np.exp(-t * 0.83)
        phase = 2 * pi * freq / R * np.cumsum(2 ** ((slide + drift(t, 9) * 0.003) / 12))
        z = np.zeros(len(t))
        for n0 in range(1, min(23, int(15700 / freq)) + 1):
            pos = np.sin(n0 * pi * pluck)
            mode = phase * n0 * (1 + 0.000019 * n0**2)
            amp = (pos / (n0**1.17)) * (0.51 if harm and n0 % 2 else 1.0)
            z += (
                amp
                * np.exp(-t * (0.72 + freq * 0.00048 + n0**1.27 * 0.216))
                * np.sin(mode + U(-0.035, 0.035))
            )
            if n0 < 5:
                z += amp * 0.24 * np.sin(mode * 1.00081 + 0.48) * np.exp(-t * (1.16 + 0.24 * n0))
        noise = rng.normal(size=len(t))
        z = (z + np.exp(-t * 96) * (0.07 * smooth(noise, 6) + 0.009 * noise)) * (1 - np.exp(-1130 * t))
        # A quiet soundboard transient sets a different colour on each attack.
        for f in (112, 218, 387, 624):
            z += 0.043 * np.exp(-t * U(13, 29)) * np.sin(2 * pi * f * t) * np.minimum(t * 560, 1)
        add(piano, s, z * tail(t, 0.46) * g, p)

    def breath(s, k, length, g, p=0.68, entry=-0.36, leave=0.11):
        t = tsec(length)
        attack = np.clip(t / U(0.077, 0.161), 0, 1)
        env = attack * tail(t, min(0.266, 0.26 * length))
        env *= 0.898 + 0.069 * np.sin(12 * t + 0.1) + 0.025 * drift(t, 15)
        vibrato = U(25, 34)
        pitch = (
            entry * np.exp(-24 * t)
            + np.sin(vibrato * t + 0.29 * np.sin(6 * t)) * 0.102 * np.minimum(1, t * 1.95)
            + 0.022 * drift(t, 8)
            - leave * np.exp(-10 * (length - t))
        )
        phi = 2 * pi * frequency(k) * np.cumsum(2 ** (pitch / 12)) / R
        wind = rng.normal(size=len(t))
        air = smooth(wind, 9) - smooth(wind, 38)
        reed = (
            np.sin(phi)
            + (0.095 + 0.039 * np.sin(4 * t)) * np.sin(2 * phi + 0.26)
            + 0.067 * np.sin(3 * phi - 1.95)
            + 0.023 * np.sin(4 * phi + 0.6)
        )
        sig = 0.89 * env * reed + (0.134 * env + 0.234 * np.exp(-t * 15) * np.minimum(t * 50, 1)) * air
        add(flute, s, g * sig, p)

    def bowed(s, k, length, g, p):
        t = tsec(length)
        f = frequency(k)
        envelope = np.sin(pi * 0.5 * np.clip(t / 0.79, 0, 1)) ** 1.62 * tail(
            t, min(1.72, length * 0.29)
        )
        z = 0
        for j in range(3):
            shift = (j - 1) * 0.071 + 0.028 * drift(t, 6) + 0.069 * np.sin(t * U(25, 33) + U(0, pi))
            phase = 2 * pi * f * np.cumsum(2 ** (shift / 12)) / R + U(0, pi * 2)
            z += sum(np.sin(m * phase) * np.exp(-m * 0.185) * m**-1.17 for m in range(1, 11))
        add(bed, s, g * z * envelope * (1 + 0.078 * drift(t, 6)) * 0.554, p)

    def drum(s, f, g, p=0.5):
        t = tsec(1.48)
        phi = 2 * pi * f * t - 6.83 * np.exp(-t * 29)
        chan = (
            np.sin(phi) * np.exp(-t * 4.36)
            + 0.432 * np.sin(1.47 * phi) * np.exp(-t * 6.8)
            + 0.31 * np.sin(1.86 * phi) * np.exp(-t * 9.4)
            + 0.221 * smooth(rng.normal(size=len(t)), 6) * np.exp(-41 * t)
        )
        add(hits, s, g * chan * np.minimum(1, t * 491) * tail(t, 0.31), p)

    def bell(s, k, g, p=0.49):
        t = tsec(6.27)
        phi = frequency(k) * 2 * pi * t
        z = sum(
            amp * np.sin(ratio * phi) * np.exp(-decay * t)
            for ratio, amp, decay in [
                (1, 0.71, 0.576),
                (1.005, 0.38, 0.65),
                (2.08, 0.26, 1.15),
                (2.73, 0.182, 0.87),
                (3.922, 0.079, 1.55),
                (5.228, 0.045, 1.91),
            ]
        )
        add(hits, s, g * z * np.minimum(1, t * 221) * tail(t, 0.66), p)

    # Open on the stone, wait for the first drop to answer the low string.
    bell(0.14, 38, 0.066)
    string(0.56, 50, 0.16, 0.28)
    for s, k, g, bend in [
        (0.98, 62, 0.158, 0),
        (2.37, 64, 0.107, 0.45),
        (2.94, 69, 0.177, 0),
        (4.68, 71, 0.099, 0.26),
        (5.16, 74, 0.152, 0.07),
        (6.89, 71, 0.094, 0.35),
        (7.44, 69, 0.143, 0.05),
        (9.18, 57, 0.11, 0),
        (10.05, 50, 0.214, 0),
        (11.41, 57, 0.092, 0),
        (12.05, 62, 0.138, 0.22),
        (13.88, 66, 0.091, 0.26),
        (15.4, 62, 0.122, 0.15),
        (16.64, 57, 0.079, 0),
        (17.88, 45, 0.118, 0),
        (18.66, 62, 0.141, 0),
        (20.12, 64, 0.071, 0.17),
        (21.16, 69, 0.15, 0.5),
        (23.19, 66, 0.093, 0.42),
        (24.14, 64, 0.138, 0.26),
        (25.77, 62, 0.095, 0),
        (26.27, 57, 0.081, 0),
        (27.15, 59, 0.112, 0.51),
        (28.44, 64, 0.141, 0),
        (29.71, 69, 0.128, 0.19),
        (30.26, 71, 0.084, 0.64),
        (31.31, 69, 0.12, 0),
        (32.52, 64, 0.078, 0.14),
        (33.09, 62, 0.153, 0.57),
        (35.17, 57, 0.113, 0.37),
        (37.22, 59, 0.113, 0),
        (38.14, 61.99, 0.096, 0.28),
        (39.02, 50, 0.221, 0),
        (40.55, 57, 0.14, 0),
        (41.31, 62, 0.14, 0.69),
        (42.0, 66, 0.165, 0),
        (43.54, 71, 0.153, 0.31),
        (45.08, 74, 0.183, 0.39),
        (46.53, 71, 0.099, 0),
        (47.12, 69, 0.143, 0.29),
        (49.56, 66, 0.108, 0.69),
        (50.32, 64, 0.072, 0.54),
        (51.25, 62, 0.121, 0),
        (52.54, 57, 0.083, 0.15),
        (54.65, 62, 0.141, 0.22),
        (56.37, 57, 0.108, 0.18),
        (57.12, 50, 0.154, 0),
    ]:
        string(s + U(-0.017, 0.017), k, g, U(0.23, 0.41), bend)
    for a, tone, sec, g in [
        (5.57, 62, 1.45, 0.041),
        (6.92, 64, 0.68, 0.034),
        (7.49, 69, 1.97, 0.049),
        (10.06, 71, 1.44, 0.058),
        (11.35, 69, 0.87, 0.055),
        (12.06, 66, 1.67, 0.053),
        (13.52, 64, 0.92, 0.049),
        (14.31, 62, 2.08, 0.045),
        (21.32, 57, 1.72, 0.032),
        (23, 59, 0.69, 0.031),
        (23.54, 62, 2.42, 0.037),
        (33.41, 64, 1.87, 0.049),
        (35.13, 62, 1.41, 0.045),
        (36.39, 59, 0.83, 0.046),
        (37.11, 57, 1.44, 0.042),
        (39.09, 62, 1.78, 0.074),
        (40.67, 64, 0.798, 0.072),
        (41.32, 69, 1.61, 0.075),
        (42.72, 71, 1.01, 0.084),
        (43.51, 74, 1.88, 0.085),
        (45.16, 76, 1.51, 0.054),
        (46.5, 74, 0.87, 0.058),
        (47.15, 71, 1.57, 0.056),
        (48.51, 69, 2.17, 0.056),
        (50.55, 66, 1.31, 0.046),
        (51.66, 64, 0.81, 0.041),
        (52.41, 62, 2.29, 0.044),
    ]:
        breath(a, tone, sec, g, entry=U(-0.85, -0.15), leave=U(0.046, 0.28))
    for s, k, sec, g in [
        (0, 38, 7, 0.037),
        (4.65, 33, 6.21, 0.031),
        (9.22, 38, 5.91, 0.062),
        (13.45, 35, 4.76, 0.04),
        (17, 33, 4.78, 0.024),
        (20.71, 38, 5.89, 0.029),
        (25.61, 35, 5.04, 0.021),
        (29.2, 33, 5.17, 0.034),
        (33, 31, 5.04, 0.036),
        (36.51, 33, 4.85, 0.047),
        (38.52, 38, 5.33, 0.086),
        (41.69, 43, 5.31, 0.071),
        (44.73, 35, 5.21, 0.076),
        (48.16, 33, 5.76, 0.046),
        (52.01, 38, 6.65, 0.036),
    ]:
        for delta, weight, pan in [(0, 1, 0.49), (7, 0.49, 0.71), (12, 0.61, 0.23), (19, 0.224, 0.62)]:
            bowed(s + U(0, 0.21), k + delta, sec, g * weight, pan)
        if s > 36 and s < 47:
            bowed(s + 0.24, k + 24, sec, 0.021, 0.34)
    for s, num, g in [
        (4.49, 6, 0.041),
        (9.22, 10, 0.043),
        (20.64, 6, 0.035),
        (26.55, 7, 0.037),
        (38.23, 13, 0.072),
        (44.41, 11, 0.061),
        (54.16, 7, 0.034),
    ]:
        for i, k in enumerate([50, 52, 54, 57, 59, 62, 64, 66, 69, 71, 74, 76, 78][:num]):
            string(s + 0.054 * i + U(-0.009, 0.009), k, g, U(0.45, 0.59), 0, 2.45, True)
    for j, s in enumerate([0.12, 5.02, 10, 17, 21, 27.36, 33, 39, 45, 52, 57]):
        bell(s, 62 if s < 39 else 50, 0.039 if s != 39 else 0.113, 0.38 + 0.08 * (j % 3))
    for i in range(16):
        drum(33.83 + 0.75 * i, 73, 0.033 + i * 0.0041, 0.45)
    for s in [5, 10, 17, 27, 39, 42, 45, 52]:
        drum(s, 55, 0.194 if s in (39, 45) else 0.109)
    for j in range(9):
        drum(38.22 + 0.081 * j, 106 - j, 0.035 + j * 0.006, 0.32 + 0.04 * j)

    def room(a, level):
        # Diffuse cross-reflections and a tapered tail with high-frequency rolloff.
        for ch in (0, 1):
            ir = tsec(2.54)
            z = rng.normal(size=len(ir))
            z = (
                (smooth(z, 4) + smooth(z, 22) * 1.8)
                * np.exp(-ir * 3.04)
                * np.minimum(1, np.maximum(0, ir - 0.029) * 50)
            )
            z = z * level / np.linalg.norm(z)
            for d, v in [(U(0.018, 0.031), 0.104), (0.054, 0.084), (0.083, 0.054), (0.121, -0.061)]:
                z[int(d * R)] += v
            n = 1 << (len(a) + len(z) - 1).bit_length()
            wet = np.fft.irfft(
                np.fft.rfft(z, n) * np.fft.rfft(0.63 * a[:, ch] + 0.37 * a[:, 1 - ch], n), n
            )[:N]
            a[:, ch] += wet

    for t, l in [(piano, 0.385), (flute, 0.414), (bed, 0.308), (hits, 0.48)]:
        room(t, l)
    # Keep the time-locked drops, distant birds, tea and footsteps from the existing mix.
    with wave.open(str(root / "风物.wav"), "rb") as h:
        a = np.frombuffer(h.readframes(N), "<i2").reshape(N, 2).astype("f") / 32768
    t = tsec(60)
    a *= np.interp(
        t,
        [0, 1, 5, 10, 16, 17, 20, 21, 32, 33, 38, 39, 44, 45, 51, 55, 59.88],
        [
            0.6,
            0.86,
            0.91,
            1.19,
            0.72,
            0.54,
            0.91,
            0.76,
            1.0,
            1.14,
            1.0,
            0.51,
            0.48,
            0.99,
            1.18,
            0.91,
            0.11,
        ],
    )[:, None]
    # Disperse the repeating boat-wake cue into softer, irregular laplets under the last phrase.
    a *= np.interp(t, [0, 43.8, 45.9, 52, 54.9, 57, 60], [1, 1, 0.31, 0.25, 0.19, 0.11, 0.12])[:, None]
    for i in range(26):
        start = 44.6 + i * 0.488 + U(-0.169, 0.166)
        u = tsec(U(0.56, 1.39))
        ripple = smooth(rng.normal(size=len(u)), U(13, 35).__int__()) - smooth(
            rng.normal(size=len(u)), 117
        )
        shape = np.sin(u / u[-1] * pi) ** 2 * (1.0 + 0.08 * np.cos(u * U(13, 22)))
        add(a, start, ripple * shape * U(0.023, 0.07), U(0.175, 0.815))
    env = (np.clip(t / 0.341, 0, 1) * np.clip((60 - t) / 2.65, 0, 1))[:, None]
    for t in [piano, flute, bed, hits, a]:
        t *= env
    m = piano + flute + bed + hits

    def save(name, x):
        path = folder / (name + ".wav")
        print(
            name,
            "peak",
            round(float(np.max(abs(x))), 3),
            "rms",
            round(float(np.mean(x * x) ** 0.5), 4),
            flush=True,
        )
        assert np.max(abs(x)) < 0.997
        with wave.open(str(path), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(R)
            w.writeframes(np.round(x * 32767).astype("<i2").tobytes())

    for name, y in [
        ("丝弦", piano),
        ("箫声", flute),
        ("弦乐", bed),
        ("钟鼓", hits),
        ("长春引·雨霁", m),
        ("风物", a),
        ("合奏", m + a),
    ]:
        save(name, y)
