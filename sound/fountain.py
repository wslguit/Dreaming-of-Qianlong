"""Score the approach to Haiyantang and the zodiac cuts."""

import wave, json
import numpy as np


def cue(src, root):
    R = 48000
    N = R * 20
    t = np.arange(N) / R
    rng = np.random.default_rng(1759)
    pi = np.pi

    def source(name):
        with wave.open(str(src / (name + ".wav")), "rb") as r:
            assert (r.getframerate(), r.getnchannels(), r.getsampwidth()) == (R, 2, 2)
            return np.frombuffer(r.readframes(N), "<i2").reshape(-1, 2).astype("f") / 32768

    def window(n):
        return np.arange(int(n * R)) / R

    def smooth(x, n):
        y = np.cumsum(np.r_[0.0, np.pad(x, ((n - 1) // 2, n // 2), mode="reflect")])
        return (y[n:] - y[:-n]) / n

    def strike(s, when, sound, pan=0.5):
        for i in range(2):
            g = np.sin(pi * 0.5 * (pan if i else 1 - pan))
            j = round(when * R) + round(abs(pan - 0.5) * 47) * (int(pan > 0.5) != i)
            n = min(len(sound), N - j)
            if n > 0:
                s[j : j + n, i] += g * sound[:n]

    def glide(keys):
        return np.interp(t, *zip(*keys))[:, None]

    silk = source("丝弦") * 0.85 + source("箫声") * 1.04 + source("弦乐") * 0.91
    perc = source("钟鼓") * 0.67
    air = source("风物") * glide([(0, 1), (4, 1.05), (5, 0.78), (10, 0.58), (17, 0.85), (19, 1.06)])
    spring = np.zeros((N, 2), "f")
    extra = np.zeros_like(spring)
    bells = np.zeros_like(spring)

    def drum(beat, note, gain):
        u = window(1.83)
        ph = 2 * pi * note * u + 9.3 * (1 - np.exp(-31 * u))
        body = (
            0.84 * np.sin(ph) * np.exp(-3.42 * u)
            + 0.38 * np.sin(1.49 * ph) * np.exp(-5.79 * u)
            + 0.19 * np.sin(2.042 * ph) * np.exp(-8.9 * u)
        )
        tap = smooth(rng.normal(size=len(u)), 17) * np.exp(-u * 56)
        strike(extra, beat, (body + 0.63 * tap) * np.minimum(1, u * 440) * gain, 0.478)

    def ring(beat, midi, gain, pan):
        u = window(3.7)
        ph = 2 * pi * 440 * 2 ** ((midi - 69) / 12) * u
        wavelet = sum(
            v * np.sin(f * ph + 0.072 * np.sin(u * 4)) * np.exp(-c * u)
            for f, v, c in [
                (1, 0.79, 1.68),
                (1.004, 0.235, 1.79),
                (2.009, 0.19, 2.97),
                (2.615, 0.156, 3.2),
                (3.031, 0.074, 4.96),
                (4.313, 0.059, 8.54),
            ]
        )
        strike(bells, beat, gain * wavelet * np.minimum(1, u * 227), pan)

    shots = json.loads((root / "manifests/shots.json").read_text("utf8"))[1:11]
    beat = [(s["first"] - 1) / 24 for s in shots]
    # The original low D sustains under the dragon. The bright D returns as the rooster appears.
    for i, (sec, note, rank) in enumerate(
        zip(
            beat,
            [74, 62, 57, 71, 50, 66, 57, 62, 69, 62],
            [0.52, 0.65, 0.79, 0.28, 1, 0.31, 0.8, 0.55, 0.42, 0.91],
        )
    ):
        pan = 0.5 + (-0.145 if i % 2 == 0 else 0.145)
        if i != 0:
            drum(sec - 0.009, [55, 73.42, 55, 110, 55, 110, 73.42, 73.42, 110, 55][i], 0.124 * rank)
        ring(sec + 0.015, note, 0.056 * rank, pan)
        if i in (4, 6, 9):
            ring(sec + 0.054, note + 12, 0.035, 1.0 - pan)
        if i == 4:
            for j in range(4):
                drum(sec - 0.41 + 0.099 * j, 86.5 - 3 * j, 0.016 + j * 0.011)
        # Spray accents start a little before the picture and decay under the sustained sound.
        u = window(0.86)
        z = rng.normal(size=len(u))
        splash = (smooth(z, 4) - smooth(z, 47)) * (
            np.exp(-(((u - 0.15) / 0.185) ** 2)) * 0.7 + 0.3 * np.exp(-u * 2)
        )
        strike(spring, sec - 0.12, 0.020 * rank * splash * np.minimum(1, 28 * u), pan)

    def reflections(x):
        y = x.copy()
        for ch in range(2):
            u = window(1.85)
            z = rng.normal(size=len(u))
            ir = (
                (smooth(z, 6) + 1.3 * smooth(z, 25))
                * np.exp(-u * 3.8)
                * np.clip((u - 0.034) * 45, 0, 1)
            )
            ir = ir * (0.269 / np.linalg.norm(ir))
            for delay, g in [(0.021 + 0.003 * ch, 0.147), (0.059 - 0.005 * ch, 0.081), (0.124, 0.06)]:
                ir[int(delay * R)] += g
            n = 1 << (len(x) + len(ir) - 1).bit_length()
            y[:, ch] += np.fft.irfft(
                np.fft.rfft(ir, n) * np.fft.rfft(0.65 * x[:, ch] + 0.35 * x[:, 1 - ch], n), n
            )[: len(x)]
        return y

    perc += reflections(extra + bells)
    # Soft continuous water, independent ripples and intermittent droplets in perspective.
    for ch in range(2):
        z = rng.normal(size=N)
        y = (
            0.29 * (smooth(z, 3) - smooth(z, 26))
            + 0.54 * (smooth(z, 16) - smooth(z, 135))
            + 0.36 * smooth(z, 95)
        )
        z2 = np.interp(t, np.linspace(0, 20, 76), rng.uniform(0.82, 1.17, 76))
        spring[:, ch] += (
            y
            * z2
            * glide(
                [
                    (0, 0.009),
                    (2, 0.012),
                    (4.83, 0.022),
                    (5, 0.057),
                    (10.75, 0.061),
                    (11.5, 0.079),
                    (14, 0.06),
                    (18.5, 0.062),
                    (20, 0.047),
                ]
            )[:, 0]
        )
    for i in range(205):
        sec = rng.uniform(0.08, 19.95)
        u = window(0.115)
        f = rng.uniform(660, 2710)
        g = rng.uniform(0.0018, 0.0082) * (1 if sec > 4.83 else 0.48)
        strike(
            spring,
            sec,
            np.sin(2 * pi * f * (u + 0.0037 * (np.exp(-49 * u) - 1)))
            * np.exp(-u * 57)
            * np.minimum(u * 520, 1)
            * g,
            rng.uniform(0.09, 0.91),
        )
    for sec, f, g, pan in [
        (0.26, 856, 0.044, 0.29),
        (1.82, 1343, 0.024, 0.61),
        (4.79, 713, 0.034, 0.73),
        (10.83, 1176, 0.042, 0.33),
        (19.35, 847, 0.025, 0.61),
    ]:
        u = window(0.37)
        strike(
            spring,
            sec,
            g
            * np.sin(2 * pi * f * (u + 0.0062 * np.exp(-u * 43)))
            * np.exp(-u * 29)
            * np.minimum(u * 509, 1),
            pan,
        )

    return dict(silk=silk, perc=perc, spring=spring, air=air)
