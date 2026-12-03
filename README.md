# When the Model Goes Down: working paper (Overleaf branch)

This branch holds only the files Overleaf needs. Analysis code, data and results live on `main`.

- `main.tex`, `refs.bib`: the paper.
- `numbers.tex`, `tab_*.tex`: **generated**, don't edit by hand. On `main`, run `make results` and copy `output/tex/*` here.
- `figs/fig_headline_pooled.png`: copied from `main`'s `figures/`.

Compile `main.tex` with pdfLaTeX (natbib + plainnat), or locally with `~/.local/bin/tectonic main.tex` (installed 2026-12-03). The PDF is gitignored.
