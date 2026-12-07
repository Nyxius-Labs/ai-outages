# When the Model Goes Down: working paper (Overleaf branch)

This branch holds only the files Overleaf needs. Analysis code, data and results live on `main`.

- `main.tex`, `refs.bib`: the paper.
- `numbers.tex`, `tab_*.tex`: **generated**, don't edit by hand. On `main`, run `make results` and copy `output/tex/*` here.
- `figs/*_paper.pdf`: copied from `main`'s `figures/` (event-time and permutation figures).

Compile `main.tex` with pdfLaTeX (natbib + plainnat), or locally with `~/.local/bin/tectonic main.tex` (installed 2026-12-03). The PDF is gitignored.
