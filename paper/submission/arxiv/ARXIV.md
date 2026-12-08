# arXiv submission

## Status (3 December 2026)

- `upload/` and `arxiv_upload.tar.gz` hold a **test build** made from `origin/paper-draft` at commit 0f21c3d with `--allow-todo`. The author line is still `[TODO: Authors]`, so do not upload this copy. Rebuild after the author line is filled and the parallel text edits are merged:

  ```bash
  cd <paper-draft checkout>          # the folder with main.tex, numbers.tex, tab_*.tex, figs/
  cp -r <submission checkout>/submission .   # or merge the submission branch
  python3 submission/arxiv/make_arxiv.py     # refuses to run while \todo is in the author line
  ```

- What the upload contains: `ms.tex` (main.tex with `numbers.tex` and the four `tab_*.tex` files pasted in, `\pdfoutput=1` on line 1, the draft date line "Preliminary; do not cite" replaced by "This version: <date>", and `\bibliography{refs_checked}`), `ms.bbl` (from BibTeX with `plainnat`, using `refs_checked.bib`), and `figs/fig_headline_paper.pdf`, `figs/fig_confirm_paper.pdf`. No .bib file is needed on arXiv because the .bbl is included; arXiv requires the .bbl to have the same base name as the .tex, which it does.
- Packages used: amsmath, amssymb, booktabs, graphicx, setspace, natbib, xcolor, url, hyperref, geometry. All are in arXiv's TeX Live. No fontspec, no shell escape, nothing that needs XeTeX or tectonic.

## Compile checks

1. tectonic 0.15.0 (`~/.local/bin/tectonic`): compiles; it also produced the .bbl. Tectonic is XeTeX-based and stops at `\pdfoutput=1`, so the script compiles a copy without that line.
2. Plain pdfLaTeX + BibTeX: TinyTeX 2026.12 (TeX Live 2026, unpacked in a scratch folder, no sudo; `setspace` added with `tlmgr`). From the unpacked tarball, `pdflatex` run three times finishes with no errors, no undefined references or citations and no overfull boxes; 15 pages. Running BibTeX from scratch on `refs_checked.bib` gives a .bbl identical to the one in the upload. The one warning is `Font shape OMS/cmtt/m/n undefined` (the backslash in `\texttt{...\textbackslash{}s...}` in the appendix takes the backslash from the math font). It is harmless and will look the same on arXiv.

arXiv runs a TeX Live release that can be a year older than TinyTeX 2026.12; the .bbl format of `plainnat` has not changed in years, so a .bbl from TeX Live 2026 is fine.

## Category

- **Primary: econ.GN** (General Economics). The paper is an empirical study of how production depends on an input, written for economists. econ.EM does not fit (no new econometric method), and arXiv has no applied-microeconomics category; econ.GN is where the closest papers sit (Kreitmeir and Raschky 2023 and 2024, Quispe and Xu 2026 are all econ.GN).
- **Cross-list: cs.SE** (Software Engineering), because the data are GitHub commits and pushes and the related SE literature on coding agents (Robbes et al., Watanabe et al., Horikawa et al.) is in cs.SE.
- **Cross-list: cs.CY** (Computers and Society), for the reliability and concentration angle. Optional; drop it if moderation pushes back.

First-time submitters to econ need an endorsement (see `../CHECKLIST.md`).

## Title

When the Model Goes Down: AI Outages and Developer Activity on GitHub

## Abstract (paste into the arXiv form; 1,755 characters, limit 1,920)

See `abstract.txt`. arXiv abstracts are plain text: no LaTeX, no line breaks inside paragraphs.

## Comments line

```
26 pages, 4 figures, 6 tables. Data and code: https://github.com/Nyxius-Labs/ai-outages
```

If the paper is accepted at a venue before posting, add it, for example "Presented at the 18th Paris Conference on Digital Economics, 2027". Do not write "under review at ..." for double-blind venues.

## MSC / ACM / JEL fields

arXiv's form has optional "Report number", "Journal-ref", "DOI", "MSC class" and "ACM class" fields. Leave them empty. JEL codes are not an arXiv field; they go in the paper (see `../ssrn.md`).

## Licence

Choose **CC BY 4.0**. GitHub's Acceptable Use Policies let researchers use public GitHub data only if the resulting publications are open access (see `../replication_statement.md`). A CC BY arXiv posting keeps an open-access copy available whatever journal the paper later goes to. The default arXiv licence (non-exclusive distribution) also leaves the paper free to read, but CC BY is clearer.
