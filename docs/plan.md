# Plan: the thesis as a Quarto book

Decisions (2026-12-15): thesis palette and IST identity; web and print editions; private repository; name `thesis-book`.

## Rules
1. Content is frozen: text, figures, tables, equations and references are those of the submitted thesis. The Book 2
   writing rules are not applied to the thesis text.
2. `brand.yml` holds the thesis palette (teal #107591, cyan #00C0BF, orange #F69A48; data #A6662D, parameter #7035B7,
   hyperparameter #8D5DC5). Figures keep the published colours.
3. The converter lives in `scripts/convert/`, so a rerun reproduces the book. No hand edits of generated chapters.
4. The LaTeX PDF stays the official record. This book is a second edition.

## Equivalence gates (per chapter)
Normalised text diff against the PDF; equal counts of figures, tables, equations, algorithms, acronyms; equal citation
keys and labels; ten pages compared side by side; `make check`.

## Phases
0 decisions and plan (done). 1 repository, brand, empty book, front matter (in progress). 2 converter and Chapter 1.
3 Chapter 10 and appendices. 4 Chapters 2 to 7, one pull request each, Chapter 6 last. 5 print edition and cover.
6 publication, only on the author's go.

## Status 2026-12-18
All eight chapters, the front matter and Appendix B are converted and checked (docs/thesis-defects.md lists the defects of the submitted thesis).
Open: publication, only on the author's go.

## Open items
Font swap to TeX Gyre Heros (installed in user TeX Live; the extension names Libre Franklin and Jost in
`latex/fonts.tex`, `_extension.yml` and `tokens/_tokens.scss`); publisher terms before any public release; the
revision macros `\af`, `\lp`, `\cld` must print as plain text.

## Chapter order of the printed thesis (verified 2026-12-15)
1 Chapter-1.tex, 2 Chapter-2.tex, 3 Chapter-3.tex, 4 Chapter-4.tex, 5 Chapter-5.tex, 6 Chapter-7.tex (conformal),
7 Chapter-6.tex (multi-target), 8 Chapter-10.tex. Appendix A is commented out of the thesis; only Appendix B is printed.
Files are named by printed number (`chapters/01-introduction.qmd`, `chapters/08-conclusion.qmd`, `appendices/appendix-b.qmd`).
Commented `comment` environments are dropped by the converter. A multi-key `\Cref` becomes "@a and @b".
