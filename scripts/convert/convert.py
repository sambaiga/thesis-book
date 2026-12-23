"""Convert one LaTeX chapter of the thesis to a Quarto chapter without changing its content.

Usage: python scripts/convert/convert.py CHAPTER.tex OUT.qmd
The thesis source is read, never written. Figures are converted separately by figures.py.
"""

from __future__ import annotations

import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

SOURCE = Path("~/Documents/projects/PhD_anthony_thesis_final").expanduser()
CHAPTERS = ["Chapter-1", "Chapter-2", "Chapter-3", "Chapter-4", "Chapter-5", "Chapter-7", "Chapter-6", "Chapter-10"]
CHAPTER_NUMBER = {}  # label of a chapter -> its printed number, filled by label_map

BRACES = r"((?:[^{}]|\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\})*)"  # a group with up to three levels of nesting
COLOURS = {"data": "A6662D", "param": "7035B7", "func": "107591", "hyp": "8D5DC5"}
THIN = "\u202f"


def strip_comments(text: str) -> str:
    """Drop `comment` environments and LaTeX comments (an unescaped percent sign to the end of the line)."""
    text = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", text, flags=re.S)
    return re.sub(r"(?<!\\)%.*", "", text)



def corrected(text: str) -> str:
    """The thesis source with the defects of the submitted PDF corrected (listed in docs/thesis-defects.md)."""
    # \Ac{X} is \ac{X} with a capital first letter (it opens sentences); the acronym extension prints the same text.
    text = text.replace("\\Ac{", "\\ac{").replace("{table*}", "{table}")
    # A labelled equation* is cited by \cref but carries no number, so the reference printed a section: number it.
    text = re.sub(r"\\begin\{equation\*\}(\s*\\label\{[^{}]+\}.*?)\\end\{equation\*\}", r"\\begin{equation}\1\\end{equation}", text, flags=re.S)
    # Colour words left in front of table numbers: {blue}{0.164}.
    text = re.sub(r"\{(?:blue|green|red)\}(?=\{[0-9.]+\})", "", text)
    # The sets of horizon and context lengths were written with plain braces, which do not print.
    text = re.sub(r"\\in\s*\{\s*([0-9][0-9, ]*?)\s*\}", r"\\in \\{ \1 \\}", text)
    # An unclosed brace before "Event probabilities" (harmless in LaTeX, fatal for pandoc).
    return text.replace("\n{Event probabilities are estimated", "\nEvent probabilities are estimated", 1)


def slug(label: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", label).strip("-").lower()


@lru_cache(maxsize=1)
def label_map() -> dict[str, str]:
    """Quarto identifier of every label of the printed thesis, by the kind of object the label sits in."""
    out: dict[str, str] = {}
    for number, name in enumerate(CHAPTERS, 1):
        text = corrected(strip_comments((SOURCE / "Chapters" / f"{name}.tex").read_text()))
        kinds = {}
        for env, kind in (("figure", "fig"), ("table\\*?", "tbl"), ("algorithm", "alg"), ("equation\\*?", "eq"), ("align\\*?", "eq")):
            for m in re.finditer(rf"\\begin\{{({env})\}}(.*?)\\end\{{\1\}}", text, flags=re.S):
                for lab in re.findall(r"\\label\{([^{}]+)\}", m.group(2)):
                    kinds[lab] = kind
        # A label inside an unnumbered equation* takes the number of the enclosing section in LaTeX, as the thesis prints it.
        sections = [(m.start(), m.group(2)) for m in re.finditer(r"\\(?:sub)*section\*?\{" + BRACES + r"\}\s*\\label\{([^{}]+)\}", text)]
        for m in re.finditer(r"\\begin\{equation\*\}(.*?)\\end\{equation\*\}", text, flags=re.S):
            for lab in re.findall(r"\\label\{([^{}]+)\}", m.group(1)):
                before = [name for pos, name in sections if pos < m.start()]
                if before:
                    kinds[lab] = "alias:" + before[-1]
        for lab in re.findall(r"\\label\{([^{}]+)\}", text):
            kind = kinds.get(lab, "sec")
            if kind.startswith("alias:"):
                out[lab] = "ALIAS:" + kind[6:]
                continue
            out[lab] = f"{kind}-{slug(lab if kind == 'sec' else lab.split(':', 1)[-1])}"
            if lab.startswith("subfig:"):  # a sub-figure label must not collide with the label of its figure
                out[lab] = "fig-sub-" + slug(lab.split(":", 1)[-1])
            if lab.startswith("chap:"):
                CHAPTER_NUMBER[lab] = number
    return out


def ident(label: str) -> str:
    label = label.strip()
    # Labels of the appendix are not in the chapter map: the prefix of the label gives the kind.
    appendix = {"tab:": "tbl-", "fig:": "fig-", "eqn:": "eq-", "eq:": "eq-"}
    fallback = next((v + slug(label.split(":", 1)[1]) for k, v in appendix.items() if label.startswith(k)), "sec-" + slug(label))
    found = label_map().get(label, fallback)
    if found.startswith("ALIAS:"):
        return ident(found[6:])
    return found


class Tokens:
    """Placeholders that survive pandoc and are replaced by Quarto markup afterwards."""

    def __init__(self) -> None:
        self.items: list[str] = []

    def add(self, markup: str) -> str:
        self.items.append(markup)
        return f"ZZTOK{len(self.items) - 1}ZZ"

    def restore(self, text: str) -> str:
        for _ in range(4):
            text = re.sub(r"ZZTOK(\d+)ZZ", lambda m: self.items[int(m.group(1))], text)
        return text


def acronym_keys(text: str):
    """The acronyms of a chapter in order of use, as the acronym package counts them (\\ac and \\acp mark a use, \\acs does not)."""
    return [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r"\\(acp|ac)\{([^{}]+)\}", text)]


def mark_first_uses(text: str, name: str) -> str:
    """Rewrite the first use of each acronym in the whole thesis as \\acF or \\acpF. The package resets once, before Chapter 1."""
    seen: set[str] = set()
    for earlier in CHAPTERS[: CHAPTERS.index(name)]:
        seen |= {k for _, _, k in acronym_keys(corrected(strip_comments((SOURCE / "Chapters" / f"{earlier}.tex").read_text())))}

    def mark(m: re.Match) -> str:
        if m.group(2) in seen:
            return m.group(0)
        seen.add(m.group(2))
        return f"\\{m.group(1)}F{{{m.group(2)}}}"

    return re.sub(r"\\(acp|ac)\{([^{}]+)\}", mark, text)


# ---- units -------------------------------------------------------------------------------------------------------
PREFIX = {"kilo": "k", "mega": "M", "milli": "m"}
UNIT = {"watt": "W", "volt": "V", "hour": "h", "ampere": "A", "metre": "m", "percent": "\\%", "degreeCelsius": "°C",
        "kWp": "kWp", "pu": "p.u.", "kvar": "kvar", "var": "var", "second": "s", "minute": "min", "hertz": "Hz"}
SUPER = {"1": "⁻¹", "2": "⁻²"}


def unit_text(raw: str) -> str:
    """Typeset the unit argument of \\SI the way siunitx does: units separated by a thin space, \\per as a negative power."""
    parts, power, prefix, square = [], False, "", False
    for tok in re.findall(r"\\[a-zA-Z]+|[A-Za-z.°%]+", raw):
        name = tok.lstrip("\\")
        if name == "per":
            power = True
        elif name in PREFIX:
            prefix = PREFIX[name]
        elif name == "square":
            square = True
        else:
            sym = UNIT.get(name, name)
            if name == "percent":
                parts.append(sym)
                continue
            sym = prefix + sym
            if power:
                sym += SUPER["2" if square else "1"]
                power = False
            elif square:
                sym += "²"
            parts.append(sym)
            prefix, square = "", False
    return "\u2009".join(parts)


def units(text: str) -> str:
    def si(m: re.Match) -> str:
        num = m.group(1).replace("\\pm", "±")
        unit = unit_text(m.group(2))
        return (num + THIN + unit) if num else unit

    text = re.sub(r"\$\s*\\SI\{([^{}]*)\}\{([^{}]*)\}\s*\$", si, text)
    text = re.sub(
        r"\\SIrange\{([^{}]*)\}\{([^{}]*)\}\{([^{}]*)\}",
        lambda m: f"{m.group(1)}{THIN}{unit_text(m.group(3))} to {m.group(2)}{THIN}{unit_text(m.group(3))}",
        text,
    )
    text = re.sub(r"\\SI\{([^{}]*)\}\{([^{}]*)\}", si, text)
    text = re.sub(r"\\si\{([^{}]*)\}", lambda m: unit_text(m.group(1)), text)
    return re.sub(r"\\num\{([^{}]*)\}", r"\1", text)


# ---- macros ------------------------------------------------------------------------------------------------------
def math_macros(text: str) -> str:
    """Thesis macros that are not standard LaTeX: semantic colours, vectors, ceilings and floors."""
    for name, hexcode in COLOURS.items():
        text = re.sub(rf"\\{name}(?![a-zA-Z])", rf"\\textcolor[HTML]{{{hexcode}}}", text)
    text = re.sub(r"\\vect(?![a-zA-Z])", r"\\mathbf", text)
    text = re.sub(r"\\ceil\{" + BRACES + r"\}", r"\\left\\lceil \1 \\right\\rceil", text)
    text = re.sub(r"\\floor\{" + BRACES + r"\}", r"\\left\\lfloor \1 \\right\\rfloor", text)
    text = re.sub(r"\\(?:group|fix)\{" + BRACES + r"\}", r"\1", text)
    return text


def math_ac(text: str) -> str:
    """An acronym inside mathematics is typeset as its short form."""
    return re.sub(r"\\ac(?:s|p|F|pF)?\{([^{}]+)\}", r"\\text{\1}", text)


def unwrap_groups(text: str) -> str:
    """Remove bare grouping braces, which the author used to mark edits. A group that spans paragraphs defeats pandoc."""
    chars, drop, stack = list(text), set(), []
    for i, ch in enumerate(chars):
        if ch == "{" and (i == 0 or text[i - 1] != "\\"):
            prev = text[i - 1] if i else "\n"
            bare = not (prev.isalnum() or prev in "}]*_^")
            stack.append((i, bare))
        elif ch == "}" and (i == 0 or text[i - 1] != "\\") and stack:
            start, bare = stack.pop()
            if bare:
                drop |= {start, i}
    return "".join(c for i, c in enumerate(text) if i not in drop)


def replace_macros(text: str, tok: Tokens) -> str:
    """Acronyms, cross-references and units that pandoc cannot express."""
    text = units(math_macros(text))
    text = re.sub(r"(?<![\\$])\$(?!\$)(.+?)(?<!\\)\$", lambda m: tok.add(math_ac(m.group(0))), text)
    text = unwrap_groups(text)
    # A review note macro left in the thesis printed "CLD: [citation]"; the citation is kept, the note label dropped.
    text = re.sub(r"\\cld\{(" + BRACES + r")\}", lambda m: m.group(1), text)
    text = re.sub(r"\\texorpdfstring\{" + BRACES + r"\}\{([^{}]*)\}", r"\2", text)
    text = re.sub(r"\\acs\{([^{}]+)\}", lambda m: tok.add('{{< acr %s first_use=false >}}' % m.group(1)), text)
    text = re.sub(
        r"\\(acpF|acF|acp|ac)\{([^{}]+)\}",
        lambda m: tok.add(
            "{{< acr %s%s%s >}}"
            % (m.group(2), " plural=true" if m.group(1).startswith("acp") else "", "" if m.group(1).endswith("F") else " first_use=false")
        ),
        text,
    )
    label_map()
    text = re.sub(
        r"Ch\.~\\ref\{(chap:[^{}]+)\}", lambda m: "Ch." + THIN + str(CHAPTER_NUMBER.get(m.group(1), "?")), text
    )

    def ref(m: re.Match) -> str:
        refs = ["@" + ident(k) for k in m.group(1).split(",")]
        return tok.add(refs[0] if len(refs) == 1 else ", ".join(refs[:-1]) + " and " + refs[-1])

    text = re.sub(r"\\[cC]ref\{([^{}]+)\}", ref, text)
    text = re.sub(r"\\label\{([^{}]+)\}", lambda m: tok.add("{#" + ident(m.group(1)) + "}"), text)
    return text


def tex_to_md(text: str, tok: Tokens) -> str:
    """Run pandoc on a piece of LaTeX that has had its macros replaced."""
    text = replace_macros(text, tok)
    out = subprocess.run(
        ["pandoc", "-f", "latex-auto_identifiers", "-t", "markdown-smart", "--wrap=none", "--markdown-headings=atx",
         "--shift-heading-level-by=1",
         "--lua-filter", str(Path(__file__).parent / "notes.lua")],
        input=text, capture_output=True, text=True,
    )
    if out.returncode:
        raise SystemExit(f"pandoc failed: {out.stderr}\n---\n{text[:600]}")
    return out.stdout.strip()


def image_path(raw: str) -> str:
    """Path of a thesis figure inside the book (converted by figures.py)."""
    p = Path(raw)
    stem = re.sub(r"-+", "-", re.sub(r"[^A-Za-z0-9_.]", "-", p.stem)).strip("-")  # no spaces or brackets in file names
    return f"../figures/{p.parent.name.lower()}/{stem}.{'png' if p.suffix.lower() == '.png' else 'svg'}"


# ---- figures -----------------------------------------------------------------------------------------------------
def figure(body: str, tok: Tokens) -> str:
    """A figure environment as a Quarto figure, or a figure with sub-figures laid out in rows as in the thesis."""
    cap = re.search(r"\\caption\{" + BRACES + r"\}", body)
    caption = cap.group(1) if cap else ""
    inner = body.replace(cap.group(0), "") if cap else body
    outer = re.findall(r"\\label\{([^{}]+)\}", caption)
    caption = re.sub(r"\\label\{[^{}]+\}", "", caption)
    subs = re.findall(
        r"\\subfigure\[([^\]]*)\]\s*\{\s*(?:\\label\{([^{}]+)\}\s*)?\\includegraphics(?:\[([^\]]*)\])?\{([^{}]+)\}", inner
    )
    if subs:
        outer = outer or re.findall(r"\\label\{([^{}]+)\}", re.sub(r"\\subfigure.*?\}\}", "", inner, flags=re.S))
        letters = {lab: chr(97 + i) for i, (_, lab, _, _) in enumerate(subs) if lab}
        caption = re.sub(r"\\subref\{([^{}]+)\}", lambda m: f"({letters.get(m.group(1), '?')})", caption)
        widths = []
        for _, _, opt, _ in subs:
            w = re.search(r"width=([0-9.]+)\\(?:text|line)width", opt or "")
            widths.append(float(w.group(1)) if w else 1 / len(subs))
        rows, row, total = [], [], 0.0
        for w in widths:
            if row and total + w > 1.02:
                rows.append(row)
                row, total = [], 0.0
            row.append(w)
            total += w
        rows.append(row)
        layout = "[" + ",".join("[" + ",".join(str(round(w * 100)) for w in r) + "]" for r in rows) + "]"
        lines = ["::: {#%s layout=\"%s\"}" % (ident(outer[0]), layout)]
        for sub, lab, _, path in subs:
            sub = tex_to_md(sub, tok) if sub.strip() else ""
            attr = "{#%s}" % ident(lab) if lab else ""
            lines.append(f"![{sub}]({image_path(path)}){attr}\n")
        lines += [tex_to_md(caption, tok), ":::"]
        return "\n".join(lines)
    path = re.search(r"\\includegraphics(?:\[([^\]]*)\])?\{([^{}]+)\}", inner)
    width = ""
    if path and path.group(1):
        w = re.search(r"width=([0-9.]*)\\(?:text|line)width", path.group(1))
        if w:
            width = f' width="{round(float(w.group(1) or 1) * 100)}%"'
    label = outer or re.findall(r"\\label\{([^{}]+)\}", inner)
    return f"![{tex_to_md(caption, tok)}]({image_path(path.group(2))}){{#{ident(label[0])}{width}}}"


# ---- tables ------------------------------------------------------------------------------------------------------
def cell_md(cell: str, tok: Tokens) -> str:
    cell = cell.strip().replace("$<$", "\\textless{}").replace("$>$", "\\textgreater{}")  # a lone < inside $ confuses the pipe table
    # A sign set as $-$0.02 is not math for pandoc (the closing $ is followed by a digit): write the sign itself.
    cell = cell.replace("$-$", "\u2212").replace("$+$", "+")
    cell = re.sub(r"\s*(\$\\pm\$)\s*", "\u00a0\\1\u00a0", cell)  # keep mean ± deviation on one line
    cell = re.sub(r"\\multirow\{\d+\}\{\*\}\{" + BRACES + r"\}", r"\1", cell)
    cell = re.sub(r"\\multicolumn\{\d+\}\{[^{}]*\}\{" + BRACES + r"\}", r"\1", cell)
    cell = re.sub(r"\\parbox\{[^{}]*\}\{" + BRACES + r"\}", r"\1", cell)
    cell = re.sub(r"\\footnote\{" + BRACES + r"\}", lambda m: tok.add("^[" + tex_to_md(m.group(1), tok).replace("\n", " ") + "]<span></span>"), cell)
    cell = re.sub(r"\\used\[(\w+)\]", lambda m: tok.add("[●]{.c-%s}" % m.group(1)), cell)
    cell = re.sub(
        r"\\textcolor\{(rq\w+)\}\{\\textbf\{([^{}]*)\}\}", lambda m: tok.add("[**%s**]{.c-%s}" % (m.group(2), m.group(1))), cell
    )
    # \B is \bfseries in the thesis preamble: it sets the rest of the cell in bold (the best result of the column).
    if re.match(r"\\B(?![A-Za-z])", cell):
        cell = "\\textbf{" + re.sub(r"\\B(?![A-Za-z])\s*", "", cell) + "}"
    md = tex_to_md(cell, tok) if cell else ""
    return md.replace("\n", " ").replace("|", "\\|")


def table(body: str, tok: Tokens, body_env: str = "") -> str:
    """A table environment as a pipe table. Merged cells are written once and left blank below or beside."""
    cap = re.search(r"\\caption\{" + BRACES + r"\}", body)
    label = re.search(r"\\label\{([^{}]+)\}", body)
    tab = re.search(r"\\begin\{tabular\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}(.*?)\\end\{tabular\}", body, flags=re.S)
    spec = re.sub(r"@\{[^{}]*\}", "", tab.group(1))
    aligns = []
    for m in re.finditer(r"[lcr]|p\{[^{}]*\}", spec):
        aligns.append({"l": ":--", "c": ":-:", "r": "--:"}.get(m.group(0), ":--"))
    content = re.sub(r"\\(?:toprule|midrule|bottomrule|hline)|\\cmidrule(?:\([a-z]+\))?\{[^{}]*\}|\\arrayrulecolor\{\w+\}", "", tab.group(2))
    rows = []
    pm_cols: set[int] = set()
    for chunk in re.split(r"\\\\(?:\[[^\]]*\])?", content):
        if not chunk.strip():
            continue
        cells = re.split(r"(?<!\\)&", chunk)
        pm_cols.update(j for j, c in enumerate(cells) if "\\pm" in c)
        row = []
        for c in cells:
            span = re.match(r"\s*\\multicolumn\{(\d+)\}", c)
            row += [cell_md(c, tok)] + [""] * (int(span.group(1)) - 1 if span else 0)
        rows.append(row)
    width = max(len(r) for r in rows)
    aligns = aligns[:width] + [":--"] * (width - len(aligns))
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |", "|" + "|".join(aligns) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    caption = tex_to_md(cap.group(1), tok) if cap else ""
    sizes = []
    for i in range(width):
        longest = 0
        for r in rows:
            t = re.sub(r"\{\{<[^>]*>\}\}", "XXXXXXXXXX", r[i])
            t = re.sub(r"ZZTOK\d+ZZ|\[@[^\]]*\]|\^\[.*?\]|\[\*{0,2}|\*{0,2}\]\{[^}]*\}", "X", t)
            longest = max(longest, max((len(w) for w in re.split(r"[ \t]+", t)), default=0), min(len(t), 28))
        sizes.append(max(longest, 5))
    # Columns of mean ± deviation values share one width so that no value wraps.
    pm = sorted(i for i in pm_cols if i < width)
    if pm:
        top = min(max(sizes[i] for i in pm), 14)  # "0.094 ± 0.008" is 13 characters wide
        for i in pm:
            sizes[i] = top
    widths = [round(100 * v / sum(sizes)) for v in sizes]
    block = "\n".join(out) + f"\n\n: {caption} {{#{ident(label.group(1))} tbl-colwidths=\"{widths}\"}}"
    if "\\tablescaled" in body:
        # The thesis scales this table to the text width: print it in a smaller type so that mean ± deviation cells do not break.
        block = ('::: {.content-visible when-format="pdf"}\n```{=latex}\n{\\footnotesize\n```\n:::\n\n' + block
                 + '\n\n::: {.content-visible when-format="pdf"}\n```{=latex}\n}\n```\n:::')
    if "landscape" in body_env or (width >= 10 and pm):
        block = ('::: {.content-visible when-format="pdf"}\n```{=latex}\n\\begin{landscape}\n```\n:::\n\n' + block
                 + '\n\n::: {.content-visible when-format="pdf"}\n```{=latex}\n\\end{landscape}\n```\n:::')
    return block


# ---- algorithms --------------------------------------------------------------------------------------------------
def group_at(text: str, i: int) -> tuple[str, int]:
    """The braced group that starts at or after position i, and the position after it."""
    start = text.index("{", i)
    depth = 0
    for j in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[j], 0) if text[j - 1] != "\\" else 0
        if depth == 0:
            return text[start + 1 : j], j + 1
    raise ValueError("unbalanced group")


def algorithm_lines(text: str, depth: int, tok: Tokens) -> list[str]:
    """The lines of an algorithm2e body: \\KwInput, \\While, \\For and statements ended by \\;. Blocks are closed by `end`."""
    pad = "\u00a0" * 4 * depth
    out, i = [], 0
    while i < len(text):
        rest = text[i:]
        if not rest.strip():
            break
        m = re.match(r"\s*\\(While|For)\s*", rest)
        k = re.match(r"\s*\\(?:KwInput|Require)\s*", rest)
        cm = re.match(r"\s*\\tcp\{", rest)
        if cm:
            arg, j = group_at(text, i + cm.end() - 1)
            out.append(f"{pad}*\u25b7 {tex_to_md(arg, tok)}*")
            i = j
        elif m:
            word = m.group(1).lower()
            cond, j = group_at(text, i + m.end() - 1)
            body, j = group_at(text, j)
            out.append(f"{pad}**{word}** {tex_to_md(cond, tok)} **do**")
            out += algorithm_lines(body, depth + 1, tok)
            out.append(f"{pad}**end**")
            i = j
        elif k:
            arg, j = group_at(text, i + k.end() - 1)
            label_text = "Require:" if "Require" in rest[: k.end()] else "Input:"
            one_line = re.sub(r"\s+", " ", arg)
            out.append(f"{pad}**{label_text}** {tex_to_md(one_line, tok)}")
            i = j
        else:
            stops = [x for x in (text.find("\\;", i), *[mm.start() + i for mm in [re.search(r"\\(?:While|For|KwInput|Require)\b|\\tcp\{", rest)] if mm]) if x >= 0]
            end = min(stops) if stops else len(text)
            trailing = re.search(r"\\tcp\*\[r\]\{", text[i:end])
            if trailing:  # a trailing comment ends the statement as well
                end = group_at(text, i + trailing.end() - 1)[1]
            statement = re.sub(r"\\tcp\*\[r\]\{(" + BRACES + r")\}", lambda mm: " \u25b7 " + mm.group(1), text[i:end].strip())
            if statement:
                out.append(f"{pad}{tex_to_md(statement, tok)}")
            i = end + 2 if text.startswith("\\;", end) else end
    return out


def algorithm(body: str, tok: Tokens) -> str:
    """An algorithm2e environment as a numbered Algorithm block (a line block with the caption below)."""
    cap = re.search(r"\\caption\{" + BRACES + r"\}", body)
    label = re.search(r"\\label\{([^{}]+)\}", body)
    inner = re.sub(r"\\caption\{" + BRACES + r"\}|\\label\{[^{}]+\}|\\DontPrintSemicolon", "", body)
    inner = re.sub(r"\$[ \t]*\\;[ \t]*\$", "", inner)
    inner = re.sub(r"\\SetKwInOut\{[^{}]*\}\{[^{}]*\}", "", inner)
    lines = ["| " + line for line in algorithm_lines(inner, 0, tok) if line.strip("\u00a0 ")]
    name = ident(label.group(1)).replace("sec-", "alg-", 1) if label else "alg-x"
    left = '```{=latex}\n\\raggedright\n```\n\n'
    return "::: {#%s}\n%s%s\n\n%s\n:::" % (name, left, "\n".join(lines), tex_to_md(cap.group(1), tok))


# ---- equations ---------------------------------------------------------------------------------------------------
def equation(env: str, body: str, tok: Tokens, counter: list[int], prefix: str) -> str:
    """A display equation. Every row of an align block is numbered in the thesis, so each row becomes an equation."""
    rows = [body] if not env.startswith("align") else [r for r in re.split(r"\\\\", body) if r.strip()]
    blocks = []
    for row in rows:
        labels = re.findall(r"\\label\{([^{}]+)\}", row)
        row = math_ac(math_macros(re.sub(r"\\label\{[^{}]+\}", "", row).strip()))
        # A display line that starts with - + = looks like a list or table rule to the Markdown parser: keep each equation on one line.
        row = re.sub(r"\s*\n\s*", " ", row)
        unnumbered = "\\nonumber" in row or "\\notag" in row
        row = row.replace("\\nonumber", "").replace("\\notag", "")
        if env.startswith("align"):
            row = row.replace("&", "")
        if env.endswith("*") or unnumbered:
            blocks.append(f"$$\n{row}\n$$")
            continue
        counter[0] += 1
        name = ident(labels[0]) if labels else f"eq-{prefix}-{counter[0]}"
        blocks.append(f"$$\n{row}\n$$ {{#{name}}}")
    return "\n\n".join(blocks)


# ---- chapter -----------------------------------------------------------------------------------------------------
def convert(src: Path) -> str:
    # \Ac{X} is \ac{X} with a capital first letter (it opens sentences); the acronym extension prints the same text.
    source = corrected(strip_comments(src.read_text()))
    text = mark_first_uses(source, src.stem)
    # Pandoc does not close inline math at "$" that follows a space, so trim the inside of $ ... $.
    text = re.sub(r"(?<![\\$])\$(?!\$)([^$\n]*?)(?<!\\)\$(?!\$)", lambda m: "$" + m.group(1).strip() + "$", text)
    tok = Tokens()
    title = tex_to_md(re.search(r"\\fancychapter\{" + BRACES + r"\}", text).group(1), tok).replace("\n", " ")
    text = re.sub(r"^[ \t]*\\(?:definecolor|providecommand)\{.*$", "", text, flags=re.M)
    text = re.sub(r"\\begin\{table\}(?:\[[^\]]*\])?(?:(?!\\end\{table\}).)*?\\begin\{adjustbox\}.*?\\end\{table\}", lambda m: m.group(0).replace("\\begin{adjustbox}", "\\tablescaled\\begin{adjustbox}", 1), text, flags=re.S)
    text = re.sub(r"\\fancychapter\{" + BRACES + r"\}|\\cleardoublepage|\\centering|\\hfill|\\(?:begin|end)\{adjustbox\}(?:\{[^{}]*\})?", "", text)
    label = re.search(r"\\label\{(chap:[^{}]+)\}", text).group(1)
    text = text.replace(f"\\label{{{label}}}", "", 1)
    counter, prefix = [0], src.stem.lower().replace("chapter-", "ch")

    def hold(markup: str) -> str:
        return "\n\n%s\n\n" % tok.add(markup)

    text = re.sub(r"\\begin\{figure\}(?:\[[^\]]*\])?(.*?)\\end\{figure\}", lambda m: hold(figure(m.group(1), tok)), text, flags=re.S)
    text = re.sub(
        r"(\\begin\{landscape\})?\s*\\begin\{table\}(?:\[[^\]]*\])?(.*?)\\end\{table\}(\s*\\end\{landscape\})?",
        lambda m: hold(table(m.group(2), tok, "landscape" if m.group(1) else "")),
        text,
        flags=re.S,
    )
    text = re.sub(r"\\begin\{algorithm\}(?:\[[^\]]*\])?(.*?)\\end\{algorithm\}", lambda m: hold(algorithm(m.group(1), tok)), text, flags=re.S)
    text = re.sub(
        r"\\begin\{(equation\*?|align\*?)\}(.*?)\\end\{\1\}",
        lambda m: hold(equation(m.group(1), m.group(2), tok, counter, prefix)),
        text,
        flags=re.S,
    )
    md = tex_to_md(text, tok)
    md = tok.restore(md)
    md = re.sub(r"^(#{2,} .*)\n\n\{(#sec-[^}]+)\} ?", r"\1 {\2}\n\n", md, flags=re.M)
    md = re.sub(r"(\$\$\n.*?\n\$\$ \{#[^}]+\})\n(?=\S)", r"\1\n\n", md, flags=re.S)
    arabic = ""
    if src.name == "Chapter-1.tex":
        arabic = '::: {.content-visible when-format="pdf"}\n```{=latex}\n\\pagenumbering{arabic}\n```\n:::\n\n'
    return f"{arabic}# {title} {{#{ident(label)}}}\n\n{md}\n"


if __name__ == "__main__":
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.write_text(convert(src))
    print(f"wrote {out}")
