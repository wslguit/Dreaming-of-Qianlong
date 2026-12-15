"""长春引 · 雨霁 / The Garden After Rain. Produce five stems, their sum and a 24-bit master."""

from pathlib import Path
from tempfile import TemporaryDirectory
import os, wave, math, subprocess as sp, json, shutil, argparse
import numpy as np
import ambience, instruments, desk

root = Path(__file__).resolve().parents[1]


def mix(src, dest, ff):
    R = 48000
    pi = np.pi
    T = 60 * R
    M = 40 * R
    start = 39 * R
    N = T - start

    lead = desk.cue(src, root)

    def load_tail(name):
        with wave.open(str(src / (name + ".wav")), "rb") as w:
            assert w.getnframes() >= T and w.getnchannels() == 2 and w.getframerate() == R
            w.setpos(start)
            return np.frombuffer(w.readframes(N), "<i2").reshape(-1, 2).astype("f") / 32768

    t = 39.0 + np.arange(N) / R
    rng = np.random.default_rng(18047)

    def env(points):
        return np.interp(t, *zip(*points)).astype("f")[:, None]

    def timepoints(s):
        return np.arange(round(s * R)) / R

    def band(length, a, b):
        x = rng.standard_normal(length)

        def avg(w):
            v = np.cumsum(np.r_[0.0, np.pad(x, (w // 2, (w - 1) // 2), "reflect")])
            return (v[w:] - v[:-w]) / w

        return avg(a) - avg(b)

    def put(dst, sec, sig, pan):
        for j in range(2):
            lag = round(47 * abs(pan - 0.5)) * (int(pan > 0.5) != j)
            i = round((sec - 39) * R) + lag
            take = min(len(sig), len(dst) - i)
            p = math.sin(pi * 0.5 * (pan if j else 1 - pan))
            if take > max(0, -i):
                dst[max(0, i) : i + take, j] += p * sig[max(0, -i) : take]

    def release(u, period):
        return np.clip((u[-1] - u) / period, 0, 1) ** 2

    def swell(u, at, duration):
        x = np.maximum(0.0, u - at) / duration
        return (x * np.exp(1 - x)) ** 2

    def bridge(earlier, tail):
        out = np.empty((T, 2), "f")
        out[:start] = earlier[:start]
        out[start:] = tail
        f = np.sin(np.clip((t[:R] - 39.33) / 0.624, 0.0, 1.0) * pi * 0.5) ** 2
        out[start:M] = (1 - f[:, None]) * earlier[start:] + f[:, None] * tail[:R]
        return out

    silk = (load_tail("丝弦") * 0.85 + load_tail("弦乐") * 0.91 + load_tail("箫声") * 1.04) * env(
        [
            (39, 0.86),
            (40, 0.91),
            (42, 1.08),
            (44.88, 1.03),
            (45.92, 0.88),
            (48.2, 0.915),
            (50.04, 0.935),
            (51.91, 0.84),
            (52.48, 1),
            (55.7, 1.074),
            (59.81, 0.955),
        ]
    )
    pulses = (
        load_tail("钟鼓")
        * 0.67
        * env(
            [
                (39, 0.827),
                (40, 0.91),
                (43, 0.978),
                (45, 0.89),
                (47, 0.839),
                (51.9, 0.932),
                (52.21, 0.95),
                (55, 0.752),
                (59, 0.35),
            ]
        )
    )
    air = load_tail("风物") * env(
        [
            (39, 1.22),
            (40, 1.36),
            (41.1, 1.12),
            (44.11, 0.962),
            (45, 0.82),
            (48, 0.743),
            (52, 0.893),
            (55, 0.837),
            (59, 0.784),
        ]
    )
    lake = np.zeros((N, 2), "f")
    percussion = np.zeros_like(lake)

    def bronze(sec, hz, gain, pan=0.46, k=0.95):
        u = timepoints(4.9)
        dt = u * k
        phi = 2 * pi * hz * u
        w = sum(
            a * np.sin(m * phi) * np.exp(-r * dt)
            for a, m, r in [
                (0.87, 1, 1.41),
                (0.41, 1.004, 1.68),
                (0.17, 2.033, 2.36),
                (0.092, 2.648, 3.95),
                (0.086, 3.837, 4.24),
            ]
        )
        put(percussion, sec, w * gain * np.minimum(1, u * 170) * release(u, 0.66), pan)

    def low(sec, hz, gain, pan=0.5):
        u = timepoints(1.82)
        th = 2 * pi * hz * u - 8.3 * np.exp(-32 * u)
        w = (
            np.sin(th) * np.exp(-3.64 * u)
            + 0.36 * np.sin(1.485 * th) * np.exp(-6.18 * u)
            + 0.18 * np.sin(2.05 * th) * np.exp(-9.16 * u)
        )
        w += 0.52 * band(len(u), 7, 54) * np.exp(-32 * u)
        put(percussion, sec, w * gain * np.minimum(1, u * 414) * release(u, 0.33), pan)

    for when, hz, vol, pan in [
        (39.0, 36.708, 0.063, 0.5),
        (41.704, 48.999, 0.056, 0.48),
        (44.755, 61.735, 0.064, 0.45),
        (45.017, 73.416, 0.033, 0.34),
        (48.171, 55.0, 0.046, 0.63),
        (51.84, 73.416, 0.046, 0.41),
        (52.017, 36.708, 0.095, 0.47),
        (55.41, 73.416, 0.021, 0.514),
    ]:
        low(when, hz, vol, pan)
    for cue in [
        (38.968, 293.665, 0.033, 0.46, 1.0),
        (39.04, 440, 0.021, 0.61, 1.0),
        (41.77, 391.995, 0.023, 0.43, 0.821),
        (44.75, 493.88, 0.022, 0.61, 1),
        (45.01, 739.988, 0.015, 0.22, 0.93),
        (45.077, 987.77, 0.007, 0.284, 1.2),
        (47.925, 659.255, 0.009, 0.47, 1.05),
        (50.642, 880, 0.011, 0.747, 1.15),
        (52.011, 146.832, 0.042, 0.475, 0.635),
        (52.173, 440.0, 0.019, 0.641, 0.77),
        (55.257, 293.665, 0.024, 0.444, 0.552),
        (55.402, 739.988, 0.0085, 0.526, 0.65),
    ]:
        bronze(*cue)
    # Long, quiet reflections crossing the water. No artificial delay on the direct dialogue-free mix.
    for j in range(2):
        dry = percussion[:, j].copy()
        for delay, amount in [
            (0.097 + 0.015 * j, 0.129),
            (0.205 - 0.051 * j, 0.107),
            (0.358 + 0.067 * j, 0.083),
            (0.544 - 0.017 * j, 0.048),
            (0.79 + 0.02 * j, 0.049),
            (1.094 + 0.016 * j, 0.027),
        ]:
            n = round(delay * R)
            percussion[n:, j] += dry[:-n] * amount
    pulses += percussion
    for ch in range(2):
        haze = band(N, 37, 319) * 0.025 + band(N, 11, 146) * 0.004
        air[:, ch] += (
            haze
            * env(
                [
                    (39, 1.31),
                    (40, 1.61),
                    (44.63, 1.22),
                    (45, 0.861),
                    (46.5, 0.631),
                    (51.25, 0.69),
                    (52.66, 0.91),
                    (56.37, 0.59),
                    (60, 0.014),
                ]
            )[:, 0]
        )
        hum = band(N, 148, 711) * 0.071 + band(N, 32, 205) * 0.026 + band(N, 6, 38) * 0.004
        lake[:, ch] += (
            hum
            * env(
                [
                    (39, 0),
                    (42, 0.1),
                    (44.58, 0.142),
                    (45.46, 0.75),
                    (47, 0.91),
                    (49.801, 1.255),
                    (51.16, 1.04),
                    (52.1, 0.423),
                    (54.4, 0.182),
                    (56.28, 0.229),
                    (58.117, 0.124),
                    (60, 0),
                ]
            )[:, 0]
        )
    # A small crest and a shallower return; the near edge of the hull passes from left to right.
    for i in range(25):
        sec = 44.811 + 0.297 * i + rng.uniform(-0.051, 0.052)
        u = timepoints(rng.uniform(0.642, 1.287))
        pan = float(np.clip(0.113 + (sec - 45) * 0.109 + rng.uniform(-0.063, 0.063), 0.088, 0.91))
        amp = 0.012 + 0.039 * math.exp(-0.5 * ((sec - 49.412) / 1.548) ** 2)
        water = (0.59 * band(len(u), 9, 72) + 1.24 * band(len(u), 61, 491)) * swell(u, 0, 0.102)
        water += 0.47 * band(len(u), 4, 177) * swell(u, 0.108, 0.137)
        put(lake, sec, water * amp * release(u, 0.183), pan)
        for k in range(rng.integers(2, 7)):
            f0 = rng.uniform(445, 1241)
            v = timepoints(0.152)
            bubble = np.sin(2 * pi * f0 * (v + 0.0026 * (np.exp(-62 * v) - 1)))
            put(
                lake,
                sec + rng.uniform(0, 0.57),
                bubble * 0.073 * amp * np.minimum(1, v * 510) * np.exp(-68 * v) * release(v, 0.04),
                pan,
            )
    # Foot of the bamboo pole, then the short squeak of a frame taking the weight.
    for sec, pan in [(46.37, 0.19), (48.61, 0.361), (50.968, 0.703)]:
        u = timepoints(0.92)
        plunk = (
            (np.sin(2 * pi * 118 * u + 1.9 * np.exp(-48 * u)) * 0.396 + band(len(u), 15, 156) * 2.6)
            * np.exp(-13 * u)
            * np.minimum(1, u * 117)
        )
        put(lake, sec, plunk * 0.026, pan)
        creak = (
            (
                np.sin(2 * pi * (262 + 23 * u) * u + 1.47 * np.sin(19 * u))
                + 0.36 * np.sin(2 * pi * 511 * u)
            )
            * np.exp(-10 * u)
            * np.minimum(1.0, u * 23)
        )
        put(lake, sec + 0.23, creak * 0.0078, pan)

    def save(path, a):
        assert np.isfinite(a).all() and np.max(abs(a)) < 0.999, (path, np.max(abs(a)))
        with wave.open(str(path), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(R)
            w.writeframes(np.round(a * 32767).astype("<i2").tobytes())

    groups = [
        ("丝弦与箫", bridge(lead[0], silk)),
        ("钟鼓与磬", bridge(lead[1], pulses)),
        ("庭院与衣声", bridge(lead[2], air)),
        ("泉声", bridge(lead[3], np.zeros_like(lake))),
        ("舟楫与湖水", np.pad(lake, ((start, 0), (0, 0)))),
    ]

    def master(folder):
        start = 0
        path = Path("成片") / folder
        path.mkdir(parents=True, exist_ok=True)
        count = T - start
        u = np.arange(count, dtype="f") / R
        fade = (
            np.sin(np.clip(u / (0.224 if start else 0.232), 0, 1) * pi / 2) ** 2
            * np.sin(np.clip(((count - 1) / R - u) / 1.026, 0, 1) * pi / 2) ** 2
        )[:, None]
        total = np.zeros((count, 2), "f")
        for name, signal in groups:
            block = signal[start:] * fade
            total += block
            if start == 0 or abs(block).max() > 0:
                save(path / (name + ".wav"), block)
        save(path / "合奏.wav", total)

        def run(opts):
            a = sp.run(
                [ff, "-nostdin", "-hide_banner", "-y", "-i", str(path / "合奏.wav")] + opts,
                stderr=sp.PIPE,
                check=False,
            )
            log = a.stderr.decode("utf8", "replace")
            if a.returncode:
                raise RuntimeError(log[-1400:])
            return json.loads(log[log.rindex("{") : log.rindex("}") + 1])

        target = "loudnorm=I=-16:TP=-1.75:LRA=11"
        met = run(["-af", target + ":print_format=json", "-f", "null", "-"])
        values = ":".join(
            k + "=" + met[g]
            for k, g in [
                ("measured_I", "input_i"),
                ("measured_LRA", "input_lra"),
                ("measured_TP", "input_tp"),
                ("measured_thresh", "input_thresh"),
                ("offset", "target_offset"),
            ]
        )
        stats = run(
            [
                "-af",
                target
                + ":linear=true:"
                + values
                + f":print_format=json,aresample=48000,apad=whole_len={count},atrim=end_sample={count}",
                "-c:a",
                "pcm_s24le",
                str(path / "混音.wav"),
            ]
        )
        print(folder, count, stats, flush=True)
        (path / "响度.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), "utf8")

    master(dest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=root / "build/sound")
    args = p.parse_args()
    ff = os.getenv("FFMPEG") or shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("Install FFmpeg with loudnorm or set FFMPEG to the executable.")
    dest = args.output.resolve()
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit("Please choose an empty --output folder.")
    dest.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest) as work:
        tmp = Path(work)
        music = tmp / "music"
        music.mkdir()
        ambience.record(tmp)
        instruments.record(tmp, music)
        mix(music, dest, ff)
    print("Wrote 60 seconds of stereo audio to", dest)


if __name__ == "__main__":
    main()
