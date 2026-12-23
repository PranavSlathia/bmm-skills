#!/usr/bin/env python3
"""Install the pinned Glint in an isolated cache or invoke it in a private shot."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

REV = "5f23d1f1f4d407e7799ff4bed2a3337496298704"
DIGEST = "d90dbf8ec5cf6138dd6da899d0d579b8a7cc15ff45c1fbb4e52ca92ae0683960"
ROOT = Path(os.environ.get("BMM_GLINT_CACHE", "~/Library/Caches/bmm/glint")).expanduser().resolve() / REV
PYTHON = ROOT / ".venv/bin/python"
SKILL = ROOT / "skills/glint"
CLI = SKILL / "scripts/glint.py"
DEPS = ["numpy==2.2.6", "scipy==1.15.3", "pillow==11.3.0", "playwright==1.55.0", "imageio-ffmpeg==0.6.0"]


def setup():
    ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        archive = ROOT / "glint.tgz"
        if not archive.exists():
            archive = Path(tmp) / "glint.tgz"
            subprocess.run(["curl", "-fsSL", "--max-time", "120",
                            f"https://codeload.github.com/flxrnc/glint/tar.gz/{REV}", "-o", archive], check=True)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
            raise SystemExit("Unexpected Glint archive. Stopping before extraction.")
        with tarfile.open(archive, "r:gz") as tf:
            for member in tf:
                rel = Path(member.name).relative_to("glint-" + REV)
                if ".." in rel.parts or not member.isfile():
                    continue
                if rel != Path("LICENSE") and rel.parts[:2] != ("skills", "glint"):
                    continue
                target = ROOT / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(member) as data, target.open("wb") as output:
                    shutil.copyfileobj(data, output)
    if not PYTHON.exists():
        subprocess.run([sys.executable, "-m", "venv", ROOT / ".venv"], check=True)
    install = ["uv", "pip", "install", "--python", PYTHON] if shutil.which("uv") else [PYTHON, "-m", "pip", "install"]
    subprocess.run([*install, *DEPS], check=True)
    subprocess.run([PYTHON, "-m", "playwright", "install", "chromium", "--only-shell"], check=True)
    subprocess.run([PYTHON, CLI, "doctor"], check=True)


def main(args):
    if args == ["setup"]:
        setup()
        return
    if args == ["path"]:
        print(SKILL)
        return
    if not PYTHON.exists() or not CLI.is_file():
        raise SystemExit(f"Glint unavailable. Run python3 {Path(__file__)} setup first.")
    if args[:1] == ["shot"]:
        if len(args) != 3 or not args[2].isdigit() or int(args[2]) < 1:
            raise SystemExit("Use shot NEW_DIRECTORY FRAME_COUNT")
        d, frames = Path(args[1]).resolve(), int(args[2])
        d.mkdir(parents=True, exist_ok=False)
        subprocess.run([PYTHON, CLI, "new", d, "--kind", "launch", "--format", "9:16",
                        "--seconds", str(frames / 30)], check=True)
        cfg = d / "film.json"
        settings = json.loads(cfg.read_text())
        settings.update(fps=30, frames=frames)
        cfg.write_text(json.dumps(settings, indent=2) + "\n")
        shutil.copyfile(ROOT / "LICENSE", d / "GLINT-LICENSE")
        print(f"BMM shot prepared at 1080×1920, {frames} frames at 30 fps. See film.json for timing.")
        return
    raise SystemExit(subprocess.call([PYTHON, CLI, *args]))


if __name__ == "__main__":
    main(sys.argv[1:])
