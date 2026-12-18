# Defects of the submitted thesis, kept as printed

The book reproduces the submitted PDF without changing its content. These defects of the LaTeX source are therefore
present in the book as well. Each can be corrected in the LaTeX source and the converter rerun.

| Chapter | Where | Defect | Source |
|---|---|---|---|
| 2 | Equations of the Huber loss | An `align` block ends with `\\`, so LaTeX numbers an empty row and the later equations shift by one. | `Chapters/Chapter-2.tex` |
| 2 | Reference to the Huber function | `\cref{eq:huber_fn}` points at an unnumbered `equation*`, so it prints "Section 2.2.3". | `Chapters/Chapter-2.tex` |
| 3 | Results table | The cells print "blue0.164", "blue4.928" and "green0.165": colour words left in front of the numbers. | `Chapters/Chapter-3.tex`, lines 267 to 268 |
| 6 | Introduction of the MLPGAM backbone | A review note `\cld{~\cite{Faustine2024}}` prints "Chapter 4CLD: [citation]". | `Chapters/Chapter-7.tex`, line 169 |
| 7 | Operational decision experiment | A `{` before "Event probabilities are estimated" is never closed. LaTeX tolerates it; the converter removes it. | `Chapters/Chapter-6.tex`, line 821 |
| 4 | Forecast horizons of Experiment 2 | `$H \in { 2, 24, ... }$` uses plain braces, so the set braces do not print. | `Chapters/Chapter-4.tex` |

Differences of the book that are not defects of the thesis: the Resumo is hyphenated with the Portuguese patterns of
TeX Live, which LuaTeX loads from `assets/hyph-pt.pat.txt`, and the web edition links every acronym to the Acronyms page.
