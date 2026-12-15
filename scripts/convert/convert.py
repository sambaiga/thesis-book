"""Convert one LaTeX chapter of the thesis to a Quarto chapter without changing its content.

Usage: python scripts/convert/convert.py CHAPTER.tex OUT.qmd
The thesis source is read, never written. Figures are converted separately by figures.py.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

SOURCE = Path("~/Documents/projects/PhD_anthony_thesis_final").expanduser()


def ident(label: str) -> str:
    """Turn a LaTeX label into a Quarto identifier, keeping the thesis prefix as the Quarto type."""
    head, _, tail = label.partition(":")
    kind = {"fig": "fig", "subfig": "fig", "tab": "tbl", "eq": "eq", "alg": "alg"}.get(head)
    if kind is None:
        kind, tail = "sec", (tail if head in {"chap", "sec"} else label)
    tail = re.sub(r"[^a-zA-Z0-9]+", "-", tail).strip("-").lower()
    return f"{kind}-{tail}"


def strip_comments(text: str) -> str:
    """Drop LaTeX comments (an unescaped percent sign to the end of the line)."""
    return re.sub(r"(?<!\\)%.*", "", text)


class Tokens:
    """Placeholders that survive pandoc and are replaced by Quarto markup afterwards."""

    def __init__(self) -> None:
        self.items: list[str] = []

    def add(self, markup: str) -> str:
        self.items.append(markup)
        return f"ZZTOK{len(self.items) - 1}ZZ"

    def restore(self, text: str) -> str:
        for _ in range(3):
            text = re.sub(r"ZZTOK(\d+)ZZ", lambda m: self.items[int(m.group(1))], text)
        return text


def replace_macros(text: str, tok: Tokens) -> str:
    """Acronyms, cross-references and headings that pandoc cannot express."""
    text = re.sub(r"\\texorpdfstring\{(?:[^{}]|\{[^{}]*\})*\}\{([^{}]*)\}", r"\1", text)

    def acr(m: re.Match) -> str:
        plural = m.group(1) == "acp"
        return tok.add("{{< acr %s%s >}}" % (m.group(2), " plural=true" if plural else ""))

    text = re.sub(r"\\(acp|ac)\{([^{}]+)\}", acr, text)

    def ref(m: re.Match) -> str:
        refs = ["@" + ident(k.strip()) for k in m.group(1).split(",")]
        return tok.add(refs[0] if len(refs) == 1 else ", ".join(refs[:-1]) + " and " + refs[-1])

    text = re.sub(r"\\[cC]ref\{([^{}]+)\}", ref, text)
    text = re.sub(r"\\label\{([^{}]+)\}", lambda m: tok.add("{#" + ident(m.group(1)) + "}"), text)
    return text


def tex_to_md(text: str, tok: Tokens) -> str:
    """Run pandoc on a piece of LaTeX that has had its macros replaced."""
    text = replace_macros(text, tok)
    out = subprocess.run(
        ["pandoc", "-f", "latex-auto_identifiers", "-t", "markdown-smart", "--wrap=none", "--markdown-headings=atx", "--shift-heading-level-by=1"],
        input=text, capture_output=True, text=True, check=True,
    ).stdout
    return out.strip()


def image_path(raw: str) -> str:
    """Path of a thesis figure inside the book (converted by figures.py)."""
    p = Path(raw)
    return f"../figures/{p.parent.name}/{p.stem}.{'png' if p.suffix.lower() == '.png' else 'svg'}"


def figure(body: str, tok: Tokens) -> str:
    """A figure environment as a Quarto figure, or a figure with sub-figures."""
    body = re.sub(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", lambda m: "\\caption{" + m.group(1) + "}", body)
    cap = re.search(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", body)
    caption = cap.group(1) if cap else ""
    inner = body.replace(cap.group(0), "") if cap else body
    outer = re.findall(r"\\label\{([^{}]+)\}", caption)
    caption = re.sub(r"\\label\{[^{}]+\}", "", caption)
    subs = re.findall(
        r"\\subfigure\[([^\]]*)\]\{\s*(?:\\label\{([^{}]+)\}\s*)?\\includegraphics(?:\[[^\]]*\])?\{([^{}]+)\}",
        inner,
    )
    if subs:
        outer_label = outer or re.findall(r"\\label\{([^{}]+)\}", re.sub(r"\\subfigure.*?\}\}", "", inner, flags=re.S))
        letters = {lab: chr(97 + i) for i, (_, lab, _) in enumerate(subs) if lab}
        caption = re.sub(r"\\subref\{([^{}]+)\}", lambda m: f"({letters.get(m.group(1), '?')})", caption)
        lines = []
        cols = 2 if len(subs) != 3 else 3
        lines.append("::: {#%s layout-ncol=%d}" % (ident(outer_label[0]), cols))
        for sub, lab, path in subs:
            sub = tex_to_md(sub, tok) if sub.strip() else ""
            attr = "{#%s}" % ident(lab) if lab else ""
            lines.append(f"![{sub}]({image_path(path)}){attr}\n")
        lines.append(tex_to_md(caption, tok))
        lines.append(":::")
        return "\n".join(lines)
    path = re.search(r"\\includegraphics(?:\[([^\]]*)\])?\{([^{}]+)\}", inner)
    width = ""
    if path and path.group(1):
        w = re.search(r"width=([0-9.]*)\\(?:text|line)width", path.group(1))
        if w:
            width = f' width="{round(float(w.group(1) or 1) * 100)}%"'
    label = outer or re.findall(r"\\label\{([^{}]+)\}", inner)
    attr = "{#%s%s}" % (ident(label[0]), width)
    return f"![{tex_to_md(caption, tok)}]({image_path(path.group(2))}){attr}"


def convert(src: Path) -> str:
    text = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", src.read_text(), flags=re.S)
    text = strip_comments(text)
    tok = Tokens()
    title = re.search(r"\\fancychapter\{([^{}]+)\}", text).group(1)
    text = re.sub(r"\\fancychapter\{[^{}]+\}|\\cleardoublepage|\\centering", "", text)
    label = re.search(r"\\label\{(chap:[^{}]+)\}", text).group(1)
    text = text.replace(f"\\label{{{label}}}", "", 1)
    text = re.sub(
        r"\\begin\{figure\}(?:\[[^\]]*\])?(.*?)\\end\{figure\}",
        lambda m: "\n\nZZFIGBLOCK%sZZ\n\n" % tok.add(figure(m.group(1), tok))[5:-2],
        text, flags=re.S,
    )
    md = tex_to_md(text, tok)
    md = re.sub(r"ZZFIGBLOCKZZ|ZZFIGBLOCK(\d+)ZZ", lambda m: f"ZZTOK{m.group(1)}ZZ", md)
    md = tok.restore(md)
    md = re.sub(r"^(#{2,} .*)\n\n\{(#sec-[^}]+)\} ?", r"\1 {\2}\n\n", md, flags=re.M)
    arabic = '::: {.content-visible when-format="pdf"}\n```{=latex}\n\\pagenumbering{arabic}\n```\n:::\n\n' if src.name == "Chapter-1.tex" else ""
    return f"{arabic}# {title} {{#{ident(label)}}}\n\n{md}\n"


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.write_text(convert(src))
    print(f"wrote {out}")
