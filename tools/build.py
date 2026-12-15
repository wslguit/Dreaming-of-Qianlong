"""Rebuild the 20-shot Yuanmingyuan scene using stock Blender and Python."""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
TEX = BUILD / "textures"
MANIFEST = ROOT / "manifests" / "textures.json"
TOOLBOX = ROOT / "tools"


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def valid(path, spec):
    return path.is_file() and path.stat().st_size == spec["bytes"] and sha256(path) == spec["sha256"]


def assets(source=None, fetch=False):
    """Explicit network opt-in via the assets command. The build itself stays offline."""
    specs = json.loads(MANIFEST.read_text("utf8"))
    if fetch:
        TEX.mkdir(parents=True, exist_ok=True)
    for name, spec in specs.items():
        parsed = urlsplit(spec["url"])
        if (
            Path(name).name != name
            or parsed.scheme != "https"
            or parsed.netloc != "dl.polyhaven.org"
            or not parsed.path.startswith("/file/ph-assets/")
            or Path(parsed.path).name != name
        ):
            raise ValueError(f"Unexpected texture source for {name}")
        target = TEX / name
        if valid(target, spec):
            print("Verified", name)
            continue
        if not fetch:
            raise SystemExit(f"Missing or invalid {name}. Run python tools/build.py assets first.")
        print("Importing" if source else "Fetching", name, flush=True)
        with tempfile.TemporaryDirectory(dir=TEX) as tmp:
            part = Path(tmp) / name
            if source:
                shutil.copyfile(source / name, part)
            else:
                with urlopen(spec["url"], timeout=90) as stream, part.open("wb") as fp:
                    if urlsplit(stream.geturl()).scheme != "https":
                        raise ValueError("Insecure redirect")
                    fp.write(stream.read(spec["bytes"] + 1))
            if not valid(part, spec):
                raise ValueError(f"Size or SHA-256 mismatch for {name}")
            os.replace(part, target)
    print(f"{len(specs)} textures, {sum(v['bytes'] for v in specs.values()):,} bytes")
    return specs


def blender():
    path = os.getenv("BLENDER") or shutil.which("blender")
    if not path and os.name == "nt":
        path = str(
            Path(os.getenv("ProgramFiles", "C:/Program Files"))
            / "Blender Foundation"
            / "Blender 5.2"
            / "blender.exe"
        )
    if not path or not Path(path).is_file():
        raise SystemExit("Set BLENDER to the Blender 5.2 executable.")
    return str(Path(path).resolve())


def run(script, scene=None, *options):
    exe = blender()
    cmd = [exe, "-b", "--factory-startup", "--disable-autoexec"]
    if scene is not None:
        if not scene.is_file():
            raise FileNotFoundError(scene)
        cmd.append(str(scene.resolve()))
    cmd.extend(["--python-exit-code", "1", "-P", str(script.resolve()), "--", *map(str, options)])
    subprocess.run(cmd, cwd=ROOT, check=True)


def steps(work):
    """Order matters. Each stage starts in a fresh Blender process."""
    f = work / "fuhai"
    g = work / "garden"
    d = g / "dream"
    r = d / "rain"
    light = r / "light"
    a = r / "gold"
    desk = a / "desk"
    lake = a / "lake"
    return [
        (f / "pavilion.py", None, f / "Pavilion.blend"),
        (f / "fuhai.py", None, f / "Fuhai.blend"),
        (f / "integrate.py", f / "Fuhai.blend", f / "Island.blend"),
        (f / "cinema.py", f / "Island.blend", f / "Sky.blend"),
        (g / "main.py", None, g / "Garden.blend"),
        (g / "polish.py", g / "Garden.blend", g / "Garden.blend"),
        (g / "groves.py", g / "Garden.blend", g / "groves" / "Groves.blend"),
        (g / "visitors.py", g / "groves" / "Groves.blend", g / "people" / "Visitors.blend"),
        (d / "build.py", g / "people" / "Visitors.blend", d / "Rooms.blend"),
        (d / "refine.py", d / "Rooms.blend", d / "Finery.blend"),
        (r / "direct.py", d / "Finery.blend", r / "Rain.blend"),
        (r / "finalize.py", r / "Rain.blend", r / "Rain.blend"),
        (r / "rework.py", r / "Rain.blend", light / "Details.blend"),
        (r / "polish_stage.py", light / "Details.blend", light / "Details.blend"),
        (light / "studio.py", light / "Details.blend", light / "Light.blend"),
        (light / "move_director.py", light / "Light.blend", light / "Lenses.blend"),
        (a / "gold.py", light / "Lenses.blend", a / "Fountains.blend"),
        (desk / "build2.py", a / "Fountains.blend", desk / "Desk.blend"),
        (lake / "night.py", desk / "Desk.blend", lake / "Reel.blend"),
    ]


def configure_type():
    # Use installed fonts in the scratch project only. The final scene contains just relief geometry.
    for key, fallback in [("QIANLONG_FONT", "simkai.ttf"), ("QIANLONG_BRUSH", "STXINGKA.TTF")]:
        if os.getenv(key):
            p = Path(os.environ[key]).expanduser().resolve()
            if not p.is_file():
                raise SystemExit(f"Missing font at {p}")
            os.environ[key] = str(p)
        elif os.name == "nt":
            p = Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts" / fallback
            if p.is_file():
                os.environ[key] = str(p)
    if not os.getenv("QIANLONG_FONT"):
        print("No QIANLONG_FONT supplied. Omit the book label and study lettering.", flush=True)


def build(destination, keep):
    blender()
    specs = assets()
    configure_type()
    if destination.exists():
        raise FileExistsError(f"{destination} exists. Choose a new --output directory.")
    BUILD.mkdir(exist_ok=True, parents=True)
    if shutil.disk_usage(BUILD).free < 7 * 1024**3:
        raise SystemExit("Allow at least 7 GiB of free disk space for the build.")
    ctx = (
        nullcontext(tempfile.mkdtemp(prefix="work-", dir=BUILD))
        if keep
        else tempfile.TemporaryDirectory(prefix="work-", dir=BUILD)
    )
    with ctx as tmp:
        work = Path(tmp)
        print("Scratch directory", work, flush=True)
        shutil.copytree(
            ROOT / "src",
            work,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.blend*", "*.npz"),
        )
        stage = work / "garden" / "dream" / "rain"
        shutil.copyfile(MANIFEST, stage / "textures.json")
        (stage / "PBR").mkdir()
        for tx in specs:
            shutil.copyfile(TEX / tx, stage / "PBR" / tx)
        jobs = steps(work)
        for i, (script, scene, product) in enumerate(jobs, 1):
            print(f"[{i:02}/{len(jobs)}] {script.relative_to(work)}", flush=True)
            start = time.monotonic()
            before = product.stat().st_mtime_ns if product.exists() else None
            run(script, scene, "save", "go", "all")
            if not product.is_file() or product.stat().st_mtime_ns == before:
                raise RuntimeError(f"Missing new output {product}")
            print(f"Stage completed in {time.monotonic() - start:.1f} s", flush=True)
        master = work / "Yuanmingyuan.blend"
        run(TOOLBOX / "finish.py", jobs[-1][2], work)
        run(TOOLBOX / "scene.py", master, "--check")
        destination.parent.mkdir(exist_ok=True, parents=True)
        with master.open("rb") as infile, destination.open("xb") as outfile:
            shutil.copyfileobj(infile, outfile, 4 * 1024 * 1024)
    print("Ready:", destination, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("assets", help="Fetch and verify the pinned CC0 images or import local files")
    a.add_argument("--from-dir", type=Path, help="Offline folder containing the original ten files")
    b = sub.add_parser("build", help="Create a self-contained Blender file")
    b.add_argument("--keep", action="store_true", help="Retain all intermediate scenes for editing")
    b.add_argument(
        "--output",
        type=Path,
        default=BUILD,
        help="Output folder, must not already contain Yuanmingyuan.blend",
    )
    for command in ("check", "preview"):
        stage = sub.add_parser(command)
        stage.add_argument("--scene", type=Path, default=BUILD / "Yuanmingyuan.blend")
        if command == "preview":
            stage.add_argument("--frame", type=int, nargs="+", default=[1174])
            stage.add_argument("--samples", type=int, default=4)
            stage.add_argument("--width", type=int, default=960)
            stage.add_argument(
                "--device", choices=["CPU", "OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"], default="CPU"
            )
            stage.add_argument(
                "--open-gate", action="store_true", help="Render 16:9 instead of the cinema crop"
            )
            stage.add_argument("--output", type=Path, default=BUILD / "preview")
    args = p.parse_args()
    if args.command == "assets":
        assets(args.from_dir, True)
    elif args.command == "build":
        build(args.output.resolve() / "Yuanmingyuan.blend", args.keep)
    elif args.command == "check":
        run(TOOLBOX / "scene.py", args.scene, "--check")
    else:
        opts = [
            "--frames",
            *args.frame,
            "--output",
            args.output.resolve(),
            "--device",
            args.device,
            "--samples",
            args.samples,
            "--width",
            args.width,
        ]
        if args.open_gate:
            opts.append("--open-gate")
        run(TOOLBOX / "scene.py", args.scene, *opts)


if __name__ == "__main__":
    main()
