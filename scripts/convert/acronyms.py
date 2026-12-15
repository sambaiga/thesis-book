"""Build acronyms.yml from the thesis acronym list. A nested \\ac{X} in a long name becomes the long name of X and its short form."""
import re
from pathlib import Path

src = Path("~/Documents/projects/PhD_anthony_thesis_final/Chapters/Thesis-MSc-Acronyms.tex").expanduser().read_text()
src = re.sub(r"(?<!\\)%.*", "", src)
items = dict(re.findall(r"\\acro\{([^{}]+)\}(?:\[[^\]]*\])?\{((?:[^{}]|\{[^{}]*\})*)\}", src))
long = {k: re.sub(r"\\acp?\{([^{}]+)\}", lambda m: f"{items[m.group(1)]} ({m.group(1)})", v) for k, v in items.items()}
lines = ["---", "acronyms:", "  keys:"]
for k, v in long.items():
    lines += [f'    - shortname: "{k}"', f'      longname: "{v}"']
Path("acronyms.yml").write_text("\n".join(lines) + "\n---\n")
print(len(long), "acronyms")
