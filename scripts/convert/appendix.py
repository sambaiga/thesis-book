"""Convert Appendix B (the model parameter table) of the thesis. The model cell is written once per group, as in the PDF."""

import re
from pathlib import Path

SOURCE = Path("~/Documents/projects/PhD_anthony_thesis_final/Chapters/Thesis-MSc-AppendixB.tex").expanduser()
text = re.sub(r"(?<!\\)%.*", "", SOURCE.read_text())
title = re.search(r"\\chapter\{([^{}]+)\}", text).group(1)
caption = re.search(r"\\caption\{([^{}]+)\}", text).group(1).replace("’", "'")
body = text.split("\\endlastfoot", 1)[1].split("\\end{longtable}", 1)[0]
body = re.sub(
    r"\\multicolumn\{1\}\{p\{7cm\}\|\}\{\\makecell\[l\]\{(.*?)\}\}(?=\s*\\\\)",
    lambda m: re.sub(r"\\\\\s*", "", m.group(1)),
    body,
    flags=re.S,
)
rows = []
for chunk in re.split(r"\\\\\s*(?:\\hline)?", body):
    chunk = chunk.replace("\\hline", "").strip()
    if not chunk:
        continue
    cells = [c.strip() for c in chunk.split("&")]
    if len(cells) < 3 and rows:
        cells = [""] + cells
    if len(cells) == 2:
        cells = [""] + cells
    cells[0] = re.sub(r"\\multirow\{\d+\}\{\*\}\{([^{}]+)\}", r"\1", cells[0])
    cells = [re.sub(r"\s+", " ", c).strip().replace("|", "\\|").replace("'", "\\'").replace("*", "\\*") for c in cells]
    rows.append(cells)
out = [f"# {title} {{#sec-appendix-b}}", "", "| Model | Parameter | Search Space |", "|:--|:--|:--|"]
out += ["| " + " | ".join(r) + " |" for r in rows]
out += ["", f": {caption} {{#tbl-hyper-param}}", ""]
Path("appendices").mkdir(exist_ok=True)
Path("appendices/appendix-b.qmd").write_text("\n".join(out))
print(len(rows), "rows")
