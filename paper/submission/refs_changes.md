# Reference check, 3 December 2026

Every entry in `refs.bib` (35 entries, 34 cited in `main.tex`) was checked against Crossref (by DOI or by title), arXiv abstract pages, SSRN DOIs registered with Crossref, RePEc, and publisher or project pages. The corrected file is `submission/refs_checked.bib`. Citation keys are unchanged, so `main.tex` compiles with either file: to use it, change `\bibliography{refs}` to `\bibliography{refs_checked}` or copy it over `refs.bib`.

No entry was wrong about who wrote what. All titles, authors and years match their sources except for the items below.

## Changes that affect what the reader sees

| Key | Change | Source |
|---|---|---|
| all 16 arXiv entries (`peng2023impact`, `becker2025measuring`, `yeverechyahu2024impact`, `kreitmeir2023unintended`, `kreitmeir2024heterogeneous`, `quispe2024impact`, `song2024impact` before publication, `hua2026higher`, `quispe2026agentic`, `wu2026aida`, `robbes2026agentic`, `li2025rise`, `watanabe2025agentic`, `khosravani2026detecting`, `horikawa2026agent`, `murphyhill2026adoption`) | Added `howpublished = {arXiv:NNNN.NNNNN}`. With `plainnat`, the `eprint` field is ignored, so the eleven `@misc` arXiv entries printed only title and year, with no identifier. The four `@techreport` arXiv entries printed "Technical Report 2302.06590, arXiv"; they are now `@misc` and print "arXiv:2302.06590". Added arXiv DOIs (10.48550/...) where useful. | https://arxiv.org/abs/2302.06590 and the other abs pages, each named by ID in the entry |
| `song2024impact` | Now published: *Information Systems Research*, online 24 September 2026, DOI 10.1287/isre.2024.1361. Changed from arXiv preprint to `@article`. The in-text label becomes "Song et al. (2026)". | https://doi.org/10.1287/isre.2024.1361 (Crossref: https://api.crossref.org/works/10.1287/isre.2024.1361) |
| `cheng2025outages` | Added volume 80, issue 2-3, article 101821. | https://api.crossref.org/works/10.1016/j.jacceco.2025.101821 |
| `cui2024effects` | Title is "High Skilled" (no hyphen) on SSRN; first author listed as "Cui, Zheyuan (Kevin)"; changed from `@techreport` (which printed "Technical Report 4945566, SSRN") to "SSRN Working Paper 4945566"; added DOI 10.2139/ssrn.4945566. | https://api.crossref.org/works/10.2139/ssrn.4945566 |
| `dellacqua2023navigating` | Second author is "McFowland III, Edward". Added the SSRN DOI 10.2139/ssrn.4573321. Kept the HBS working paper title, which says "AI"; the SSRN version says "Artificial Intelligence". | https://api.crossref.org/works/10.2139/ssrn.4573321 |
| `anthropic2025claudecode` | Old URL redirects; the attribution setting is documented on the settings reference page (the `attribution.commit` key; `includeCoAuthoredBy` is now marked deprecated). New URL https://code.claude.com/docs/en/settings-reference, year 2026, title "{Claude Code} Settings Reference: Attribution" (braces stop BibTeX printing "Claude code"). | https://code.claude.com/docs/en/settings-reference.md |
| `borwankar2026unraveling` | Braced `{Stack Overflow}` (it printed as "stack overflow"). Added "Published online 14 August 2026"; no volume yet. | https://api.crossref.org/works/10.1287/isre.2024.1235 |
| `robbes2026agentic`, `horikawa2026agent` | Braced the first word after the colon so it stays capitalised. | arXiv abs pages 2601.18341, 2610.36229 |

## Additions that do not change content

DOIs added (each confirmed on Crossref): `brynjolfsson2025generative` (10.1093/qje/qjae044), `noy2023experimental` (10.1126/science.adh2586), `mackinnon2020randomization` (10.1016/j.jeconom.2020.04.024), `conley2011inference` (10.1162/REST_a_00049), `newey1987simple` (10.2307/1913610). JSTOR link added to `holm1979simple`.

## Checked with no change needed

`allcott2016electricity`, `fishervanden2015electricity`, `daniotti2026who`, `chu2025empirical`, `he2026chatgpt`, `cao2026generative` (Crossref by DOI); `hoffmann2024generative` (CESifo Working Paper 11479, 2024: https://ideas.repec.org/p/ces/ceswps/_11479.html); `github2025events` (page live; it says the brownout test was 8 September 2025 and the change took effect 7 October 2025: https://github.blog/changelog/2025-08-08-upcoming-changes-to-github-events-api-payloads/); all arXiv entries for title, authors, year.

## Could not fully verify

- `holm1979simple`: JSTOR (https://www.jstor.org/stable/4615733) blocks automated access and the journal predates Crossref coverage. Volume 6(2), pages 65-70, 1979 match the citation on https://en.wikipedia.org/wiki/Holm%E2%80%93Bonferroni_method (a secondary source). Low risk.
- `dellacqua2023navigating`: the HBS page (https://www.hbs.edu/faculty/Pages/item.aspx?num=64700) returned 403, so the HBS working paper number 24-013 and its exact title were not seen directly. The SSRN record confirms authors and year.
- SSRN abstract pages return 403 to scripts; the three SSRN entries were checked through their Crossref DOI records instead.

## Not cited

`newey1987simple` is in the .bib but not cited in `main.tex`. BibTeX leaves it out, so it does no harm. The notes to the severity table (`tab_severity.tex`) report Newey-West standard errors with 24 lags, so adding `\citep{newey1987simple}` there (in `code/export_numbers.py` on `main`, which writes that table) would be the natural fix.

## Note for the paper text (not changed here)

Section 2 says GitHub removed commit details on 7 October 2025; Section 5 and the README say 8 October 2025 (17:00 UTC is the first hour without messages in GH Archive). The changelog gives 7 October as the planned date. One phrase, for example "took effect on 7-8 October 2025 (the last hour with commit messages in GH Archive is 16:00 UTC on 8 October)", would make the two consistent.
