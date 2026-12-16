"""Word-level difference between a thesis chapter (LaTeX) and its rendered HTML. Usage: textdiff.py CHAPTER.tex PAGE.html"""
import difflib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from convert import BRACES, strip_comments, unwrap_groups, units  # noqa: E402

t = strip_comments(Path(sys.argv[1]).read_text())
t = re.sub(r"\\begin\{(figure|table|equation\*?|align\*?)\}.*?\\end\{\1\}", "", t, flags=re.S)
t = re.sub(r"\\(?:begin|end)\{landscape\}", "", t)
t = units(t)
t = re.sub(r"\\acs?p?\{([^}]*)\}", r"\1", t)
t = re.sub(r"\\[cC]ref\{[^}]*\}|\\cite\{[^}]*\}|\\label\{[^}]*\}|\\texorpdfstring\{[^}]*\}\{[^}]*\}", "", t)
t = re.sub(r"\\fancychapter\{(?:[^{}]|\{[^{}]*\})*\}", "", t)
t = unwrap_groups(t)
a = subprocess.run(["pandoc", "-f", "latex", "-t", "plain", "--wrap=none"], input=t, capture_output=True, text=True)
if a.returncode:
    sys.exit(a.stderr[:300])
html = Path(sys.argv[2]).read_text()
m = re.search(r"<main.*?</main>", html, re.S).group(0)
m = re.sub(r"<figure.*?</figure>|<table.*?</table>|<span class=\"math display\">.*?</span>|<div id=\"fig-[^>]*>.*?</div>", "", m, flags=re.S)
b = subprocess.run(["pandoc", "-f", "html", "-t", "plain", "--wrap=none"], input=m, capture_output=True, text=True).stdout
norm = lambda s: re.sub(r"\[[\d,\s–-]+\]", "", re.sub(r"[“”\"‘’'\u202f\u00a0]", " ", s)).split()  # noqa: E731
def nomath(x):
    x = re.sub(r"\$[^$]*\$|\\\(.*?\\\)|\\\[.*?\\\]", " ", x, flags=re.S)
    return re.sub(r"\bFigure \d+\.\d+[a-z:]?|\b(?:Section|Equation|Table|Chapter) [\d.]+|\b\d+\.\d+(?:\.\d+)?\b", " ", x)


A, B = norm(nomath(a.stdout)), norm(nomath(b))
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
print(len(A), "source words |", len(B), "book words | ratio", round(sm.ratio(), 3))
for op, i1, i2, j1, j2 in sm.get_opcodes():
    x, y = " ".join(A[i1:i2]), " ".join(B[j1:j2])
    if op != "equal" and not (len(x) < 9 and y.endswith(")")):
        print(op, "|", x[:70], "|", y[:100])
