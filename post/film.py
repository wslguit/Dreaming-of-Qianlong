"""Print the 1,440 numbered RGB16 film frames to a 24 fps clean copy and optional inscription cut."""

import argparse
from pathlib import Path
import os
import shutil
import subprocess
import time
import wave
import numpy as np
from grade import W, H, develop
from titles import title, check_fonts, shots

ROOT = Path(__file__).resolve().parents[1]


def sources(folders):
    if len(folders) == 1:
        return [(folders[0], 1, 1440)]
    if len(folders) == 3:
        return list(zip(folders, (1, 481, 961), (480, 960, 1440)))
    raise SystemExit("Use one directory or three consecutive reels. Keep the original frame numbers.")


def validate(blocks, audio):
    for folder, start, end in blocks:
        for f in range(start, end + 1):
            path = folder / f"{f:04d}.png"
            with path.open("rb") as fp:
                raw = fp.read(26)
            if raw[:8] != b"\x89PNG\r\n\x1a\n" or raw[16:26] != W.to_bytes(4, "big") + H.to_bytes(
                4, "big"
            ) + bytes((16, 2)):
                raise ValueError(f"{path} must be a {W} x {H} RGB16 PNG")
    with wave.open(str(audio), "rb") as a:
        if (a.getnchannels(), a.getframerate(), a.getnframes()) != (2, 48000, 60 * 48000):
            raise ValueError("Use a 60 s, 48 kHz stereo PCM WAV.")


def decode(ff, blocks):
    for folder, start, end in blocks:
        cmd = [
            ff,
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-f",
            "image2",
            "-start_number",
            str(start),
            "-framerate",
            "24",
            "-threads",
            "2",
            "-i",
            str(folder / "%04d.png"),
            "-frames:v",
            str(end - start + 1),
            "-pix_fmt",
            "rgb48le",
            "-f",
            "rawvideo",
            "pipe:1",
        ]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as p:
            for frame in range(start, end + 1):
                buf = p.stdout.read(W * H * 6)
                if len(buf) != W * H * 6:
                    raise RuntimeError(f"Incomplete image {frame}")
                yield frame, np.frombuffer(buf, dtype="<u2").reshape(H, W, 3)
            if p.wait():
                raise RuntimeError("FFmpeg could not decode the sequence")


def encode(ff, blocks, audio, output, titles):
    """Write the clean RGB frame first. Only the second image receives titles."""
    vf = "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,hqdn3d=0.92:0.88:1.68:1.33,unsharp=5:5:0.19,pad=1920:1080:0:132:black,setsar=1"
    graph = (
        f"[0:v]split=2[cl][tt];[cl]crop=1920:816:0:0,{vf}[clean];[tt]crop=1920:816:0:816,{vf},fade=t=in:s=0:n=7,fade=t=out:s=1423:n=16[ink]"
        if titles
        else f"[0:v]{vf}[clean]"
    )
    cmd = [
        ff,
        "-nostdin",
        "-hide_banner",
        "-v",
        "warning",
        "-n",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{W}x{H * (2 if titles else 1)}",
        "-framerate",
        "24",
        "-i",
        "pipe:0",
        "-i",
        str(audio),
        "-filter_complex_threads",
        "3",
        "-filter_complex",
        graph,
    ]
    cut = ",".join(f"{(s['first'] - 1) / 24:.6f}" for s in shots[1:])
    targets = [("clean", "纯净", "Dreaming.of.Qianlong.Clean.mp4")]
    if titles:
        targets.insert(0, ("ink", "题字", "Dreaming.of.Qianlong.mp4"))
    for stream, label, name in targets:
        if (output / name).exists() or (output / (name + ".partial.mp4")).exists():
            raise FileExistsError(f"Please choose another --output folder for {name}")
        cmd += [
            "-map",
            "[" + stream + "]",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-preset",
            "slow",
            "-crf",
            "14",
            "-threads",
            "5",
            "-g",
            "48",
            "-force_key_frames",
            cut,
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            "48000",
            "-t",
            "60",
            "-metadata",
            "title=梦回乾隆·金晖·60秒·" + label,
            "-movflags",
            "+faststart",
            str(output / (name + ".partial.mp4")),
        ]
    output.mkdir(parents=True, exist_ok=True)
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        start = time.monotonic()
        count = 0
        for f, raw in decode(ff, blocks):
            if f != count + 1:
                raise ValueError("Non-contiguous frames")
            picture = develop(raw, f)
            proc.stdin.write(picture.tobytes())
            if titles:
                proc.stdin.write(title(f, picture).tobytes())
            count += 1
            if count % 48 == 0:
                print(f"{count}/1440 in {time.monotonic() - start:.1f} s", flush=True)
        proc.stdin.close()
        if proc.wait() or count != 1440:
            raise RuntimeError("Incomplete encode")
    for _, _, name in targets:
        (output / (name + ".partial.mp4")).rename(output / name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--frames", nargs="+", type=Path, required=True)
    p.add_argument("--audio", type=Path, default=ROOT / "build/sound/混音.wav")
    p.add_argument("--output", type=Path, default=ROOT / "build/movies")
    p.add_argument("--titles", action="store_true", help="Add a second version with CJK captions")
    args = p.parse_args()
    ff = os.getenv("FFMPEG") or shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("Use FFmpeg with libx264 and AAC support.")
    if args.titles:
        check_fonts()
    blocks = sources(args.frames)
    validate(blocks, args.audio)
    encode(ff, blocks, args.audio, args.output, args.titles)


if __name__ == "__main__":
    main()
