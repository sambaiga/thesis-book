"""Convert every chapter that has been converted so far: figures and text. Usage: python scripts/convert/all.py"""
import subprocess
import sys
from pathlib import Path

CH = Path("~/Documents/projects/PhD_anthony_thesis_final/Chapters").expanduser()
DONE = {"Chapter-1": "01-introduction", "Chapter-2": "02-background", "Chapter-3": "03-methodology", "Chapter-4": "04-lightweight",
    "Chapter-5": "05-fpqr", "Chapter-7": "06-conformal", "Chapter-6": "07-multi-target", "Chapter-10": "08-conclusion"}
here = Path(__file__).parent
for src, out in DONE.items():
    subprocess.run([sys.executable, str(here / "figures.py"), str(CH / f"{src}.tex")], check=True)
    subprocess.run([sys.executable, str(here / "convert.py"), str(CH / f"{src}.tex"), f"chapters/{out}.qmd"], check=True)
subprocess.run([sys.executable, str(here / "frontmatter.py")], check=True)
subprocess.run([sys.executable, str(here / "appendix.py")], check=True)
