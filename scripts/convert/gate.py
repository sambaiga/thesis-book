"""Content-equivalence gate: compare a converted chapter (rendered HTML) with its LaTeX source. Usage: gate.py N.tex N.html"""
import difflib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from convert import strip_comments  # noqa: E402

tex = strip_comments(Path(sys.argv[1]).read_text())
html = Path(sys.argv[2]).read_text()
main = re.search(r"<main.*?</main>", html, re.S).group(0)
count = lambda pat, s: len(re.findall(pat, s))  # noqa: E731
print("figure environments", count(r"\\begin\{figure\}", tex), "| html figures", count(r'<figure[ >]', main) - count(r'<table', main) * 0)
print("images", count(r"\\includegraphics", tex), "| html", count(r"<img ", main))
print("tables", count(r"\\begin\{table\}", tex), "| html", count(r"<table", main))
print("equations", count(r"\\begin\{(equation\*?|align\*?)\}", tex), "| html", count(r'class="math display"', main))
keys = {k.strip() for m in re.findall(r"\\cite\{([^}]*)\}", tex) for k in m.split(",")}
hk = {k for s in re.findall(r'data-cites="([^"]*)"', main) for k in s.split()}
print("cite keys", len(keys), "| html", len(hk), "| missing", sorted(keys - hk), "| extra", sorted(hk - keys))
print("footnotes", count(r"\\footnote", tex), "| html", count(r'id="fn\d', main))
print("unresolved refs in html:", count(r"\?@", main), "| unexpanded shortcodes:", count(r"\{\{<", main))
# Every number with a decimal point in the LaTeX text must appear as often in the book (table cells lose numbers when a macro swallows them).
from collections import Counter  # noqa: E402

plain = re.sub(r"\\(?:label|cite|cref|Cref|includegraphics)(?:\[[^\]]*\])?\{[^}]*\}", "", tex)
plain = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", "", plain)
html_text = re.sub(r"<[^>]+>", " ", main)
num = re.compile(r"(?<![\w.\\])\d+\.\d+(?![\w])")
lost = Counter(num.findall(plain)) - Counter(num.findall(html_text))
print("decimal numbers in LaTeX missing from the book:", dict(lost) if lost else "none")
