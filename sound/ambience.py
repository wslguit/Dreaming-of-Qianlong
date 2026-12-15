"""Create the time-locked foley layer. Notes advance the shared seeded generator."""

import numpy as np, wave


def record(folder):
    R = 48000
    rng = np.random.default_rng(124)
    N = R * 60
    M = np.zeros((N, 2))
    A = M.copy()

    def smooth(x, k):
        y = np.cumsum(np.r_[np.zeros(k), x])
        return (y[k:] - y[:-k]) / k

    def add(dst, start, x, pan):
        i = int(start * R)
        y = dst[i : i + len(x)]
        y += x[: len(y), None] * np.sqrt([1 - pan, pan])

    def note(start, key, gain, typ=0, dur=3, pan=0.5):
        t = np.arange(int(R * dur)) / R
        f = 440 * 2 ** ((key - 69) / 12)
        p = 2 * np.pi * f * t
        end = np.clip((dur - t) / min(0.48, dur * 0.34), 0, 1) ** 1.6
        if typ == 0:
            p += (
                0.06 * np.sin(28 * t)
                + 1.42 * np.exp(-23 * t)
                - 0.09 * np.cos(39 * t) * np.minimum(t * 5, 1)
            )
            x = sum(
                v * np.sin(p * k * (1 + 0.000063 * k * k)) * np.exp(-t * (0.69 + k * 0.53))
                for k, v in enumerate(
                    [
                        0,
                        0.86,
                        0.68,
                        0.51,
                        0.27,
                        0.201,
                        0.125,
                        0.12,
                        0.081,
                        0.066,
                        0.05,
                        0.035,
                        0.03,
                        0.018,
                        0.016,
                        0.019,
                    ],
                    0,
                )
            )
            x = x * (1 - np.exp(-800 * t)) + 0.14 * rng.normal(size=len(t)) * np.exp(-210 * t)
        elif typ == 1:
            p += (
                0.69 * np.sin(31 * t) * np.minimum(t * 2, 1)
                + 2.12 * np.exp(-34 * t)
                + 0.129 * np.sin(t * 4.7)
            )
            x = (
                np.sin(p)
                + 0.29 * np.sin(2 * p)
                + 0.124 * np.sin(3 * p)
                + 0.079 * smooth(rng.normal(size=len(t)), 7)
            ) * (1 - np.exp(-18 * t))
        elif typ == 2:
            x = sum(
                v * np.sin(p * k) * np.exp(-t * d)
                for k, v, d in [
                    (1, 0.81, 0.62),
                    (1.004, 0.27, 0.57),
                    (2.71, 0.32, 0.98),
                    (4.18, 0.19, 1.3),
                    (5.52, 0.14, 2.3),
                ]
            )
            x *= 1 - np.exp(-240 * t)
        elif typ in (3, 4):
            x = np.zeros(len(t))
            for k in range(1, 10):
                w = (
                    1 / k**1.43
                    if typ == 3
                    else (0.9 if k == 1 else 0.14) + 0.54 * np.exp(-(((k * f - 780) / 170) ** 2))
                )
                x += w * np.sin(k * (p + 0.151 * np.sin(t * 32) + rng.uniform(0, 6)))
            x *= np.minimum(1, t / 0.38)
        else:
            x = (
                np.sin(p - 7 * np.exp(-26 * t)) * np.exp(-5 * t)
                + 0.4 * np.sin(1.47 * p) * np.exp(-7 * t)
                + 0.51 * smooth(rng.normal(size=len(t)), 4) * np.exp(-44 * t)
            )
            x *= 1 - np.exp(-420 * t)
        add(M, start, x * gain * end, pan)

    def tanggu(sec, base, loud, pan=0.5, tail=2.1):
        u = np.arange(int(R * tail)) / R
        v = np.exp(-u * (3.38 + base / 46))
        membrane = 2 * np.pi * base * u - 10.2 * np.exp(-34 * u) - 1.26 * np.exp(-6 * u)
        stick = rng.normal(size=len(u))
        hit = 0.25 * (smooth(stick, 3) - smooth(stick, 29)) * np.exp(-115 * u)
        x = sum(
            a * np.cos(k * membrane) * v**d
            for k, a, d in [
                (1, 0.83, 0.94),
                (1.588, 0.451, 1.43),
                (2.12, 0.22, 1.6),
                (2.68, 0.183, 2.4),
                (3.55, 0.151, 2.23),
                (6.49, 0.074, 3.26),
                (8.77, 0.04, 3.23),
            ]
        )
        add(M, sec, (x + hit) * (1 - np.exp(-u * 2800)) * loud, pan)

    def gong(sec, key, vol):
        u = np.arange(R * 7) / R
        phase = 2 * np.pi * key * u + 6.4 * np.exp(-3.31 * u)
        v = sum(
            np.sin(phase * k + 0.13 * np.sin(u * 16 * k)) * np.exp(-(1 + 0.23 * k) * u) / (k**0.69)
            for k in [1, 1.019, 1.512, 2.21, 2.83, 3.297, 4.483, 5.042, 7.24, 8.78, 12.98, 18.9]
        )
        add(M, sec, v * (1 - np.exp(-u * 44)) * vol, 0.5)

    t = np.arange(N) / R

    def phrase(a, beat, melody, gain, mode=0):
        for offset, key, duration in melody:
            sec = a + beat * offset
            note(
                sec,
                key,
                gain * (0.92 + 0.14 * rng.random()),
                mode,
                beat * duration + 0.33,
                0.31 if mode == 0 else 0.65,
            )
            if mode == 1:
                note(sec + 0.037, key - 12, gain * 0.39, 3, beat * duration + 0.19, 0.32)
            if mode == 3:
                note(sec + 0.012, key + 12, gain * 0.48, 1, beat * duration + 0.31, 0.63)

    motif = [
        (0, 62, 2),
        (1.5, 64, 1),
        (2, 69, 1.5),
        (3.5, 71, 1),
        (4, 74, 2.6),
        (6.5, 71, 1),
        (7, 69, 2),
    ]
    echo = [(0, 76, 1.5), (1.5, 74, 1), (2, 71, 1), (3, 69, 1), (4, 66, 1.5), (5.5, 64, 1), (6, 62, 3)]
    note(0.09, 38, 0.17, 2, 7)
    phrase(0.92, 1, motif, 0.149)
    phrase(5.13, 0.53, motif, 0.051, 1)
    phrase(10, 0.82, echo, 0.135, 1)
    phrase(10, 0.82, [(a, k - 12, d) for a, k, d in echo], 0.127)
    phrase(17, 0.5, motif, 0.101)
    phrase(21.15, 0.72, echo, 0.092, 1)
    phrase(27, 0.716, [(a, k + 7, d) for a, k, d in motif], 0.139)
    phrase(33, 0.66, echo, 0.085, 1)
    phrase(
        39,
        0.75,
        [(0, 62, 2), (1.5, 64, 1), (2, 69, 2), (4, 71, 1.5), (5.5, 74, 2), (7, 76, 1)],
        0.188,
        3,
    )
    phrase(45, 0.77, echo, 0.121, 1)
    phrase(45, 0.77, [(a, k - 12, d) for a, k, d in echo], 0.13)
    for a, k in [(52, 69), (53.5, 66), (54, 64), (55, 62), (57, 50)]:
        note(a, k, 0.124, 0, 4.8, 0.49)
    for a, key in [
        (0, 38),
        (5, 45),
        (10, 38),
        (14, 43),
        (17, 45),
        (21, 38),
        (24, 33),
        (27, 43),
        (30, 47),
        (33, 45),
        (36, 43),
        (39, 38),
        (42, 43),
        (45, 47),
        (48, 45),
        (52, 38),
    ]:
        for delta in [0, 7, 12]:
            note(
                a,
                key + delta,
                0.069 if a < 39 else 0.092 if a < 52 else 0.05,
                3,
                4.36,
                0.44 + delta * 0.016,
            )
        note(a, key, 0.118, 0, 4.15, 0.36)
        if a in (10, 17, 39, 45, 52):
            gong(a, 146.83, 0.083 if a == 39 else 0.024)
    for a in np.arange(34, 45, 0.75):
        tanggu(a, 67, 0.036 + (a - 34) * 0.012, pan=0.45)
    for a in (10, 17, 39, 42, 45):
        tanggu(a, 56, 0.31 if a == 39 else 0.156)
    for j in range(10):
        tanggu(38.17 + 0.081 * j, 106 - 0.5 * j, 0.044 + 0.01 * j, 0.35 + 0.03 * j)
    for sec, num, g in [
        (4.61, 7, 0.045),
        (9.42, 11, 0.065),
        (20.55, 8, 0.046),
        (26.37, 8, 0.055),
        (38.37, 13, 0.097),
        (44.41, 12, 0.083),
        (51.55, 7, 0.036),
    ]:
        for j, k in enumerate([50, 52, 54, 57, 59, 62, 64, 66, 69, 71, 74, 76, 78][:num]):
            note(sec + 0.046 * j, k, g, 0, 2, 0.22 + 0.041 * j)
    for sec in (5.08, 10, 21, 27, 39, 45, 52, 57):
        note(sec, 74 if sec < 39 else 62, 0.083, 2, 4.8, 0.54)
    for j in range(34):
        lag = int(R * rng.uniform(0.032, 1.35))
        M[lag:] += M[:-lag, ::-1] * rng.uniform(-0.128, 0.128) * np.exp(-1.16 * lag / R)
    # Moving water, individual drops, sparrows, instrument room and hull wake.
    for ch in range(2):
        w = rng.normal(size=N)
        bed = 0.014 * (smooth(w, 6) - smooth(w, 139)) + 0.045 * smooth(w, 352)
        A[:, ch] += bed * np.interp(
            t,
            [0, 4, 5, 10, 16, 17, 20, 21, 38, 39, 44, 45, 49, 52, 59, 60],
            [
                0.32,
                0.39,
                1.16,
                1.29,
                0.91,
                0.42,
                0.27,
                0.094,
                0.08,
                0.29,
                0.39,
                0.52,
                0.88,
                0.57,
                0.26,
                0.015,
            ],
        )
        for sec in np.arange(45.3, 59, 0.82):
            ix = int((sec + rng.uniform(-0.08, 0.08)) * R)
            u = np.arange(int(0.59 * R)) / R
            A[ix : ix + len(u), ch] += (
                0.045 * smooth(w[ix : ix + len(u)], 41) * np.sin(u * np.pi / 0.59) ** 2
            )
    for j in range(740):
        sec = rng.uniform(4.81, 16.92) if j < 520 else rng.uniform(45, 56)
        u = np.arange(R // 9) / R
        add(
            A,
            sec,
            0.0057
            * np.sin(6.283 * rng.uniform(460, 2500) * u * (1 + 0.83 * u))
            * np.exp(-u * 63)
            * np.minimum(1, 1200 * u),
            rng.uniform(0.11, 0.89),
        )
    for sec in (1, 61 / 24, 93 / 24):
        u = np.arange(R // 3) / R
        add(
            A,
            sec,
            (
                0.065 * np.sin(6.283 * (824 * u + 840 * u * u))
                + 0.045 * smooth(rng.normal(size=len(u)), 5)
            )
            * np.exp(-36 * u)
            * np.minimum(1, 976 * u),
            0.42,
        )
    for sec in (2.41, 3.27, 19.43, 40.9):
        for i in range(3):
            u = np.arange(R // 7) / R
            add(
                A,
                sec + i * 0.18,
                0.011
                * np.sin(6.283 * ((2233 + 154 * i) * u + 400 * u * np.sin(18 * u)))
                * np.sin(7 * np.pi * u) ** 2,
                0.74 if sec < 18 else 0.26,
            )
    for sec in (27.31, 29.92, 31.06):
        u = np.arange(R) / R
        add(
            A,
            sec,
            0.029
            * (np.sin(6.283 * 2141 * u) + 0.53 * np.sin(6.283 * 3517 * u))
            * np.exp(-u * 13)
            * np.minimum(1, 1400 * u),
            0.33,
        )
    for sec in np.arange(33.42, 38.9, 0.61):
        u = np.arange(R // 3) / R
        add(
            A,
            sec,
            (0.036 * np.sin(6.283 * 87 * u) + 0.13 * smooth(rng.normal(size=len(u)), 26))
            * np.exp(-u * 22)
            * np.minimum(1, 390 * u),
            0.17 + 0.11 * (sec - 33),
        )
    for j in range(7):
        lag = round(R * 0.017 * (j + 1))
        A[lag:] += A[:-lag, ::-1] * (0.142 / (j + 1))

    def write(name, x):
        x *= np.minimum(1, np.minimum(t * 5, (60 - t) * 1.4))[:, None]
        with wave.open(str(folder / (name + ".wav")), "wb") as f:
            f.setparams((2, 2, R, 0, "NONE", "NONE"))
            f.writeframes((np.clip(x, -0.999, 0.999) * 32767).astype("<i2").tobytes())

    write("风物", A * 2.09)
