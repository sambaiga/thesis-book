# Defects of the submitted thesis, corrected in the book

The submitted PDF contains the defects below, all of the LaTeX source. The book corrects each one in the converter
(`corrected()` in `scripts/convert/convert.py`), so the book differs from the submitted PDF in exactly these places.
The thesis sources are unchanged; correct them there to remove the difference.

| Chapter | Where | Defect in the submitted thesis | Correction in the book |
|---|---|---|---|
| 2 | Equations of the Huber loss | An `align` block ends with `\\`, so LaTeX numbers an empty row and later equations shift by one. | The empty row is dropped. |
| 2 | Reference to the Huber function | `\cref{eq:huber_fn}` points at an unnumbered `equation*`, so it prints "Section 2.2.3". | The equation is numbered and the reference prints "Equation". |
| 3 | Results table | The cells print "blue0.164", "blue4.928" and "green0.165". | The colour words are removed. |
| 4 | Forecast horizons of Experiment 2 | `$H \in { 2, 24, ... }$` uses plain braces, so the set braces do not print. | The braces are escaped and print. |
| 6 | Introduction of the MLPGAM backbone | A review note `\cld{~\cite{Faustine2024}}` prints "Chapter 4CLD: [citation]". | The label "CLD:" is dropped; the citation stays. |
| 7 | Operational decision experiment | A `{` before "Event probabilities are estimated" is never closed. | The brace is removed. |
| 7 | Tables of differences | Signs written `$-$0.02` print the dollar signs in the Markdown pipe tables. | The sign is written as the character itself. |
| 3 | Figure caption, correlation of calendar features | "calender" for "calendar". | Spelled "calendar". |
| 4 | Significance paragraph | "sigificance" for "significance". | Spelled "significance". |

Chapter numbers are those of the printed thesis. Source lines: Chapter 3 `Chapters/Chapter-3.tex` 267 to 268; Chapter 6
`Chapters/Chapter-7.tex` 169; Chapter 7 `Chapters/Chapter-6.tex` 821.

Differences of the book that are not defects of the thesis: the Resumo is hyphenated with the Portuguese patterns of
TeX Live, which LuaTeX loads from `assets/hyph-pt.pat.txt`, and the web edition links every acronym to the Acronyms page.
