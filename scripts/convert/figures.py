"""Convert the PDF figures of a thesis chapter to SVG for the book (PNG files are copied). Usage: figures.py N"""
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path("~/Documents/projects/PhD_anthony_thesis_final/Images").expanduser()
n = sys.argv[1]
src, dst = SOURCE / f"chapter-{n}", Path(f"figures/chapter-{n}")
dst.mkdir(parents=True, exist_ok=True)
for f in sorted(src.iterdir()):
    if f.suffix.lower() == ".pdf":
        subprocess.run(["pdftocairo", "-svg", str(f), str(dst / f"{f.stem}.svg")], check=True)
    elif f.suffix.lower() in {".png", ".jpg", ".jpeg"}:
        shutil.copy(f, dst / f.name)
print(f"{len(list(dst.iterdir()))} figures in {dst}")
