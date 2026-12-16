"""Convert the figures that a thesis chapter includes: PDF to SVG, PNG and JPEG copied. Usage: figures.py CHAPTER.tex"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

SOURCE = Path("~/Documents/projects/PhD_anthony_thesis_final").expanduser()
text = re.sub(r"(?<!\\)%.*", "", Path(sys.argv[1]).read_text())
text = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", text, flags=re.S)
count = 0
for raw in dict.fromkeys(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}", text)):
    src = SOURCE / raw
    if not src.suffix:
        src = src.with_suffix(".pdf")
    dst_dir = Path("figures") / src.parent.name.lower()
    dst_dir.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"-+", "-", re.sub(r"[^A-Za-z0-9_.]", "-", src.stem)).strip("-")  # no spaces or brackets in file names
    if src.suffix.lower() == ".pdf":
        subprocess.run(["pdftocairo", "-svg", str(src), str(dst_dir / f"{stem}.svg")], check=True, stderr=subprocess.DEVNULL)
    else:
        shutil.copy(src, dst_dir / f"{stem}{src.suffix}")
    count += 1
print(count, "figures converted")
