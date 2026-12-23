"""Convert the acknowledgements, the English abstract and the Portuguese resumo of the thesis, with their keywords."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from convert import SOURCE, Tokens, strip_comments, tex_to_md

C = SOURCE / "Chapters"


def read(name: str) -> str:
    text = strip_comments((C / name).read_text())
    return re.sub(r"\\acresetall|\\setlength\{\\baselineskip\}\{[0-9]+pt\}|\\noindent|\\par\b", "", text).strip()


def page(title: str, body: str, keys: str | None = None, label: str | None = None, lang: str | None = None) -> str:
    head = f"# {title} {{.unnumbered}}\n\n"
    out = head + tex_to_md(body, Tokens()) + "\n"
    if keys:
        out += f"\n**{keys[0]}** {tex_to_md(keys[1], Tokens())}\n"
    return out


Path("acknowledgements.qmd").write_text(page("Acknowledgments", read("Thesis-MSc-Acknowledgments.tex")))
Path("abstract.qmd").write_text(
    page("Abstract", read("Thesis-MSc-Abstract-EN-Abstract.tex"), ("Keywords:", read("Thesis-MSc-Abstract-EN-KeyWords.tex")))
)
resumo = page("Resumo", read("Thesis-MSc-Abstract-PT-Resumo.tex"), ("Palavras-chave:", read("Thesis-MSc-Abstract-PT-PalavrasChave.tex")))
head, body = resumo.split("\n\n", 1)
resumo = head + "\n\n```{=html}\n<div lang=\"pt\">\n```\n\n::: {.content-visible when-format=\"pdf\"}\n```{=latex}\n\\begingroup\\portuguese\n```\n:::\n\n" + body.rstrip() + "\n\n```{=html}\n</div>\n```\n"
resumo += '\n::: {.content-visible when-format="pdf"}\n```{=latex}\n\\endgroup\n```\n:::\n'
resumo += '\n::: {.content-visible when-format="pdf"}\n```{=latex}\n\\tableofcontents\n\\listoffigures\n\\listoftables\n```\n:::\n'
Path("resumo.qmd").write_text(resumo)
